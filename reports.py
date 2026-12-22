"""Convert already generated, trusted tool reports into redacted summaries."""
import hashlib
from core import read,require,valid
from automation import write

def import_reports(state,head):
    task=read(state/'task.json')
    folder=state/'security'
    path=folder/'audit.json'
    audit=read(path)
    require(audit['head']==head and audit['id']==task['id'],'wrong audit')
    # An interrupted refresh must never leave a previous approval effective.
    audit['approved']=False
    audit['reviewer']=''
    for key in ('sast','dependencies','secrets'):
        audit['checks'][key]['completed']=False
    write(path,audit)
    inputs=state/'incoming'
    source=read(inputs/'source.json')
    require(source['head']==head and source['id']==task['id'] and valid(source['run']),'source')
    items={}
    for key,tool in [('sast','bandit'),('dependencies','pip-audit'),('secrets','gitleaks')]:
        meta=source[tool]
        file=inputs/(tool+'.json')
        raw=file.read_bytes()
        require(meta['completed'] is True and meta['sha256']==hashlib.sha256(raw).hexdigest(),'input')
        import json
        data=json.loads(raw)
        if tool=='bandit':
            require(data['errors']==[] and isinstance(data['results'],list)
                    and data['metrics']['_totals']['loc']>0,'bandit')
            levels=[f['issue_severity'].lower() for f in data['results']]
        elif tool=='pip-audit':
            deps=data['dependencies']
            require(isinstance(deps,list) and deps and all('skip_reason' not in d and isinstance(d['vulns'],list) for d in deps),'dependencies')
            levels=['high' for d in deps for _ in d['vulns']]
        else:
            require(isinstance(data,list),'secrets')
            levels=['critical']*len(data)
        require(all(l in ('high','medium','low','critical') for l in levels),'severity')
        items[key]=(tool,levels)
    for key,(tool,levels) in items.items():
        findings=[{'id':f'{tool}-{i+1}','severity':level} for i,level in enumerate(levels)]
        summary=json.dumps({'tool':tool,'head':head,'run':source['run'],'open':findings},sort_keys=True).encode()
        (folder/(key+'.txt')).write_bytes(summary)
        audit['checks'][key]=dict(open_count=len(findings),open=findings,completed=True,
            source=source['run'],sha256=hashlib.sha256(summary).hexdigest())
    write(path,audit)
    return {key:len(values[1]) for key,values in items.items()}
