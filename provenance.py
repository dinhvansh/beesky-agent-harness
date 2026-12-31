"""Read-only GitHub checks for a trusted operator-provided PR policy."""
import json
import os
import re
from urllib.request import Request,build_opener,HTTPRedirectHandler
from core import require,valid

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

def verify(policy,head,claimed,fetch=github,*,simplicity_receipt=None):
    repo=policy['repository']
    number=policy['pr']
    require(re.fullmatch(r'[\w.-]+/[\w.-]+',repo) and '..' not in repo and
            type(number) is int and number>0 and re.fullmatch('[a-f0-9]{40,64}',head),'origin')
    require(valid(policy['workflow']) and valid(policy['base']) and valid(claimed),'policy')
    allowed=policy['reviewers']
    require(isinstance(allowed,list) and allowed and all(valid(x) for x in allowed),'reviewers')
    url=f'{repo}/pulls/{number}'
    pr=fetch(url)
    require(pr['base']['repo']['full_name']==repo and pr['base']['ref']==policy['base']
            and pr['head']['repo']['full_name']==repo and pr['head']['sha']==head
            and pr['state']=='open','PR scope')
    author=pr['user']['login'].casefold()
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
    who=claimed.strip().casefold()
    vote=votes.get(who,{})
    if (who==author or who not in [x.casefold() for x in allowed] or vote.get('state')!='APPROVED'
        or vote.get('commit_id')!=head or vote['user'].get('type')!='User'
        or any(r['state']=='CHANGES_REQUESTED' for r in votes.values())):
        errors.append('Thiếu review GitHub độc lập trên HEAD hoặc còn yêu cầu sửa')
    elif not re.fullmatch(r'[a-z0-9-]+',who) or fetch(
            f'{repo}/collaborators/{who}/permission')['permission'] not in ('admin','maintain','write'):
        errors.append('Reviewer lacks write access')
    elif simplicity_receipt is not None:
        marker = 'BeeSky-Simplicity: '+simplicity_receipt
        body = vote.get('body') or ''
        if marker not in body.splitlines():
            errors.append('Simplicity · review GitHub thiếu xác nhận đúng hồ sơ')
    return {'run':run['id'],'issues':errors}
