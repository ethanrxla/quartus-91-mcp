from __future__ import annotations

import re
from pathlib import Path

# Quartus message lines. Quartus II 9.1 writes:
#   Error (10482): VHDL error at foo.vhd(4): object "c" is used but not declared File: C:/p/src/foo.vhd Line: 4
#   Warning: Found 2 output pins without output pin load capacitance assignment
#   Critical Warning: No exact pin location assignment(s) for 5 pins of 5 total pins
# The "(code)" is optional (only some messages carry an ID), and the source
# location trails the text. Newer releases may put it first as `File "x", Line n:`.
MSG_RE = re.compile(
    r'^(?P<severity>Critical Warning|Error|Warning|Info)'
    r'(?:\s+\((?P<code>\d+)\))?:\s+'
    r'(?:File\s+"(?P<lead_file>[^"]+)",\s+Line\s+(?P<lead_line>\d+):\s+)?'
    r'(?P<text>.+?)'
    r'(?:\s+File:\s+(?P<trail_file>.+?)\s+Line:\s+(?P<trail_line>\d+))?\s*$',
    re.IGNORECASE,
)

SEVERITY_ORDER = {'error': 0, 'critical warning': 1, 'warning': 2, 'info': 3}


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
                # Indented lines are sub-messages of the line above (e.g. the
                # "    Error: Peak virtual memory" footer of a failed stage).
                if line[:1].isspace():
                    continue
                m = MSG_RE.match(line.strip())
                if m:
                    msg: dict = {
                        'severity': m.group('severity').lower(),
                        'code': m.group('code'),
                        'text': m.group('text').strip(),
                        'file': str(path),
                    }
                    source_file = m.group('lead_file') or m.group('trail_file')
                    line_number = m.group('lead_line') or m.group('trail_line')
                    if source_file:
                        msg['source_file'] = source_file
                    if line_number:
                        msg['line_number'] = int(line_number)
                    messages.append(msg)

    # Uncoded Info lines are numerous; put errors and warnings first so the
    # limit never cuts them off (stable sort keeps file order within a severity).
    messages.sort(key=lambda msg: SEVERITY_ORDER.get(msg['severity'], len(SEVERITY_ORDER)))
    return {'ok': True, 'messages': messages[:limit]}


def read_timing_summary(project_path: str) -> dict:
    """Timing summaries from TimeQuest (*.sta.summary / *.sta.rpt) and, for
    Quartus II 9.1's default Classic Timing Analyzer, *.tan.summary / *.tan.rpt.
    Summary files are preferred; the full report is only used when no summary
    exists for that analyzer."""
    project = Path(project_path)
    summaries = []

    for analyzer in ('tan', 'sta'):
        paths = sorted(project.rglob(f'*.{analyzer}.summary')) or sorted(project.rglob(f'*.{analyzer}.rpt'))
        for path in paths:
            try:
                text = path.read_text(encoding='utf-8', errors='ignore')
            except Exception:
                continue
            if path.suffix == '.summary':
                lines = [line.strip() for line in text.splitlines()
                         if ':' in line and line.split(':', 1)[1].strip()]
            else:
                lines = [line.strip() for line in text.splitlines()
                         if any(kw in line.lower() for kw in ('slack', 'fmax', 'tpd', 'timing'))]
            summaries.append({'file': str(path), 'analyzer': analyzer, 'lines': lines[:50]})

    return {'ok': True, 'summaries': summaries}
