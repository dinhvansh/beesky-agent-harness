"""Collect only sanitized findings on a trusted runner. Never import target code."""
from pathlib import Path
import json
import os
import re
import subprocess
import sys
import tempfile

from reports import levels_for

def collect(repo, head, output):
    if not re.fullmatch('[a-f0-9]{40}', head):
        raise ValueError('invalid head')
    actual = subprocess.check_output(['git','-C',str(repo),'rev-parse','HEAD'], text=True).strip()
    if actual != head or any(p.is_symlink() for p in repo.rglob('*')):
        raise ValueError('unexpected checkout')
    with tempfile.TemporaryDirectory() as d:
        tmp = Path(d)
        # Only pass pinned public package names, never URLs, options or build instructions.
        pins = [line.strip() for line in (repo/'requirements.txt').read_text().splitlines()
                if line.strip() and not line.lstrip().startswith('#')]
        if not pins or not all(re.fullmatch(r'[a-zA-Z0-9][a-zA-Z0-9._-]*==[0-9][a-zA-Z0-9.]*', p) for p in pins):
            raise ValueError('expected exact requirement pins')
        (tmp/'pins.txt').write_text('\n'.join(pins))
        # Ignore project-specific Gitleaks configuration and allow comments.
        (tmp/'config.toml').write_text('[extend]\nuseDefault = true\n')
        (tmp/'ignore').touch()
        commands = {
            'bandit':['bandit','-r',str(repo),'-f','json','-o','bandit.json'],
            'pip-audit':['pip-audit','-r','pins.txt','--no-deps','--disable-pip','-f','json','-o','pip-audit.json'],
            'gitleaks':['gitleaks','git',str(repo),'--redact=100','--ignore-gitleaks-allow',
                        '--config',str(tmp/'config.toml'),'--gitleaks-ignore-path',str(tmp/'ignore'),
                        '--report-format','json','--report-path','gitleaks.json','--exit-code','42']}
        findings = {}
        for tool, argv in commands.items():
            proc = subprocess.run(argv, cwd=tmp, timeout=180, stdin=subprocess.DEVNULL,
                                  stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            if proc.returncode not in (0, 42 if tool == 'gitleaks' else 1):
                raise ValueError(tool)
            data = json.loads((tmp/(tool+'.json')).read_bytes())
            levels = levels_for(tool, data)
            if bool(levels) != bool(proc.returncode):
                raise ValueError('inconsistent scanner result')
            if tool == 'pip-audit' and len(data['dependencies']) != len(pins):
                raise ValueError('dependency coverage')
            findings[tool] = levels
        output.write_text(json.dumps(dict(head=head, run=os.environ['GITHUB_RUN_ID'],
                                         repository=os.environ['GITHUB_REPOSITORY'], findings=findings)))

if __name__ == '__main__':
    try:
        collect(Path(sys.argv[1]).resolve(), os.environ['TARGET_HEAD'], Path(sys.argv[2]))
    except (ValueError, TypeError, KeyError, AttributeError, OSError, subprocess.SubprocessError):
        sys.exit('BLOCKED: missing or incomplete scanner evidence')
