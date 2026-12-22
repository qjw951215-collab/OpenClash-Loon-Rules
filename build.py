#!/usr/bin/env python3
"""Convert the published Loon routing section without reordering it."""
import argparse, collections, ipaddress, itertools, json, pathlib, re, tempfile, urllib.request
ROOT=pathlib.Path(__file__).resolve().parent
OWNER='qjw951215-collab'
UPSTREAM=f'https://api.github.com/repos/{OWNER}/Loon-Rules/commits/main'
RAW=f'https://raw.githubusercontent.com/{OWNER}/Loon-Rules'
GROUPS='Proxies Netflix HBO DisneyPlus YouTube Bahamut Bilibili MyTVSuper AI Telegram Crypto Steam Epic Xbox PlayStation Microsoft Scholar Apple Google Tiktok 🎯Direct wallet'.split()
TARGETS=set(GROUPS+['DIRECT','REJECT'])
ICONS=json.loads((ROOT/'icons.json').read_text())
assert set(ICONS)==set(GROUPS)
DOMAIN={'DOMAIN','DOMAIN-SUFFIX','DOMAIN-KEYWORD','DOMAIN-WILDCARD'}
IPS={'IP-CIDR':4,'IP-CIDR6':6}
FIXED_GEO=[('GEOIP','CN','DIRECT','no-resolve'),('GEOIP','CN','🎯Direct')]
FINAL=('FINAL','✈️Final')
OUTBOUND_FALLBACK='Proxies'
# Narrow TikTok additions for the two consumers of the translated lists.
# Do not take over shared parent domains (e.g. edgekey.net or snssdk.com).
TIKTOK_SUFFIXES = (
    'byteglb.com', 'sgsnssdk.com', 'ttoversea.net', 'bytefcdn-ttpeu.com',
    'muscdn.com.akamaized.net', 'muscdn.com.edgesuite.net',
    'ttlivecdn.com.c.worldfcdn.com', 'ttlivecdn.com.c.bytefcdn-oversea.com',
)
TIKTOK_HOSTS = (
    'verify-sg.byteoversea.com.edgesuite.net',
    'verification-va.byteoversea.com.edgesuite.net',
    'sf16-passport-sg.ibytedtos.com.edgekey.net',
    'sf16-passport-va.ibytedtos.com.edgekey.net',
    'sf16-security-va.ibytedtos.com.edgekey.net',
    'p16-security-sg.ibyteimg.com.edgesuite.net',
    'p16-security-va.ibyteimg.com.edgesuite.net',
    'v16.byteoversea.com.edgesuite.net',
    'v16-tcscdn.byteoversea.com.edgekey.net',
)
# These CDN aliases would otherwise hit 06-DIRECT before 26-Tiktok.
# Keep 05-REJECT ahead of them and leave the shared CDN suffixes alone.
TIKTOK_EARLY = ('tiktokcdn.com.wsdvs.com', 'tiktokcdn.com.w.kunlunsl.com',
                'ttlivecdn.com.wsdvs.com')

def add_tiktok_domains(rows):
    pos = max(i for i, row in enumerate(rows) if row[2:3] == ('Tiktok',)) + 1
    existing = set(rows)
    extra = []
    for kind, hosts in [('DOMAIN-SUFFIX', TIKTOK_SUFFIXES), ('DOMAIN', TIKTOK_HOSTS)]:
        for host in hosts:
            rule = (kind, host, 'Tiktok')
            if rule not in existing:
                extra.append(rule)
                existing.add(rule)
    return rows[:pos] + extra + rows[pos:]

def provider_routes(chunks, prefix=''):
    for chunk in chunks:
        if chunk['name'] == '06-DIRECT':
            for suffix in TIKTOK_EARLY:
                yield f'DOMAIN-SUFFIX,{suffix},Tiktok'
        target = 'DIRECT' if chunk['name'] in ('03-Proxies','04-Apple') else chunk['target']
        yield f"RULE-SET,{prefix}{chunk['name']},{target}"

def get(url):
    with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'loon-openclash-rule-sync'}),timeout=30) as r:
        data=r.read(5_000_001)
    if len(data)>5_000_000: raise ValueError('Source too large')
    return data
def parse(source):
    rows=[]; exceptions=[]; normalized=[]; routing=False
    for i,line in enumerate(source.splitlines(),1):
        s=line.strip()
        if s.startswith('[') and s.endswith(']'):
            routing=s=='[Rule]'
            continue
        if not routing or not s or s.startswith(('#',';','//')): continue
        parts=tuple(x.strip() for x in s.split(','))
        t=parts[0]
        reason=None
        if parts==FINAL: pass
        elif parts in FIXED_GEO: pass
        elif len(parts)<3: reason='格式或规则类型不支持'
        else:
            t,k,p,*flags=parts
            if p not in TARGETS: reason='找不到策略组'
            elif t in DOMAIN and not flags and re.fullmatch(r'[a-zA-Z0-9_.*?\-]+',k): pass
            elif t in IPS and flags in ([],['no-resolve']):
                try:
                    network=ipaddress.ip_network(k,strict=False)
                    if network.version != IPS[t]: raise ValueError()
                    if ipaddress.ip_network(k,strict=False).network_address != ipaddress.ip_interface(k).ip:
                        new=(t,str(network),p,*flags)
                        normalized.append((i,s,','.join(new)))
                        parts=new
                except ValueError: reason='IP 规则格式不兼容'
            else: reason='没有已验证的等价转换'
        if reason: exceptions.append((i,reason,s))
        else: rows.append(parts)
    return rows,exceptions,normalized
def issue_report(exceptions):
    return '行号\t原因\tLoon 规则\n'+''.join(f'{i}\t{why}\t{line}\n' for i,why,line in exceptions)
def assemble(rows):
    if len(rows)<1000 or rows[-3:]!=FIXED_GEO+[FINAL] or any(r[0] in ('FINAL','GEOIP') for r in rows[:-3]):
        raise ValueError('Loon 末尾的 GEOIP / FINAL 顺序已变化，需要重新核对；不更新旧版规则。')
    chunks=[]; previous=[]
    for index,(target,it) in enumerate(itertools.groupby(rows[:-3],lambda r:r[2]),1):
        records=list(it)
        # Omit policy only, preserve all flags including no-resolve.
        rules=[','.join(r[:2]+r[3:]) for r in records]
        # Keep published filenames when Loon puts TikTok before Microsoft.
        number={'Tiktok':26,'Microsoft':25}.get(target,index)
        label=f'{number:02d}-'+re.sub('[^A-Za-z0-9]','',target)
        chunks.append(dict(name=label,target=target,records=rules))
        previous.extend(tuple(a[:2]+[target]+a[2:]) for line in rules for a in [line.split(',')])
    if previous!=rows[:-3]: raise AssertionError('Rule order or policy changed.')
    return chunks
def render(chunks,url,fixture=None,source_prefix=None,auth=None):
    q=lambda s:json.dumps(s,ensure_ascii=False)
    cfg=['# Private profile if an upstream subscription URL is filled in.','mixed-port: 7890','mode: rule','log-level: warning','ipv6: true','geo-auto-update: true','geo-update-interval: 48','profile:','  store-selected: true','proxy-providers:','  airport:','    type: http','    url: '+q(url),'    path: ./proxy_provider/loon-bridge-airport.yaml','    proxy: DIRECT','    interval: '+('2' if fixture else '3600'),'    header:','      User-Agent: ["mihomo"]','    health-check:','      enable: false','proxy-groups:']
    for name in GROUPS:
        cfg+=['  - name: '+q(name),'    type: select','    use: [airport]','    icon: '+q(ICONS[name])]
        if name=='🎯Direct': cfg+=['    proxies: [DIRECT]']
    if auth: cfg += ['external-controller: '+q(auth[0]), 'secret: '+q(auth[1])]
    cfg+=['rule-providers:']
    for c in chunks:
        name=c['name']; base=source_prefix or f'https://raw.githubusercontent.com/{OWNER}/OpenClash-Loon-Rules/main'
        cfg += ['  '+name+':','    type: http','    behavior: classical','    format: text','    proxy: DIRECT','    path: ./rule_provider/loon-bridge-'+name+'.list','    interval: 3600','    url: '+q(f'{base}/rules/{name}.list')]
    cfg+=['rules:']
    cfg+=['  - '+q(line) for line in provider_routes(chunks)]
    cfg+=['  - '+q('GEOIP,CN,DIRECT,no-resolve'),'  - '+q('GEOIP,CN,🎯Direct'),'  - '+q(f'MATCH,{OUTBOUND_FALLBACK}')]
    return '\n'.join(cfg)+'\n'
def split_profile(text):
    base, routes = text.split('rule-providers:\n', 1)
    overrides = ('rule-providers!:\n' + routes).replace('\nrules:\n','\nrules!:\n',1)
    overrides = overrides.replace('MATCH,Proxies','MATCH,✈️Final')
    header = """# Nexitally original subscription only. Keep the airport nodes, DNS, groups and icons.
[YAML]
profile:
  store-selected: true
proxy-groups+:
  - name: wallet
    type: select
    include-all: true
    icon: "{wallet_icon}"
""".format(wallet_icon=ICONS['wallet'])
    return base, header + overrides

def render_stash(chunks):
    """Stash-only routing overlay. Append wallet to the original Nexitally groups."""
    q=lambda s:json.dumps(s,ensure_ascii=False)
    cfg = [
        'name: Loon 分流 · Stash',
        'desc: 奶昔原订阅专用，追加 wallet，替换规则与规则集，保留原节点和策略组。',
        'proxy-groups: #!append',
        '  - name: wallet',
        '    type: select',
        '    include-all: true',
        '    icon: '+q(ICONS['wallet']),
        'rule-providers: #!replace',
    ]
    for c in chunks:
        name=c['name']
        cfg += [
            '  loon-stash-'+name+':',
            '    behavior: classical',
            '    format: text',
            '    url: '+q(f'https://raw.githubusercontent.com/{OWNER}/OpenClash-Loon-Rules/main/rules/{name}.list'),
            '    interval: 3600',
        ]
    cfg += ['rules: #!replace']
    for line in provider_routes(chunks, 'loon-stash-'):
        cfg.append('  - '+q(line))
    cfg += ['  - '+q('GEOIP,CN,DIRECT,no-resolve'),'  - '+q('GEOIP,CN,🎯Direct'),'  - '+q('MATCH,✈️Final')]
    return '\n'.join(cfg)+'\n'

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--source',type=pathlib.Path)
    p.add_argument('--sha')
    p.add_argument('--init-layout',action='store_true')
    p.add_argument('--report',type=pathlib.Path,default=pathlib.Path('/tmp/loon-sync-exceptions.tsv'))
    args=p.parse_args()
    if args.source:
        sha=args.sha
        source=args.source.read_text(encoding='utf-8-sig')
    else:
        sha=json.loads(get(UPSTREAM))['sha']
        if not re.fullmatch(r'[0-9a-f]{40}',sha): raise ValueError('Invalid commit hash')
        source=get(f'{RAW}/{sha}/Loon-Rule.txt').decode('utf-8-sig')
    if not sha or not re.fullmatch(r'[0-9a-f]{40}',sha): raise ValueError('A full upstream commit is required.')
    rows,exceptions,normalized=parse(source)
    args.report.write_text(issue_report(exceptions),encoding='utf-8')
    if exceptions: raise ValueError(f'{len(exceptions)} 条规则不能等价转换；请检查报告，保留已发布规则。')
    upstream_count = len(rows)
    rows = add_tiktok_domains(rows)
    chunks=assemble(rows)
    layout=[dict(name=c['name'],target=c['target']) for c in chunks]
    layout_file=ROOT/'layout.json'
    if args.init_layout:
        if layout_file.exists(): raise ValueError('Existing layout cannot be reset automatically')
    elif layout!=json.loads(layout_file.read_text()):
        args.report.write_text('策略分段的数量、顺序或目标有变化。旧配置的引用不能安全套用。\n'+json.dumps(layout,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        raise ValueError('Routing layout changed; rebuild the main profile before publishing any updates.')
    folder=ROOT/'rules'; folder.mkdir(exist_ok=True)
    def write(path,string):
        with tempfile.NamedTemporaryFile(mode='w',encoding='utf-8',dir=path.parent,delete=False) as f:
            f.write(string); name=f.name
        pathlib.Path(name).chmod(0o644); pathlib.Path(name).replace(path)
    for c in chunks: write(folder/(c['name']+'.list'),'\n'.join(c['records'])+'\n')
    if args.init_layout: write(layout_file,json.dumps(layout,ensure_ascii=False,indent=2)+'\n')
    base,module=split_profile(render(chunks,'https://replace-me.invalid/private-subscription'))
    write(ROOT/'OpenClash.template.yaml',base)
    write(ROOT/'Nexitally.conf',module)
    write(ROOT/'Stash-Loon-Rules.stoverride',render_stash(chunks))
    write(ROOT/'conversion-report.tsv','行号\tLoon 原值\t等价网段（主机位归零）\n'+''.join(f'{i}\t{old}\t{new}\n' for i,old,new in normalized))
    out={'upstream_commit':sha,'routing_entries':len(rows),'rule_providers':len(chunks),'provider_entries':sum(len(c['records']) for c in chunks),'by_type':dict(collections.Counter(r[0] for r in rows)),'unconverted':0,'normalized_networks':len(normalized)}
    out.update(tiktok_provider_additions=len(rows)-upstream_count, tiktok_inline_exceptions=len(TIKTOK_EARLY))
    write(ROOT/'manifest.json',json.dumps(out,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(out,ensure_ascii=False))
if __name__=='__main__': main()
