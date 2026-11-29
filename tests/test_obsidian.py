import importlib.util
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('obsidian', ROOT / 'lib/obsidian.py')
obsidian = importlib.util.module_from_spec(spec)
spec.loader.exec_module(obsidian)


def note(rows='| Homework | 2026-12-01 | | CS193 |'):
    return '''## Classes

| Class code | Class name |
| --- | --- |
| CS193 | Computer Science |

## Assignments

| Title | Due date | Priority | Class |
| --- | --- | --- | --- |
''' + rows + '\n'


class ObsidianTests(unittest.TestCase):
    def test_default_and_explicit_priority(self):
        tasks = obsidian.parse_note(note('| Default | 2026-12-01 | | CS193 |\n| High | 2026-12-02 | 5 | CS193 |'))
        self.assertEqual([t['priority'] for t in tasks], [3, 5])

    def test_invalid_fields(self):
        for row in ['| | 2026-12-01 | | CS193 |',
                    '| Task | 2026-02-30 | | CS193 |',
                    '| Task | 12/01/2026 | | CS193 |',
                    '| Task | 2026-12-01 | 0 | CS193 |',
                    '| Task | 2026-12-01 | 3.5 | CS193 |',
                    '| Task | 2026-12-01 | | UNKNOWN |',
                    '| Task | extra | 2026-12-01 | | CS193 |']:
            with self.subTest(row=row), self.assertRaisesRegex(ValueError, 'line'):
                obsidian.parse_note(note(row))

    def test_invalid_structure(self):
        for text in ['', note().replace('Due date', 'Deadline'),
                     note().replace('| CS193 | Computer Science |', '| CS193 | CS |\n| CS193 | Duplicate |'),
                     note() + '\n## Assignments\n', note().replace('| --- | --- |', '| - | - |')]:
            with self.subTest(text=text), self.assertRaises(ValueError):
                obsidian.parse_note(text)

    def test_empty_table(self):
        self.assertEqual(obsidian.parse_note(note('')), [])

    def test_examples_in_code_blocks_are_ignored(self):
        text = (ROOT / 'Obsidian Assignments.md').read_text()
        self.assertEqual(len(obsidian.parse_note(text)), 6)

    def test_planner_reads_note_and_reflects_edits_without_writing(self):
        with tempfile.TemporaryDirectory(prefix='obsidian vault ') as directory:
            folder = Path(directory)
            path = folder / 'Assignments.md'
            config = json.loads((ROOT / 'config.example.json').read_text())
            config['assignment_file'] = path.name
            (folder / 'config.json').write_text(json.dumps(config))
            command = ['bash', str(ROOT / 'planner.sh'), '--config', str(folder / 'config.json'), '--date', '2026-11-29']
            for text, expected in [(note('| Overdue | 2026-11-28 | 1 | CS193 |'), 'OVERDUE'),
                                   (note('| New task | 2026-12-01 | | CS193 |'), 'priority 3/5'),
                                   (note(''), 'Nothing is due')]:
                path.write_text(text)
                result = subprocess.run(command, cwd='/tmp', text=True, capture_output=True)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn(expected, result.stdout)
                self.assertEqual(path.read_text(), text)
            path.write_text(note('| Bad | nope | | CS193 |'))
            result = subprocess.run(command, text=True, capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(result.stdout, '')
            self.assertIn('due date', result.stderr)


if __name__ == '__main__':
    unittest.main()
