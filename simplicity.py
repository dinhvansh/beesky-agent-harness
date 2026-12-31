"""Advisory review of committed additions. Never emit source text."""
import hashlib
import json
import re
import subprocess
from collections import deque
from pathlib import PurePosixPath

from core import git, valid

SOURCE = {'.py', '.js', '.ts', '.jsx', '.tsx', '.mjs', '.go'}
DECISION = re.compile(r'\b(?:if|elif|for|while|case|catch|except|and|or)\b|&&|\|\|')
QUOTED = re.compile(r"""'(?:\\.|[^'\\])*'|"(?:\\.|[^"\\])*"|`(?:\\.|[^`\\])*`""")
HUNK = re.compile(r'^@@ -[\d,]+ \+(\d+)')
WINDOW = 6


def additions(patch):
    number = None
    for row in patch.split('\n'):
        match = HUNK.match(row)
        if match:
            number = int(match[1])
        elif number is not None and row.startswith('+'):
            yield number, row[1:].strip()
            number += 1


def blocks(patch):
    previous = 0
    block = []
    for line, code in additions(patch):
        if line != previous + 1 and block:
            yield block
            block = []
        previous = line
        if code and not code.startswith(('#', '//', '/*', '*')):
            block.append((line, code))
    if block:
        yield block


def complexity(block, python):
    size = decisions = 0
    for line, code in block:
        if python and code.startswith(('def ', 'async def ', 'class ')):
            decisions = size = 0
        size += 1
        logic = QUOTED.sub('', code).split('#' if python else '//', 1)[0]
        decisions += len(DECISION.findall(logic))
        if decisions >= 10:
            yield 'branches', line
        if size == 51:
            yield 'length', line


def duplicate(block, path, seen):
    window = deque(maxlen=WINDOW)
    for line, code in block:
        if code in ('{', '}', '};', ');'):
            continue
        window.append((line, code))
        if len(window) < WINDOW:
            continue
        key = tuple(value for _, value in window)
        start = window[0][0]
        other, first, end = seen.setdefault(key, (path, start, line))
        if other != path or end < start:
            return dict(rule='duplicate', path=path, line=start,
                        original=dict(path=other, line=first))


def inspect_file(path, patch, seen):
    findings = {}
    for block in blocks(patch):
        for rule, line in complexity(block, path.endswith('.py')):
            findings.setdefault(rule, dict(rule=rule, path=path, line=line))
        match = duplicate(block, path, seen)
        if match:
            findings.setdefault('duplicate', match)
    return findings.values()


def source_patch(start, head, path):
    spec = ':(literal)' + path
    entry = git('ls-tree', '-l', '-z', head, '--', spec)
    if not entry:  # Deleted file
        return ''
    mode, _, _, size = entry.split('\t', 1)[0].split()
    if not mode.startswith('100') or int(size) > 256_000:
        return None
    patch = git('diff', '--no-ext-diff', '--no-textconv', '--no-color',
                '--no-renames', '-U0', '--inter-hunk-context=0', start, head, '--', spec)
    if any(row.startswith('Binary files ') for row in patch.splitlines()):
        return None
    return patch


def review(base, head, paths):
    warnings = []
    skipped = []
    try:
        start = git('merge-base', base, head).strip()
        sources = [p for p in paths if PurePosixPath(p).suffix in SOURCE]
        skipped.extend(sources[40:])
        seen = {}
        total = 0
        for path in sources[:40]:
            patch = source_patch(start, head, path)
            if patch is None:
                skipped.append(path)
                continue
            total += sum(1 for _ in additions(patch))
            warnings.extend(inspect_file(path, patch, seen))
        if total > 400:
            warnings.append(dict(rule='large_change', added=total))
        return dict(status='partial' if skipped else 'complete', warnings=warnings, skipped=skipped)
    except (OSError, ValueError, subprocess.SubprocessError):
        return dict(status='unavailable', warnings=warnings, skipped=skipped)


def review_gate(report, base, head, task, review):
    """Require a trusted reviewer to disposition each finding, not a metric cutoff."""
    items = [{'finding': warning} for warning in report['warnings']]
    items.extend({'skipped': path} for path in report['skipped'])
    def fingerprint(value):
        return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=True,
                                        separators=(',', ':')).encode()).hexdigest()
    binding = dict(base=base, head=head, task=task, report=report)
    digest = fingerprint(binding)
    result = dict(status='PASS', report_digest=digest, items=items,
                  receipt=None, issues=[])
    if report['status'] not in ('complete', 'partial'):
        result.update(status='BLOCKED', issues=['Simplicity · phân tích chưa khả dụng'])
        return result
    if not items:
        return result

    record = review.get('simplicity')
    if not isinstance(record, dict) or record.get('report_digest') != digest:
        result.update(status='BLOCKED', issues=['Simplicity · thiếu review đúng báo cáo hiện tại'])
        return result
    decisions = record.get('decisions')
    if not isinstance(decisions, list) or len(decisions) != len(items):
        result.update(status='BLOCKED', issues=['Simplicity · cần giải trình từng mục'])
        return result
    for index, decision in enumerate(decisions, 1):
        if (not isinstance(decision, dict)
                or decision.get('decision') not in ('accepted', 'changes_required')
                or not valid(decision.get('reason'))
                or not valid(decision.get('evidence'))):
            result['status'] = 'BLOCKED'
            result['issues'].append(f'Simplicity · mục {index} thiếu kết luận hoặc bằng chứng')
        elif decision['decision'] == 'changes_required':
            if result['status'] != 'BLOCKED':
                result['status'] = 'FAILED'
            result['issues'].append(f'Simplicity · mục {index} cần sửa')
    if result['status'] == 'PASS':
        result['receipt'] = fingerprint(dict(report_digest=digest, decisions=decisions,
                                             reviewer=review.get('by')))
    return result
