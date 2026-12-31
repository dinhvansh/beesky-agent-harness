"""Acceptance of normalized, externally produced security evidence."""
import hashlib
import json
from datetime import date, datetime, timezone
from core import valid, require

DOMAINS=('sast','dependencies','secrets','access','privacy','infrastructure','agent')
LEVELS=('critical','high','medium','low')

def unique(entries):
    data={}
    for k,v in entries:
        require(k not in data,'Duplicate field')
        data[k]=v
    return data

def independent(person,author):
    return valid(person) and person.strip().casefold()!=author.strip().casefold()

def evaluate_security(state,task,head):
    folder=state/'security'
    counts=dict.fromkeys(LEVELS,0)
    issues=[]
    blocked=[]
    try:
        require(not folder.is_symlink(),'folder')
        report=folder/'audit.json'
        require(not report.is_symlink() and report.is_file() and report.stat().st_size<=2**20,'report')
        data=json.loads(report.read_text(encoding='utf8'),object_pairs_hook=unique)
        require(data['schema']=='beesky-security-1' and data['id']==task['id']
                and data['head']==head,'binding')
        require(set(data['checks'].keys())==set(DOMAINS),'checks')
        if not independent(data['reviewer'],task['author']) or data['approved'] is not True:
            issues.append('Chưa có duyệt bảo mật độc lập')
        if task.get('github') or (state/'github.json').exists():
            from verified_reports import trusted, compare
            from core import read
            try:
                compare(data,head,trusted(read(state/'github.json'),head))
            except (ValueError,KeyError,TypeError,AttributeError,OSError,RecursionError):
                blocked.append('Unverified or expired CI evidence')
        today=datetime.now(timezone.utc).date()
        for key in DOMAINS:
            section=data['checks'][key]
            evidence=folder/(key+'.txt')
            if (section['completed'] is not True or not valid(section['source'])
                or evidence.is_symlink() or not evidence.is_file()
                or not 0<evidence.stat().st_size<=8*1024*1024):
                blocked.append(key+' · thiếu báo cáo hoàn chỉnh')
                continue
            raw=evidence.read_bytes()
            if not raw.strip() or hashlib.sha256(raw).hexdigest()!=section['sha256']:
                issues.append(key+' · báo cáo rỗng hoặc sai SHA-256')
                continue
            findings=section['open']
            require(isinstance(findings,list) and type(section['open_count']) is int
                    and section['open_count']==len(findings),'count')
            seen=set()
            for f in findings:
                level=f['severity']
                require(level in LEVELS and valid(f['id']) and f['id'] not in seen,'finding')
                seen.add(f['id'])
                counts[level]+=1
                if level in ('critical','high'):
                    issues.append(key+' · '+level.upper())
                elif level=='medium':
                    ex=f.get('exception') or {}
                    try:
                        expires=date.fromisoformat(ex.get('until',''))
                    except (ValueError,TypeError):
                        expires=date.min
                    if not (independent(ex.get('by'),task['author']) and valid(ex.get('reason'))
                            and valid(ex.get('ticket')) and today<=expires):
                        issues.append(key+' · MEDIUM chưa có ngoại lệ hợp lệ')
    except (KeyError,TypeError,ValueError,AttributeError,OSError,RecursionError):
        blocked.append('Thiếu hồ sơ bảo mật, sai cấu trúc hoặc sai mã việc/HEAD')
    return {'status':'BLOCKED' if blocked else 'FAILED' if issues else 'REVIEW_READY',
            'issues':list(dict.fromkeys(blocked+issues)),'counts':counts}
