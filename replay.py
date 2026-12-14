"""Recheck the portable query receipt offline. Optional --search replays a local MCP read."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import threading

BASE=Path(__file__).resolve().parent
RUNTIME=BASE.parent/'evidence'/'runtime'/'node_modules'
if not RUNTIME.is_dir():
    RUNTIME=BASE/'node_modules'
CLI=RUNTIME/'@knolo'/'cli'/'bin'/'knolo.mjs'
MCP=RUNTIME/'@knolo'/'mcp'/'bin'/'knolo-mcp.mjs'
PIN=json.loads((BASE/'pins.json').read_text('utf-8'))
IMAGE=BASE/'skills.v5'
RECEIPT=BASE/'query.receipt.json'
QUERY='FIRSTVISIBLE'

def invoke(script,*args,check=True):
    p=subprocess.run(['node',str(script),*map(str,args)],env=env,cwd=work,capture_output=True,timeout=25)
    if check and p.returncode:
        raise RuntimeError(p.stderr.decode('utf8','replace')[:700])
    return p

def search():
    cfg={'agentId':'bench','auditDir':str(work/'audit'),
         'mounts':[dict(PIN,id='completion',path=str(IMAGE),policyPath=str(BASE/'policy.json'),
                        agents=['bench'],principal='box:reader')]}
    config=work/'config.json'
    config.write_text(json.dumps(cfg),'utf-8')
    p=subprocess.Popen(['node',str(MCP),'--config',str(config)],env=env,cwd=work,
                       stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                       text=True,encoding='utf-8')
    timer=threading.Timer(30,p.kill)
    timer.start()
    def rpc(method,params,index=None):
        req=dict(jsonrpc="2.0",method=method,params=params)
        if index is not None:
            req['id']=index
        p.stdin.write(json.dumps(req)+'\n')
        p.stdin.flush()
        if index is None:
            return
        while True:
            line=p.stdout.readline()
            if not line:
                raise RuntimeError(p.stderr.read()[:800])
            result=json.loads(line)
            if result.get('id')==index:
                if 'error' in result or result['result'].get('isError'):
                    raise RuntimeError(str(result)[:500])
                return result['result']
    try:
        rpc('initialize',dict(protocolVersion='2025-06-18',capabilities={},clientInfo=dict(name='completion-check',version='1.0')),1)
        rpc('notifications/initialized',{})
        result=rpc('tools/call',dict(name='knolo_search',arguments=dict(query=QUERY,imageIds=['completion'],limit=3)),2)
        if QUERY not in json.dumps(result):
            raise ValueError('Expected the first-visible rule in the search result')
    finally:
        timer.cancel()
        p.stdin.close()
        try:
            p.wait(4)
        except subprocess.TimeoutExpired:
            p.kill()
            p.wait()
    files=list((work/'audit').glob('qr_*.json'))
    if len(files)!=1:
        raise ValueError('Expected a single local query receipt')
    output=work/'fresh.receipt.json'
    invoke(CLI,'receipt','export',files[0].stem,'--config',config,'--out',output)
    return output

def verify(bundle,save=False):
    result={}
    for action in ['verify','cite']:
        p=invoke(CLI,'receipt',action,bundle,'--pack',IMAGE)
        out=json.loads(p.stdout)
        if out.get('ok') is False or not out:
            raise ValueError(action)
        result[action]=out
    modified=work/'changed.v5'
    b=bytearray(IMAGE.read_bytes())
    b[-1]^=1
    modified.write_bytes(b)
    if not invoke(CLI,'receipt','verify',bundle,'--pack',modified,check=False).returncode:
        raise ValueError('Changed pack unexpectedly passed')
    if save:
        if RECEIPT.exists():
            raise ValueError('Keep the existing published receipt')
        for action,out in result.items():
            (BASE/(action+'.json')).write_text(json.dumps(out,indent=2)+'\n','utf-8')
        RECEIPT.write_bytes(bundle.read_bytes())
    print('PASS receipt verify + cite, changed pack rejected',PIN['stateRoot'])
    return result

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--search',action='store_true')
    parser.add_argument('--record',action='store_true',help='Only on first build')
    args=parser.parse_args()
    if hashlib.sha256(IMAGE.read_bytes()).hexdigest()!=PIN['sha256']:
        sys.exit('Pin mismatch')
    if not CLI.exists():
        sys.exit('Install the pinned packages in this folder first. See README.md.')
    with tempfile.TemporaryDirectory(dir=BASE) as d:
        work=Path(d)
        env={k:v for k,v in os.environ.items() if k.upper() in {'PATH','SYSTEMROOT','WINDIR','PATHEXT','COMSPEC'}}
        env.update({k:str(work) for k in ('HOME','USERPROFILE','TEMP','TMP','LOCALAPPDATA','APPDATA','XDG_CACHE_HOME')})
        if not args.record:
            verify(RECEIPT)
        if args.search or args.record:
            verify(search(),args.record)
            print('PASS local MCP stdio search + export')
