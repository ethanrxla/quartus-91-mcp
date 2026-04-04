from __future__ import annotations

import re
from pathlib import Path

# Matches Quartus 9.1 message format:
#   Error (12007): <text>
#   Warning (10236): File "src/foo.vhd", Line 42: <text>
#   Info (12021): <text>
MSG_RE = re.compile(
    r'^(?P<severity>Error|Warning|Info)\s+\((?P<code>\d+)\):\s+'
    r'(?:File\s+"(?P<source_file>[^"]+)",\s+Line\s+(?P<line_number>\d+):\s+)?'
    r'(?P<text>.+)$',
    re.IGNORECASE,
)


def read_recent_messages(project_path: str, limit: int = 50) -> dict:
    project = Path(project_path)
    messages = []

    for ext in ('*.rpt', '*.log'):
        for path in project.rglob(ext):
            try:
                text = path.read_text(encoding='utf-8', errors='ignore')
            except Exception:
                continue
            for line in text.splitlines():
                m = MSG_RE.match(line.strip())
                if m:
                    msg: dict = {
                        'severity': m.group('severity').lower(),
                        'code': m.group('code'),
                        'text': m.group('text').strip(),
                        'file': str(path),
                    }
                    if m.group('source_file'):
                        msg['source_file'] = m.group('source_file')
                    if m.group('line_number'):
                        msg['line_number'] = int(m.group('line_number'))
                    messages.append(msg)

    return {'ok': True, 'messages': messages[:limit]}


def read_timing_summary(project_path: str) -> dict:
    project = Path(project_path)
    summaries = []

    for path in project.rglob('*.sta.rpt'):
        try:
            text = path.read_text(encoding='utf-8', errors='ignore')
        except Exception:
            continue
        interesting = [
            line.strip()
            for line in text.splitlines()
            if any(kw in line.lower() for kw in ('slack', 'fmax', 'timing'))
        ]
        summaries.append({'file': str(path), 'lines': interesting[:50]})

    return {'ok': True, 'summaries': summaries}
