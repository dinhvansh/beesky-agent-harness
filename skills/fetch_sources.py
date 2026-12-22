"""Optional, explicit one-shot retrieval of upstream MIT texts for offline review."""
import hashlib,json,sys,urllib.request
from pathlib import Path

def fetch(destination):
    entries=json.loads(Path(__file__).with_name('sources.lock.json').read_text())
    for item in entries:
        repo,rev,path=(item[k] for k in ('repo','rev','path'))
        if repo not in ('obra/superpowers','walkinglabs/learn-harness-engineering') or not path.endswith('.md') or '..' in path or not path.startswith('skills/'):
            raise ValueError('invalid source')
        url=f'https://raw.githubusercontent.com/{repo}/{rev}/{path}'
        with urllib.request.urlopen(url,timeout=12) as res:
            raw=res.read(256000)
        if hashlib.sha256(raw).hexdigest()!=item['sha256']:
            raise ValueError('source changed '+path)
        target=destination/repo/path
        target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes(raw)
        print(path)
if __name__=='__main__':
    fetch(Path(sys.argv[1]))
