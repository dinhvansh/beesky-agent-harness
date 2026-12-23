"""Read Git objects only. Never print matched data or child process diagnostics."""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

REPORT = re.compile(rb'(^|/)(pw-output[^/]*\.json$|playwright-report/|test-results/|blob-report/|trace\.zip$|\.env(?:$|\.(?!example$|sample$|template$)))', re.I)
ENV = re.compile(rb'(?:\.\.\.\s*process\s*\.\s*env\b|env\s*:\s*process\.env\b)')
KEY = re.compile(rb"""(?i)\b[\w-]*(?:token|authorization|api[_-]?key|password|_pat)["']?\s*[:=]\s*["']?(?:bearer\s+)?[a-z0-9_./+=-]{16,}""")
JWT = re.compile(rb'eyJ[\w-]{8,}\.eyJ[\w-]{8,}\.[\w-]{10,}')
CONFIG = re.compile(rb'(^|/)playwright[^/]*config\.[cm]?[jt]s$', re.I)


def git(*args):
    return subprocess.check_output(['git', *args], stderr=subprocess.DEVNULL, timeout=30)


def inspect(path, data):
    if REPORT.search(path):
        return 'generated-report-or-env'
    if CONFIG.search(path) and ENV.search(data):
        return 'playwright-environment'
    if JWT.search(data) or KEY.search(data):
        return 'credential'
    if data.lstrip().startswith(b'{') and b'webServer' in data and b'"env"' in data and b'"suites"' in data:
        return 'playwright-report-env'


def changes(scope, refs):
    flags=['--raw','--no-abbrev','--no-renames','-z']
    rev='index'
    if scope=='staged':
        raw=git('diff','--cached',*flags)
    else:
        if git('rev-parse','--is-shallow-repository').strip() != b'false':
            raise ValueError
        revs=['--all','HEAD',*refs] if scope=='history' else refs
        raw=git('log','--root','-m','--format=@%H',*flags,*revs,'--')
    fields=iter(raw.split(b'\0'))
    seen=set()
    for meta in fields:
        if not meta:
            continue
        if meta.startswith(b'@'):
            rev=meta[1:13].decode('ascii')
            continue
        path=next(fields,None)
        if not path or not meta.lstrip().startswith(b':'):
            raise ValueError
        _,mode,_,oid,status=meta.split()
        if status == b'D' or mode == b'160000' or (oid,path) in seen:
            continue
        seen.add((oid,path))
        yield rev,path,oid


def inspect_changes(scope, refs):
    with subprocess.Popen(['git','cat-file','--batch'],stdin=subprocess.PIPE,
                          stdout=subprocess.PIPE,stderr=subprocess.DEVNULL) as proc:
        for rev,path,oid in changes(scope,refs):
            proc.stdin.write(oid+b'\n')
            proc.stdin.flush()
            actual,kind,size=proc.stdout.readline().split()
            if actual!=oid or kind!=b'blob':
                raise ValueError
            if int(size)>16*1024*1024:
                return ['oversize · '+rev]
            data=proc.stdout.read(int(size))
            if proc.stdout.read(1)!=b'\n':
                raise ValueError
            reason=inspect(path,data)
            if reason:
                return [reason+' · '+rev]
    if proc.returncode:
        raise ValueError
    return []


def scan(scope, refs=()):
    try:
        if git('rev-parse','--show-prefix').strip():
            raise ValueError
        if scope not in ('staged','history','range'):
            raise ValueError
        if scope == 'range' and not refs:
            raise ValueError
        if any(not re.fullmatch(r'[0-9a-f]{40,64}(?:\.\.[0-9a-f]{40,64})?',v) for v in refs):
            raise ValueError
        findings=inspect_changes(scope,refs)
        if findings:
            return findings
        with tempfile.TemporaryDirectory() as tmp:
            config=Path(tmp)/'rules.toml'
            config.write_text('[extend]\nuseDefault = true\n')
            revs=['--all','HEAD',*refs] if scope=='history' else refs
            opts=['--staged'] if scope=='staged' else ['--log-opts=-m '+' '.join(revs)]
            result=subprocess.run(['gitleaks','git','--redact=100','--no-banner','--log-level','error',
                '--config',str(config),'--gitleaks-ignore-path',tmp,
                '--ignore-gitleaks-allow','--exit-code','42',*opts,'.'],
                stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,timeout=120)
            if result.returncode==42:
                return ['gitleaks']
            if result.returncode or result.stderr:
                raise ValueError
        return []
    except (ValueError,OSError,subprocess.SubprocessError):
        return ['scan-incomplete']


def install():
    if subprocess.run(['git','config','--get','core.hooksPath'],capture_output=True).returncode!=1:
        raise ValueError
    hooks=Path(os.fsdecode(git('rev-parse','--git-path','hooks').rstrip(b'\n')))
    hooks.mkdir(exist_ok=True)
    scripts={hooks/('pre-'+name):'#!/bin/sh\nexec beesky secrets '+mode+'\n'
             for name,mode in [('commit','staged'),('push','push')]}
    for path,script in scripts.items():
        if hooks.is_symlink() or path.is_symlink() or (path.exists() and path.read_text()!=script):
            raise ValueError
    for path,script in scripts.items():
        if not path.exists():
            with path.open('x') as f:
                f.write(script)
        path.chmod(0o755)


def main(argv=None):
    parser=argparse.ArgumentParser()
    parser.add_argument('scope',choices=['staged','history','install','push'])
    scope=parser.parse_args(argv).scope
    try:
        if scope=='install':
            install()
            issues=[]
        elif scope=='push':
            refs=[line.split()[1] for line in sys.stdin]
            issues=scan('history',[v for v in refs if v.strip('0')])
        else:
            issues=scan(scope)
    except (ValueError,OSError,IndexError,subprocess.SubprocessError):
        issues=['hook-conflict-or-error']
    print(json.dumps(dict(scope=scope,status='BLOCKED' if issues else 'OK',issues=issues)))
    return 2 if issues else 0


if __name__=='__main__':
    sys.exit(main())
