"""Convert already generated, trusted tool reports into redacted summaries."""
import hashlib
import json
from verified_reports import TOOLS, trusted, summary_bytes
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
    if task.get('github') or (state/'github.json').exists():
        run, levels=trusted(read(state/'github.json'),head)
        source={'run':run}
        items={k:(tool,levels[tool]) for k,tool in TOOLS.items()}
    else:
        source,items=local_reports(state,task,head)
    for key,(tool,levels) in items.items():
        summary=summary_bytes(tool,levels,head,source['run'])
        findings=json.loads(summary)['open']
        (folder/(key+'.txt')).write_bytes(summary)
        audit['checks'][key]=dict(open_count=len(findings),open=findings,completed=True,
            source=source['run'],sha256=hashlib.sha256(summary).hexdigest())
    write(path,audit)
    return {key:len(values[1]) for key,values in items.items()}

def levels_for(tool, data):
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
    return levels

def local_reports(state,task,head):
    inputs=state/'incoming'
    source=read(inputs/'source.json')
    require(source['head']==head and source['id']==task['id'] and valid(source['run']),'source')
    items={}
    for key,tool in TOOLS.items():
        meta=source[tool]
        file=inputs/(tool+'.json')
        raw=file.read_bytes()
        require(meta['completed'] is True and meta['sha256']==hashlib.sha256(raw).hexdigest(),'input')
        data=json.loads(raw)
        items[key]=(tool,levels_for(tool,data))
    return source,items
