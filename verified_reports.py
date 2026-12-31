"""Verify a sanitized report against an independent GitHub Actions run."""
from datetime import datetime, timezone, timedelta
import hashlib
import io
import json
import re
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import Request, build_opener
from zipfile import ZipFile, BadZipFile

from core import require
from provenance import github, NoRedirect, request
from security_gate import unique, LEVELS
from zlib import error as CompressionError

TOOLS = {'sast':'bandit','dependencies':'pip-audit','secrets':'gitleaks'}
LIMIT = 1024 * 1024

def download(path):
    # Do not forward the GitHub Authorization header to a storage host.
    client = build_opener(NoRedirect())
    try:
        client.open(request(path), timeout=12).close()
    except HTTPError as exc:
        target = exc.headers.get('Location','')
        exc.close()
        dest = urlsplit(target)
        require(exc.code == 302 and dest.scheme == 'https' and dest.hostname and
                dest.hostname.endswith(('.blob.core.windows.net','.githubusercontent.com')),
                'artifact location')
        with client.open(Request(target),timeout=20) as response:
            return response.read(LIMIT+1)
    raise ValueError('unexpected download response')

def trusted(policy, head, fetch=github, retrieve=download):
    repo, base, run_id = policy['repository'], policy['base'], policy['report_run']
    require(re.fullmatch(r'[\w.-]+/[\w.-]+',repo) and '..' not in repo and base=='main'
            and type(run_id) is int and run_id>0 and re.fullmatch('[a-f0-9]{40}',head),'policy')
    path = f'{repo}/actions/runs/{run_id}'
    run = fetch(path)
    require(run['id']==run_id and run['event']=='workflow_dispatch'
            and run['repository']['full_name']==repo and run['head_repository']['full_name']==repo
            and run['head_branch']==base and run['head_sha']==policy['controller_sha']
            and re.fullmatch('[a-f0-9]{40}',run['head_sha'])
            and run['path']=='.github/workflows/reports.yml'
            and run['status']=='completed' and run['conclusion']=='success','untrusted workflow')
    ref=fetch(f'{repo}/branches/main')
    require(ref['commit']['sha']==run['head_sha'],'controller changed')
    listing=fetch(path+'/artifacts?per_page=100')
    require(listing['total_count']<=100,'pagination')
    attempt=run['run_attempt']
    matches=[a for a in listing['artifacts'] if a['name']==f'beesky-reports-{attempt}']
    require(len(matches)==1,'missing or duplicate report')
    item=matches[0]
    now=datetime.now(timezone.utc)
    created=datetime.fromisoformat(item['created_at'])
    require(not item['expired'] and datetime.fromisoformat(item['expires_at'])>now
            and timedelta(0)<=now-created<=timedelta(days=7)
            and type(item['id']) is int and 0<item['size_in_bytes']<=LIMIT,'expired or invalid report')
    raw=retrieve(f"{repo}/actions/artifacts/{item['id']}/zip")
    require(len(raw)<=LIMIT and 'sha256:'+hashlib.sha256(raw).hexdigest()==item['digest'],'artifact digest')
    try:
        with ZipFile(io.BytesIO(raw)) as archive:
            require(archive.namelist()==['summary.json'] and
                    archive.getinfo('summary.json').file_size<=LIMIT,'report contents')
            summary=json.loads(archive.read('summary.json'),object_pairs_hook=unique)
    except (BadZipFile,RuntimeError,EOFError,CompressionError) as exc:
        raise ValueError('unreadable artifact') from exc
    require(summary['head']==head and summary['repository']==repo and summary['run']==str(run_id),
            'wrong report origin')
    levels=summary['findings']
    require(set(levels)==set(TOOLS.values()),'missing scanner')
    for values in levels.values():
        require(isinstance(values,list) and len(values)<=10000 and all(v in LEVELS for v in values),
                'invalid findings')
    return f"github:{repo}:{run_id}:{attempt}:{item['id']}",levels

def summary_bytes(tool, levels, head, run):
    findings=[{'id':f'{tool}-{i+1}','severity':level} for i,level in enumerate(levels)]
    return json.dumps(dict(tool=tool,head=head,run=run,open=findings),sort_keys=True).encode()

def compare(audit, head, evidence):
    run, levels=evidence
    for key,tool in TOOLS.items():
        section=audit['checks'][key]
        raw=summary_bytes(tool,levels[tool],head,run)
        observed=[(f['id'],f['severity']) for f in section['open']]
        expected=[(f['id'],f['severity']) for f in json.loads(raw)['open']]
        require(section['source']==run and section['sha256']==hashlib.sha256(raw).hexdigest()
                and observed==expected,'unverified scan results')
