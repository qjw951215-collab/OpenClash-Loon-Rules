#!/usr/bin/env python3
"""Verify rule-provider parsing and node refresh through Mihomo's local API."""
import hashlib, http.server, json, os, pathlib, subprocess, sys, tempfile, threading, time, urllib.parse, urllib.request
import build
ROOT=pathlib.Path(__file__).resolve().parent
def download(url):
    request=urllib.request.Request(url,headers={'Authorization':'Bearer fixture-test'})
    with urllib.request.urlopen(request,timeout=3) as response:
        return json.load(response)
def check_domain_routes(routes):
    """Check first host match without DNS, IP lookups or network access."""
    from fnmatch import fnmatchcase
    entries = []
    for route in routes:
        kind, value, policy, *_ = route.split(',') + [None]
        if kind == 'RULE-SET':
            name = value.removeprefix('loon-stash-')
            for line in (ROOT / 'rules' / (name + '.list')).read_text().splitlines():
                k, v = line.split(',')[:2]
                if k.startswith('DOMAIN'):
                    entries.append((k, v.lower(), policy))
        elif kind.startswith('DOMAIN'):
            entries.append((kind, value.lower(), policy))

    def first(host):
        for kind, value, policy in entries:
            if ((kind == 'DOMAIN' and host == value)
                    or (kind == 'DOMAIN-SUFFIX' and (host == value or host.endswith('.' + value)))
                    or (kind == 'DOMAIN-KEYWORD' and value in host)
                    or (kind == 'DOMAIN-WILDCARD' and fnmatchcase(host, value))):
                return policy

    cases = {
        'wallet': ['web3.bitget.com', 'bopenapi.bgwapi.io', 'cdn.bitkeep.vip',
                   'newshare.bwb.global', 'bkcode.vip', 'dt0q2gt1jpyrq.cloudfront.net',
                   'api.bybit.com', 'stream.bybit.tr', 'api.bybit.kz', 'bybit.onelink.me',
                   'id.kraken.com', 'm.krak.app', 'support.krak.app', 'www.payward.com', 'test.sub.payward.com'],
        'Tiktok': [*build.TIKTOK_HOSTS, *build.TIKTOK_SUFFIXES,
                   'act.sgsnssdk.com', 'direct.frontier-alisg-v3.sg-central.byteglb.com',
                   'passport-alisg.byteoversea.com', 'verify-sg.byteoversea.com',
                   'api16-core-useast5.tiktokv.us', 'api-m.tiktok.com',
                   'www.tiktok.com', 'v16m.tiktokcdn.com', 'v16m.tiktokcdn-us.com',
                   'v3.tiktokcdn.com.w.kunlunsl.com', 'pull-flv-f1.tiktokcdn.com.wsdvs.com',
                   'pull-flv-l1-sg01.ttlivecdn.com.wsdvs.com', 'v16-vcheckout.muscdn.com.edgesuite.net'],
        'DIRECT': ['www.douyin.com', 'is.snssdk.com', 'www.fqnovel.com',
                   'v5-reading-video.qznovelvod.com', 'p3-novel-sign.byteimg.com',
                   'example.wsdvs.com', 'example.w.kunlunsl.com',
                   'lf3-short.ibytedapm.com', 'example.ttwebview.com'],
        'Microsoft': ['example.edgesuite.net', 'other.byteoversea.com.edgesuite.net'],
        'AI': ['guzzoni.apple.com', 'api.openai.com', 'apple-relay.cloudflare.com'],
        'REJECT': ['ads.tiktok.com', 'pangolin16.sgsnssdk.com',
                   'p6-ad-sign.byteimg.com', 'v5-reading-ad.qznovelvod.com',
                   'v999-zone-reading-ad.qznovelvod.com', 'open.e.kuaishou.com',
                   'open.e.kuaishou.cn', 'api.iegadp.qq.com', 'v70.adkwai.com',
                   'lf99-ad-union-sdk.pglstatp-toutiao.com', 'test.wmzfylgdsz.com',
                   'api-access.pangolin-sdk-toutiao3.com', 'test.pgdt.gtimg.cn',
                   'v99-other-reading-ad.dizgslb.com', 'ads3-normal-test.zijieapi.com',
                   'ads5-normal-test.zijieapi.com', 'pangolin-zz.snssdk.com',
                   'gromore.pangolin-sdk-toutiao.com.bytedns1.com',
                   'ads5-normal-lf.zijieapi.com.c.dsa.cdnbuild.net', 'api.e.kuaishou.com'],
    }
    for policy, hosts in cases.items():
        for host in hosts:
            actual = first(host)
            assert actual == policy, (host, actual, policy)
    for host in ('other.onelink.me', 'other.cloudfront.net', 'notpayward.com', 'payward.com.example.org',
                 'krak.app.example.org', 'notbybit.com'):
        assert first(host) != 'wallet', host
    for host in ('gecko.snssdk.com', 'www.kuaishou.com', 'foo.notadkwai.com',
                 'api3-normal.zijieapi.com', 'v9-reading-video.qznovelvod.com',
                 'p6-novel-sign.byteimg.com', 'example.gtimg.cn',
                 'v5-se-sjy-daily-reading-video.dizgslb.com','api5-normal-test.zijieapi.com',
                 'ads3-normal-test.zijieapi.com.example.net','is-lq.snssdk.com',
                 'image.w.cdngslb.com','static.bytedns1.com','security.snssdk.com'):
        assert first(host) != 'REJECT', host
    print('Domain routing probes passed:', sum(map(len, cases.values())))


def merge(home,base,module):
    cfg_file=home/'config.yaml'; cfg_file.write_text(base)
    section=module.split('\n[YAML]\n',1)[1]
    yfile=home/'overwrite.yaml'; yfile.write_text(section)
    manifest=home/'overwrite-lines'
    manifest.write_text(f'M Loon-Rules\nY {yfile}\n')
    engine=os.environ.get('OPENCLASH_YAML_RB')
    if not engine: raise RuntimeError('Set OPENCLASH_YAML_RB to the official OpenClash YAML.rb')
    ruby=os.environ.get('RUBY','ruby')
    cmd=[ruby,'-ryaml','-rjson','-rripper','-r',engine,'-e']
    inspect='puts JSON.generate(YAML.load_file(ARGV[0]))'
    before=json.loads(subprocess.check_output(cmd+[inspect,str(cfg_file)],text=True))
    assert before['rules']==['MATCH,DIRECT']
    run=subprocess.run(cmd+['YAML.overwrite_run(ARGV[0],ARGV[1])',str(cfg_file),str(manifest)],capture_output=True,text=True,check=True)
    assert '[Error]' not in run.stdout,run.stdout
    after=json.loads(subprocess.check_output(cmd+[inspect,str(cfg_file)],text=True))
    assert set(after)==set(before)
    assert all(after[k]==before[k] for k in before if k not in ('proxy-groups','rules','rule-providers'))
    assert after['proxy-groups'][:-1]==before['proxy-groups']
    assert after['rules'][2:4]==['RULE-SET,03-Proxies,DIRECT','RULE-SET,04-Apple,DIRECT']
    assert after['rules'][-1]=='MATCH,✈️Final' and 'old' not in after['rule-providers']
    check_domain_routes(after['rules'])
    all_groups={g['name']:g for g in after['proxy-groups']}
    assert {n:g['icon'] for n,g in all_groups.items() if n!='✈️Final'}==build.ICONS
    return cfg_file

def verify_stash(chunks):
    stanza=ROOT/'Stash-Loon-Rules.stoverride'
    text=stanza.read_text()
    assert text == build.render_stash(chunks)
    for directive in ('rules: #!replace','rule-providers: #!replace','proxy-groups: #!append'):
        assert text.splitlines().count(directive)==1
    ruby=os.environ.get('RUBY','ruby')
    exported=subprocess.check_output([ruby,'-ryaml','-rjson','-e','puts JSON.generate(YAML.load_file(ARGV[0]))',str(stanza)],text=True)
    stash=json.loads(exported)
    assert set(stash)=={'name','desc','rules','rule-providers','proxy-groups'}
    assert stash['proxy-groups']==[dict(name='wallet',type='select',icon=build.ICONS['wallet'],**{'include-all':True})]
    prefix='loon-stash-'
    assert list(stash['rule-providers'])==[prefix+c['name'] for c in chunks]
    for c in chunks:
        name=c['name']
        p=stash['rule-providers'][prefix+name]
        assert set(p)=={'behavior','format','url','interval'}
        assert p['behavior']=='classical' and p['format']=='text' and p['interval']==3600
        assert p['url']==f'https://raw.githubusercontent.com/{build.OWNER}/OpenClash-Loon-Rules/main/rules/{name}.list'
    expected=[f"RULE-SET,{prefix+c['name']},{c['target']}" for c in chunks]
    expected[2:4]=['RULE-SET,loon-stash-03-Proxies,DIRECT','RULE-SET,loon-stash-04-Apple,DIRECT']
    expected[5:5] = ['DOMAIN-SUFFIX,' + d + ',Tiktok' for d in build.TIKTOK_EARLY]
    check_domain_routes(stash['rules'])
    assert stash['rules']==expected+['GEOIP,CN,DIRECT,no-resolve','GEOIP,CN,🎯Direct','MATCH,✈️Final']
    print(f"Stash YAML verified: {len(chunks)} cited rule providers, matching rule order; base groups and nodes untouched.")

def verify(binary,mmdb):
    from fnmatch import fnmatchcase
    manifest=json.loads((ROOT/'manifest.json').read_text())
    chunks=json.loads((ROOT/'layout.json').read_text())
    verify_stash(chunks)
    names = [item['name'] for item in chunks]
    assert names.index('01-AI') < names.index('05-REJECT') < names.index('06-DIRECT')
    reject = (ROOT/'rules/05-REJECT.list').read_text().splitlines()
    assert 'DOMAIN-KEYWORD,-reading-ad.qznovelvod.com' in reject
    assert 'DOMAIN-KEYWORD,-ad-sign.byteimg.com' in reject
    for line in reject:
        kind, value = line.split(',')[:2]
        for host in ('v5-reading-video.qznovelvod.com', 'p3-novel-sign.byteimg.com',
                     'p99-novel-sign.byteimg.com', 'is.snssdk.com',
                     'api3-normal-sinfonlinea.fqnovel.com', 'api5-normal-sinfonlinea.fqnovel.com',
                     'api.openai.com', 'guzzoni.apple.com'):
            if kind == 'DOMAIN-KEYWORD':
                assert value not in host, (line, host)
            elif kind == 'DOMAIN-WILDCARD':
                assert not fnmatchcase(host, value), (line, host)
            elif kind == 'DOMAIN-SUFFIX':
                assert host != value and not host.endswith('.' + value), (line, host)
            elif kind == 'DOMAIN':
                assert host != value, (line, host)
    state={'nodes':('Fixture-A','Fixture-B'),'node_requests':0}
    class Fixture(http.server.BaseHTTPRequestHandler):
        def log_message(self,*a): pass
        def do_GET(self):
            if self.path=='/nodes.yaml':
                state['node_requests']+=1
                data=json.dumps({'proxies':[dict(name=n,type='http',server='127.0.0.1',port=9) for n in state['nodes']]}).encode()
            elif self.path.startswith('/rules/'):
                p=ROOT/'rules'/self.path.rsplit('/',1)[-1]
                if not p.is_file(): return self.send_error(404)
                data=p.read_bytes()
            else: return self.send_error(404)
            self.send_response(200); self.send_header('Content-Length',str(len(data))); self.end_headers(); self.wfile.write(data)
    server=http.server.ThreadingHTTPServer(('127.0.0.1',0),Fixture)
    threading.Thread(target=server.serve_forever,daemon=True).start()
    import socket
    with socket.socket() as sock:
        sock.bind(('127.0.0.1',0)); api=f'127.0.0.1:{sock.getsockname()[1]}'
    with tempfile.TemporaryDirectory() as tmp:
        home=pathlib.Path(tmp)
        (home/'Country.mmdb').write_bytes(mmdb.read_bytes())
        source=f'http://127.0.0.1:{server.server_port}'
        cfg=build.render(chunks,source+'/nodes.yaml',fixture=True,source_prefix=source,auth=(api,'fixture-test')).replace('mixed-port: 7890','mixed-port: 0')
        base,module=build.split_profile(cfg)
        start=base.index('  - name: "wallet"')
        base=base[:start]+'  - name: "✈️Final"\n    type: select\n    proxies: [Proxies]\n'+base[start:].split('\n',4)[4]
        base+='rules: ["MATCH,DIRECT"]\nrule-providers: {old: {}}\n'
        path=merge(home,base,module)
        cmd=[str(binary),'-d',str(home),'-f',str(path)]
        lint=subprocess.run(cmd+['-t'],capture_output=True,text=True,timeout=30)
        if lint.returncode: raise RuntimeError(lint.stdout+lint.stderr)
        with (home/'test.log').open('w') as log:
            proc=subprocess.Popen(cmd,stdout=log,stderr=log)
            try:
                base='http://'+api
                def expect(nodes):
                    for name in build.GROUPS:
                        selector=download(base+'/proxies/'+urllib.parse.quote(name,safe=''))
                        found=selector['all']
                        expected=list(nodes)
                        if name=='🎯Direct':
                            expected=['DIRECT']+expected
                            assert selector['now']=='DIRECT', selector
                        assert (sorted(found)==sorted(expected) if name=="wallet" else found==expected),(name,found,expected)
                def retry(fn):
                    last=None
                    for _ in range(120):
                        if proc.poll() is not None: break
                        try: return fn()
                        except (AssertionError,OSError,KeyError) as e: last=e; time.sleep(.2)
                    raise RuntimeError(f'Not ready: {last}\n'+(home/'test.log').read_text()[-5000:])
                def providers():
                    observed=download(base+'/providers/rules')['providers']
                    assert len(observed)==len(chunks),(len(observed),len(chunks))
                    total=0
                    for c in chunks:
                        name=c['name']; count=len((ROOT/'rules'/f'{name}.list').read_text().splitlines())
                        assert observed[name]['ruleCount']==count,(name,observed[name],count)
                        total+=count
                    assert total==manifest['provider_entries']
                    rules=download(base+'/rules')['rules']
                    expected = [(c['name'], 'DIRECT' if c['name'] in ('03-Proxies','04-Apple') else c['target']) for c in chunks]
                    expected[5:5] = [(d, 'Tiktok') for d in build.TIKTOK_EARLY]
                    assert [(r['payload'],r['proxy']) for r in rules[:-3]] == expected
                    assert [r['proxy'] for r in rules[-3:]]==['DIRECT','🎯Direct','✈️Final']
                retry(providers)
                retry(lambda:expect(state['nodes']))
                before=state['node_requests']; state['nodes']=('Fixture-B','Fixture-C')
                retry(lambda:expect(state['nodes']))
                assert state['node_requests']>before
                print(f"Mihomo verified {len(chunks)} HTTP rule providers / {manifest['provider_entries']} provider entries; {len(build.GROUPS)} selectors before and after automatic HTTP node refresh; DIRECT default preserved.")
            finally:
                proc.terminate()
                try: proc.wait(5)
                except subprocess.TimeoutExpired: proc.kill(); proc.wait(5)
        server.shutdown()
if __name__=='__main__': verify(pathlib.Path(sys.argv[1]).resolve(),pathlib.Path(sys.argv[2]).resolve())
