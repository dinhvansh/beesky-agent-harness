"""Project-scoped read-only library. Never extract or run files from the archive."""
import io
import re
import hashlib
import zipfile
import zlib
from pathlib import Path

BUILTINS=('context','business','process','data','access','ux','scenarios',
          'tdd','debug','ui','architecture','security','review','verify')
NAME=re.compile(r'[a-z0-9][a-z0-9-]{0,63}')
LIMIT=4*1024*1024


def require(ok,reason):
    if not ok:
        raise ValueError(reason)


def load(path):
    path=Path(path)
    require(not path.is_symlink() and path.is_file() and path.stat().st_size<=LIMIT,'Invalid archive')
    raw=path.read_bytes()
    docs={}
    found=set()
    try:
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            items=z.infolist()
            require(0<len(items)<=512 and sum(i.file_size for i in items)<=LIMIT,'Archive limits')
            seen=set()
            for item in items:
                key=item.filename.rstrip('/')
                parts=key.split('/')
                require(NAME.fullmatch(parts[0]) and key.casefold() not in seen
                        and all(p not in ('.','..','') and re.fullmatch(r'[A-Za-z0-9_.-]+',p) for p in parts)
                        and not item.flag_bits&1 and (item.external_attr>>16)&0o170000!=0o120000,'Unsafe archive member')
                seen.add(key.casefold())
                if item.is_dir():
                    continue
                require(len(parts)>=2 and item.file_size<=512*1024,'Invalid archive member')
                content=z.read(item)
                found.add(parts[0])
                if parts[1:] == ['SKILL.md']:
                    doc=content.decode('utf-8-sig').replace('\r\n','\n')
                    meta,sep,body=doc[4:].partition('\n---\n')
                    require(doc.startswith('---\n') and sep and body.strip() and
                            re.findall(r'^name:[ \t]*([^\n]+)$',meta,re.M)==[parts[0]]
                            and re.search(r'^description:[ \t]*\S',meta,re.M),'Invalid skill metadata')
                    docs[key]=doc
                elif parts[1]=='references' and key.endswith(('.md','.dbml','.puml','.txt')):
                    docs[key]=content.decode('utf-8-sig')
    except (zipfile.BadZipFile,zlib.error,RuntimeError,NotImplementedError) as exc:
        raise ValueError('Cannot read ZIP') from exc
    require(found and all(f'{s}/SKILL.md' in docs for s in found),'Missing SKILL.md')
    return raw,docs,sorted('local-'+s for s in found)


def library(folder):
    path=folder/'private.zip'
    if not path.exists():
        return {},[]
    raw,docs,names=load(path)
    require(hashlib.sha256(raw).hexdigest()==(folder/'private.sha256').read_text().strip(),
            'Archive changed. Review it before importing again.')
    return docs,names


def show(folder,name,ref=None):
    docs,names=library(folder)
    if not name or name=='list':
        return '\n'.join([*BUILTINS,*names])
    if name in BUILTINS:
        require(ref is None,'Only private skills have references')
        return (Path(__file__).parent/'skills'/name/'SKILL.md').read_text(encoding='utf8')
    require(name in names,'Unknown skill')
    prefix=name[6:]+'/'
    if ref:
        require(ref.startswith('references/') and prefix+ref in docs,'Unknown reference')
        return docs[prefix+ref]
    refs=sorted(k[len(prefix):] for k in docs if k.startswith(prefix+'references/'))
    return docs[prefix+'SKILL.md']+('\nReferences\n'+'\n'.join(refs) if refs else '')


def route(task,available=()):
    text=' '.join([task['goal'],*task['criteria']]).casefold()
    out=['context','business']
    def add(name):
        if 'local-'+name in available:
            out.append('local-'+name)
    add('clarify-project-business')
    def has(pattern):
        return re.search(pattern,text) is not None
    if has(r'phê duyệt|duyệt|workflow|approve|approval|trạng thái|quy trình|bpmn|swimlane|luồng|\bstate\b|activity'):
        out.append('process')
        if has('bpmn'):
            add('bpmn')
        elif has('swimlane|phân làn'):
            add('activity-swimlane')
        else:
            add('d2-activity' if has(r'\bd2\b') else 'activity')
        if has(r'trạng thái|\bstate\b|duyệt|approval'):
            add('state')
    if has(r'phân quyền|vai trò|permission|role|use case|duyệt|approval|quyền truy cập'):
        out.append('access')
        add('usecase-diagram')
    if has(r'\b(api|webhook|sequence)\b|tích hợp|gọi dịch vụ'):
        add('sequence')
    if has(r'\b(erd|dbml|database|schema|sql|dbdiagram)\b|cơ sở dữ liệu|mô hình dữ liệu'):
        out.append('data')
        add('dbdiagram' if has('dbml|dbdiagram') else ('d2-erd' if has(r'\bd2\b') else 'erd'))
    out.append('architecture')
    if has(r'kiến trúc|architecture|component diagram'):
        add('d2-architect')
    if task['ui']:
        out.append('ux')
        if has(r'\bantd\b|ant design'):
            add('ant-design-enterprise-ui-ux')
    out+=['scenarios','tdd']
    if task['ui']:
        out.append('ui')
    return out+['security','review','verify']
