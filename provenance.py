"""Read-only GitHub checks for a trusted operator-provided PR policy."""
import json
import os
import re
from urllib.request import Request,build_opener,HTTPRedirectHandler
from core import require,valid

CODEX_ID = 199175422
CODEX_LOGIN = 'chatgpt-codex-connector[bot]'
SUMMARY = '<!-- codex-pull-request-review-summary -->'
STATE_PREFIX = '<!-- codex-review-state:v1 '

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args):
        return None

def request(path):
    headers={'Accept':'application/vnd.github+json','User-Agent':'beesky-local'}
    if os.getenv('BEESKY_GITHUB_TOKEN'):
        headers['Authorization']='Bearer '+os.environ['BEESKY_GITHUB_TOKEN']
    return Request('https://api.github.com/repos/'+path,headers=headers)

def github(path):
    req=request(path)
    with build_opener(NoRedirect()).open(req,timeout=8) as res:
        return json.load(res)

def codex_pass(comments, head):
    """Recognize the observed bot summary only; fail closed on schema changes."""
    summaries = [c for c in comments
                 if c.get('user', {}).get('id') == CODEX_ID
                 and c['user'].get('login') == CODEX_LOGIN
                 and c['user'].get('type') == 'Bot'
                 and isinstance(c.get('body'), str)
                 and c['body'].startswith(SUMMARY+'\n')]
    if len(summaries) != 1:
        return False
    lines = [line for line in summaries[0]['body'].splitlines()
             if line.startswith(STATE_PREFIX)]
    if len(lines) != 1 or not lines[0].endswith(' -->'):
        return False
    try:
        state = json.loads(lines[0][len(STATE_PREFIX):-4])['code_review']
        return (state['commit_sha'] == head and state['status'] == 'completed'
                and state['has_any_findings'] is False
                and state['has_unresolved_findings'] is False)
    except (ValueError, KeyError, TypeError):
        return False


def verify(policy,head,fetch=github,*,base_sha):
    repo=policy['repository']
    number=policy['pr']
    require(re.fullmatch(r'[\w.-]+/[\w.-]+',repo) and '..' not in repo and
            type(number) is int and number>0 and re.fullmatch('[a-f0-9]{40,64}',head),'origin')
    require(valid(policy['workflow']) and valid(policy['base']) and
            re.fullmatch('[a-f0-9]{40,64}',base_sha),'policy')
    url=f'{repo}/pulls/{number}'
    pr=fetch(url)
    require(pr['base']['repo']['full_name']==repo and pr['base']['ref']==policy['base']
            and pr['head']['repo']['full_name']==repo and pr['head']['sha']==head
            and pr['base']['sha']==base_sha and pr['state']=='open'
            and pr.get('user',{}).get('id')!=CODEX_ID
            and pr.get('draft') is False,'PR scope')
    runs=fetch(f'{repo}/actions/runs?head_sha={head}&event=pull_request&per_page=100')
    require(runs['total_count']<=100,'pagination')
    matches=[r for r in runs['workflow_runs'] if r['head_sha']==head and r['path']==policy['workflow']
             and r['event']=='pull_request' and r['repository']['full_name']==repo
             and any(p['number']==number for p in r['pull_requests'])]
    require(matches,'no matching workflow')
    run=max(matches,key=lambda r:r['id'])
    errors=[]
    if run['status']!='completed' or run['conclusion']!='success':
        errors.append('CI chưa đạt trên HEAD')
    reviews=fetch(url+'/reviews?per_page=100')
    require(len(reviews)<100,'pagination')
    votes={}
    for review in reviews:
        login=review['user']['login'].casefold()
        if review['state'] in ('APPROVED','CHANGES_REQUESTED','DISMISSED'):
            votes[login]=review
    comments=fetch(f'{repo}/issues/{number}/comments?per_page=100')
    require(len(comments)<100,'pagination')
    if not codex_pass(comments,head):
        errors.append('Codex · thiếu review hoàn tất không có finding trên HEAD')
    if any(r['state']=='CHANGES_REQUESTED' for r in votes.values()):
        errors.append('GitHub · còn yêu cầu sửa')
    return {'run':run['id'],'issues':errors}
