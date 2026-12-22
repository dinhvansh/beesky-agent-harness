"""Local bot backend. Authorize the sender in the host application first."""
import asyncio
import json
import os
from urllib.request import Request, build_opener, ProxyHandler, HTTPRedirectHandler

TOOL={'type':'function','name':'beesky_check','description':'Read QA status for configured workspace',
      'parameters':{'type':'object','properties':{},'additionalProperties':False}}

class LocalOnly(HTTPRedirectHandler):
    def redirect_request(self,*args):
        return None

def status():
    req=Request('http://127.0.0.1:8765/v1/check',
                headers={'Authorization':'Bearer '+os.environ['BEESKY_TOKEN']})
    with build_opener(ProxyHandler({}),LocalOnly()).open(req,timeout=20) as r:
        obj=json.load(r)
    if obj.get('status') not in ('BLOCKED','FAILED','REVIEW_READY'):
        raise ValueError('Unknown result')
    return {'status':obj['status'],'issues_count':len(obj['issues'])}

def dispatch(name,arguments):
    if name!='beesky_check' or arguments!={}:
        raise ValueError('Unsupported tool or arguments')
    return json.dumps(status())

async def on_message(sender,text,allowed):
    if sender not in allowed or text.strip()!='!qa':
        return None
    try:
        obj=await asyncio.to_thread(status)
        return f"BeeSky · {obj['status']} · {obj['issues_count']} mục cần kiểm tra"
    except (KeyError,ValueError,OSError):
        return 'BeeSky · BLOCKED · kiểm tra dịch vụ'

if __name__=='__main__':
    print(dispatch('beesky_check',{}))
