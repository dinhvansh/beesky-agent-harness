"""BeeSky 0.4 | offline review assistant. Does not execute commands from input."""
import json
import subprocess
from pathlib import Path

def require(condition, message):
    if not condition:
        raise ValueError(message)

def valid(value):
    return isinstance(value, str) and bool(value.strip())

def evaluate(task, proof, head, paths, *, github_review=False):
    require(all(valid(task[k]) for k in ('id','goal','author')), 'Thiếu thông tin công việc')
    for k in ('allow','criteria'):
        items = task[k]
        require(isinstance(items,list) and items and all(map(valid,items)) and len(set(items)) == len(items), 'Kiểm tra '+k)
    require(isinstance(paths,list) and paths and all(map(valid,paths)), 'Không có thay đổi để xét')
    require(valid(head), 'Thiếu commit')
    errors = []
    for p in paths:
        if not any(p == a or (a.endswith('/') and p.startswith(a)) for a in task['allow']):
            errors.append('Ngoài phạm vi · '+p)
    if proof['id'] != task['id'] or proof['head'] != head:
        errors.append('Bằng chứng sai công việc hoặc commit')
    for key in [*task['criteria'], 'CI']:
        record = proof['checks'].get(key,{})
        if record.get('pass') is not True or not valid(record.get('evidence')):
            errors.append('Cần kiểm tra · '+key)
    review = proof['review']
    if not github_review and (review.get('approved') is not True or not valid(review.get('by'))
        or review['by'].strip().casefold() == task['author'].strip().casefold()
        or not valid(review.get('evidence'))):
        errors.append('Thiếu xác nhận review độc lập')
    return errors

def git(*args):
    return subprocess.check_output(["git",*args],timeout=15,stderr=subprocess.PIPE).decode('utf8')

def inspect_repo(base):
    require(not git('status','--porcelain','--untracked-files=all'), 'Cần working tree sạch')
    head = git('rev-parse','HEAD').strip()
    ancestor = git('rev-parse','--verify','--end-of-options',base+'^{commit}').strip()
    start = git('merge-base', ancestor, head).strip()
    paths = git('diff','--no-renames','--name-only','-z',start,head,'--').split('\0')[:-1]
    return head, paths

def read(path):
    return json.loads(Path(path).read_text(encoding='utf8'))
