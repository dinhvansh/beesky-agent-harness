"""Opt-in synthetic check using a local Paperclip source checkout and real bot handler."""
import asyncio
import json
import os
from pathlib import Path
import secrets
import subprocess
import sys
import tempfile
import time
from urllib.error import HTTPError
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from adapters import bot
from demo import setup

# Only a fixed check command reaches the process adapter. No sender-controlled argv.
ADAPTER = """
import {execute} from './server/src/adapters/process/execute.ts';
import {randomUUID} from 'node:crypto';
async function check(){
  const result = await execute({
    runId: randomUUID(), agent: {id:'lab', companyId:'lab', name:'BeeSky lab'},
    context: {}, onLog: async () => {},
    config: {command:process.env.LAB_PYTHON, args:[process.env.LAB_SCRIPT,'check'],
      cwd:process.env.LAB_REPO, timeoutSec:45, env:{
        BEESKY_BASE:'main', BEESKY_STATE:process.env.BEESKY_STATE, PYTHONUTF8:'1'}}
  });
  if (!result.resultJson || result.timedOut) throw Error('Adapter did not complete');
  const {status,issues} = JSON.parse(result.resultJson.stdout);
  console.log(JSON.stringify({status, count:issues.length, code:result.exitCode}));
}
check().catch(()=>{process.exitCode=1});
"""

def run(folder):
    repo = folder / 'repo'
    repo.mkdir()
    env = setup(repo)
    state = Path(env['BEESKY_STATE'])
    task = state / 'task.json'
    task.write_text(json.dumps(dict(json.loads(task.read_bytes()), ui=False)))
    audit = state / 'security/audit.json'
    clean = audit.read_bytes()
    env.update(LAB_PYTHON=sys.executable, LAB_SCRIPT=str(ROOT/'harness.py'), LAB_REPO=str(repo))
    paper = Path(os.environ['PAPERCLIP_ROOT']).resolve()
    key = secrets.token_hex(24)
    service = subprocess.Popen([sys.executable, str(ROOT/'harness.py'), 'api'],
                               env=dict(env, BEESKY_TOKEN=key), cwd=repo)
    try:
        for _ in range(80):
            assert service.poll() is None
            try:
                urlopen('http://127.0.0.1:8765/v1/check', timeout=2)
                raise AssertionError('Authentication required')
            except HTTPError as exc:
                assert exc.code == 401
                break
            except OSError:
                time.sleep(.15)
        else:
            raise RuntimeError('No local test API')
        os.environ['BEESKY_TOKEN'] = key
        def send(sender, message):
            return asyncio.run(bot.on_message(sender, message, {'tester'}))
        assert send('stranger', '!qa') is None
        assert send('tester', '!qa deploy') is None
        print('Rejected unknown caller and unsupported request', flush=True)
        for code, expected in enumerate(('REVIEW_READY','FAILED','BLOCKED')):
            if code == 1:
                bad = json.loads(clean)
                bad['checks']['agent'].update(open_count=1,open=[dict(id='fixture',severity='high')])
                audit.write_text(json.dumps(bad))
            elif code == 2:
                audit.unlink()
            assert service.poll() is None
            output = subprocess.check_output(['node',os.environ['TSX_CLI'],'-e',ADAPTER],
                                              cwd=paper,env=env,timeout=60)
            data = json.loads(output.splitlines()[-1])
            assert (data['code'],data['status']) == (code,expected), data
            assert send('tester','!qa') == f"BeeSky · {expected} · {data['count']} mục cần kiểm tra"
            print('Paperclip process + local bot:', expected, code, flush=True)
    finally:
        service.terminate()
        service.wait(timeout=10)

if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as folder:
        run(Path(folder))
