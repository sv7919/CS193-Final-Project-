"""Validate the planner's Markdown tables and emit assignment JSON."""
import datetime
import json
from pathlib import Path
import re
import sys

HEADERS = {'Classes': ['Class code', 'Class name'],
           'Assignments': ['Title', 'Due date', 'Priority', 'Class']}


def parse_note(text):
    tables = {}
    section = None
    fence = None
    for number, line in enumerate(text.splitlines(), 1):
        stripped = line.strip()
        if stripped.startswith(('```', '~~~')):
            marker = stripped[:3]
            if fence is None:
                fence = marker
            elif fence == marker:
                fence = None
            continue
        if fence:
            continue
        if re.match(r'^#{1,6}\s', stripped):
            section = None
            for name in HEADERS:
                if stripped == '## ' + name:
                    if name in tables:
                        raise ValueError(f'line {number}: duplicate {name} section')
                    section = name
                    tables[name] = []
            continue
        if section and stripped:
            if not (stripped.startswith('|') and stripped.endswith('|')):
                if not tables[section] and '|' not in stripped:
                    continue
                raise ValueError(f'line {number}: expected a table row inside {section}')
            cells = [cell.strip() for cell in stripped[1:-1].split('|')]
            tables[section].append((number, cells))
    for name, header in HEADERS.items():
        rows = tables.get(name, [])
        if name == 'Assignments' and rows and rows[0][1] == header + ['Exam date']:
            header = header + ['Exam date']
        if len(rows) < 2 or rows[0][1] != header:
            raise ValueError(f'{name}: missing table or incorrect column names; expected {header}')
        if len(rows[1][1]) != len(header) or not all(re.fullmatch(r':?-{3,}:?', c) for c in rows[1][1]):
            raise ValueError(f'line {rows[1][0]}: invalid table separator')
        for number, cells in rows[2:]:
            if len(cells) != len(header):
                raise ValueError(f'line {number}: expected {len(header)} cells; do not use pipes inside cells')
    classes = set()
    for number, (code, name) in tables['Classes'][2:]:
        if not code or not name or code in classes:
            raise ValueError(f'line {number}: class code/name must be nonempty and class code unique')
        classes.add(code)
    tasks = []
    for number, cells in tables['Assignments'][2:]:
        title, due, priority, code = cells[:4]
        exam = cells[4] if len(cells) == 5 else ''
        if not title:
            raise ValueError(f'line {number}: assignment title is required')
        if code not in classes:
            raise ValueError(f'line {number}: unknown class {code!r}; add it to Classes first')
        for field, value in [('due date', due), ('exam date', exam)]:
            if field == 'exam date' and not value:
                continue
            try:
                if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', value):
                    raise ValueError()
                datetime.date.fromisoformat(value)
            except ValueError:
                raise ValueError(f'line {number}: {field} must be a real YYYY-MM-DD date') from None
        if priority and priority not in ('1', '2', '3', '4', '5'):
            raise ValueError(f'line {number}: priority must be blank or an integer from 1 to 5')
        tasks.append({'title': title, 'due_date': due, 'priority': int(priority) if priority else 3,
                      'class': code, 'exam_date': exam or None, 'completed': False})
    return tasks


if __name__ == '__main__':
    try:
        if len(sys.argv) != 2:
            raise ValueError('Usage: python3 lib/obsidian.py NOTE.md')
        tasks = parse_note(Path(sys.argv[1]).read_text(encoding='utf-8-sig'))
        print(json.dumps(tasks, ensure_ascii=False))
    except (ValueError, OSError) as error:
        sys.exit(f'Error: {error}')
