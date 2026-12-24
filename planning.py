"""Build a draft from the task contract. Never infer approval or test results."""
import json
from pathlib import Path

PERSISTENCE_RULE = """## Durable business data
Store customer records, drafts, transactions and business state in the project's
durable database outside the deployable app and disposable container filesystem.
Never use JSON files, local files, browser storage, memory or mocks as the
source of truth. JSON payloads, configuration, test fixtures and exports are fine.
On database failure, fail visibly. Never silently fall back to files, report
a successful save, reset data or reseed existing records during deployment.
Every application with persistent data must have automated backups covering
the database, attachments and required metadata. Use approved infrastructure
or supply a tested backup job, with a named owner, schedule, retention, loss
and recovery targets, encrypted independent storage and failure/staleness alerts.
Before risky changes verify a recovery point. Test restoring to an isolated
environment, check integrity, file links and readback, and record redacted
evidence. Missing backup or restore proof blocks release. Never activate
production schedules, access customer records or restore over live data here.
Before replacing a legacy store, preserve all versions and verify a restorable
backup. Reconcile IDs and conflicting edits including writes after deployment.
No blind overwrite. Require an approved, repeatable migration and rollback plan.
In isolated tests, write synthetic data through the app, verify committed rows,
recreate the app with the same database and read back via a fresh session.
Verify updates, failed writes and migration retries. Block sign-off if the
database, migration safety or persistence evidence is missing. Never test on
customer data or perform an unapproved deployment."""

FIELDS=('actor','given','when','then')
KINDS=('happy','exception')


def draft(task):
    cases=[]
    for i,criterion in enumerate(task['criteria'],1):
        for kind in KINDS:
            cases.append(dict(id=f'AC{i}-{kind}',criterion=criterion,kind=kind,
                              actor='',given='',when='',then=criterion if kind=='happy' else ''))
    return dict(task=task['id'],goal=task['goal'],ui=task['ui'],confirmed=[],assumptions=[],
                questions=[],cases=cases)


def gaps(task,doc):
    if not isinstance(doc,dict) or doc.get('task')!=task['id'] or doc.get('goal')!=task['goal'] or doc.get('ui') is not task['ui']:
        return ['Plan does not match task']
    errors=[]
    for key in ('confirmed','assumptions','questions'):
        if not isinstance(doc.get(key),list) or not all(isinstance(s,str) and s.strip() for s in doc[key]):
            return ['Invalid '+key]
    if not doc['confirmed']:
        errors.append('Missing confirmed rules and sources')
    if doc['questions']:
        errors.append('Unresolved business questions')
    expected={item['id']:item for item in draft(task)['cases']}
    if not isinstance(doc.get('cases'),list):
        return ['Missing scenarios']
    for item in doc['cases']:
        if not isinstance(item,dict) or not isinstance(item.get('id'),str):
            return ['Invalid scenario']
        ref=expected.pop(item['id'],None)
        if not ref or ref['criterion']!=item.get('criterion') or ref['kind']!=item.get('kind'):
            errors.append('Duplicate, unknown or stale case')
            continue
        for key in FIELDS:
            if not isinstance(item.get(key),str) or not item[key].strip():
                errors.append(f"{item['id']} · {key}")
    return errors+['Missing '+i for i in expected]


def render(task,doc):
    lines=['# '+task['id']+' · '+task['goal'],'','Bản thiết kế kiểm thử. Chưa có kết quả thực thi.']
    for key,title in [('confirmed','Đã xác nhận và nguồn'),('assumptions','Giả định'),('questions','Cần làm rõ')]:
        lines.extend(['','## '+title,''])
        lines.extend('- '+s for s in doc[key])
    for item in doc['cases']:
        lines+=['','## '+item['id']+' · '+item['criterion'],'']
        for key in FIELDS:
            lines.append('- '+key.upper()+' '+(item.get(key) or '___'))
    return '\n'.join(lines)+'\n'


def plan_errors(state,task):
    if not task.get('require_plan'):
        return []
    doc=json.loads((Path(state)/'plan.json').read_text(encoding='utf8'))
    return ['Plan · '+s for s in gaps(task,doc)]
