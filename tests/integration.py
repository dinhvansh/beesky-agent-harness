"""Run separately from the beesky directory. Needs a free loopback port 8765."""
import asyncio, os, sys, subprocess, tempfile, json, secrets, time
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from demo import setup, ROOT
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def run(d):
    repo=Path(d)/'repo'
    repo.mkdir()
    env=setup(repo)
    env['BEESKY_TOKEN']=secrets.token_hex(24)
    cli=[sys.executable,str(ROOT/'harness.py')]
    def report(code):
        p=subprocess.run(cli+['check'],cwd=repo,env=env,capture_output=True,text=True)
        assert p.returncode==code,p
        return json.loads(p.stdout)
    assert report(2)['status']=='BLOCKED'
    subprocess.run(cli+['capture'],cwd=repo,env=env,check=True)
    result=report(0)
    assert result['status']=='REVIEW_READY'
    audit=Path(env['BEESKY_STATE'])/'security/audit.json'
    original=audit.read_bytes()
    audit.unlink()
    assert report(2)['status']=='BLOCKED'
    bad=json.loads(original)
    bad['checks']['agent'].update(open_count=1,open=[{'id':'A','severity':'high'}])
    audit.write_text(json.dumps(bad))
    assert report(1)['security']['counts']['high']==1
    audit.write_bytes(original)
    print('Missing audit + high OK',flush=True)
    svc=subprocess.Popen(cli+['api'],cwd=repo,env=env)
    url='http://127.0.0.1:8765/v1/check'
    try:
        for _ in range(100):
            assert svc.poll() is None
            try:
                urlopen(url,timeout=2)
                raise AssertionError('no auth')
            except HTTPError as e:
                assert e.code==401
                break
            except OSError:
                time.sleep(.15)
        else:
            raise RuntimeError('API timeout')
        request=Request(url,headers={'Authorization':'Bearer '+env['BEESKY_TOKEN']})
        assert json.load(urlopen(request,timeout=8))==result
        bot=subprocess.check_output([sys.executable,str(ROOT/'adapters/bot.py')],env=env,cwd=repo)
        assert json.loads(bot)=={'status':'REVIEW_READY','issues_count':0}
        print('REST 401 + 200 + bot OK',flush=True)
        env['BEESKY_REPO']=str(repo)
        params=StdioServerParameters(command=cli[0],args=[str(ROOT/'adapters/stdio.py')],env=env,cwd=ROOT)
        async with stdio_client(params) as pipes:
            async with ClientSession(*pipes) as client:
                await client.initialize()
                assert [t.name for t in (await client.list_tools()).tools]==['beesky_check','beesky_skill']
                assert 'beesky-ui' in (await client.call_tool('beesky_skill',{'name':'ui'})).content[0].text
                r=await client.call_tool('beesky_check',{})
                assert json.loads(r.content[0].text)==result, r
                print('MCP stdio OK',flush=True)
        ui=Path(env['BEESKY_STATE'])/'ui'
        image=ui/'mobile.png'
        orig=image.read_bytes()
        image.write_bytes(orig+b'x')
        assert report(1)['status']=='FAILED'
        image.write_bytes(orig)
        (ui/'desktop.zip').unlink()
        assert report(2)['status']=='BLOCKED'
        print('Changed PNG + missing trace OK')
    finally:
        svc.terminate()
        svc.wait(timeout=10)

if __name__=='__main__':
    with tempfile.TemporaryDirectory() as d:
        asyncio.run(run(d))
