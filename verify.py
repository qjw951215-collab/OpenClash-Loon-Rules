#!/usr/bin/env python3
"""Verify rule-provider parsing and node refresh through Mihomo's local API."""
import hashlib, http.server, json, pathlib, subprocess, sys, tempfile, threading, time, urllib.parse, urllib.request
import build
ROOT=pathlib.Path(__file__).resolve().parent
def download(url):
    request=urllib.request.Request(url,headers={'Authorization':'Bearer fixture-test'})
    with urllib.request.urlopen(request,timeout=3) as response:
        return json.load(response)
def verify(binary,mmdb):
    manifest=json.loads((ROOT/'manifest.json').read_text())
    chunks=json.loads((ROOT/'layout.json').read_text())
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
        path=home/'config.yaml'; path.write_text(cfg)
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
                        assert found==expected,(name,found,expected)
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
                    assert [(r['payload'],r['proxy']) for r in rules[:-3]]==[(c['name'],c['target']) for c in chunks]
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
