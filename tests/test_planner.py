"""Integration tests against the actual Bash/jq entry point; no extra dependencies."""
import json
import importlib.util
import plistlib
import pathlib
import subprocess
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]


class PlannerTests(unittest.TestCase):
    def run_plan(self, tasks, changes=None, date="2026-11-29"):
        with tempfile.TemporaryDirectory(prefix="planner test ") as directory:
            folder = pathlib.Path(directory)
            config = json.loads((ROOT / "config.example.json").read_text())
            config.update({"assignment_file": "tasks.json", "top_n": 3})
            config.update(changes or {})
            (folder / "config.json").write_text(json.dumps(config))
            (folder / "tasks.json").write_text(json.dumps(tasks))
            return subprocess.run(["bash", str(ROOT / "planner.sh"), "--config",
                                   str(folder / "config.json"), "--date", date],
                                  capture_output=True, text=True, cwd="/tmp")

    def task(self, title, due="2026-11-30", priority=1, **kwargs):
        return dict(title=title, due_date=due, priority=priority, **{"class": "CS193"}, **kwargs)

    def test_overdue_beats_high_score_and_completed_is_omitted(self):
        result = self.run_plan([self.task("Future", priority=5),
                                self.task("Late", due="2026-11-28"),
                                self.task("Done", due="2026-11-01", completed=True)], {"top_n": 1})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Late", result.stdout)
        self.assertNotIn("Future", result.stdout)
        self.assertNotIn("Done", result.stdout)

    def test_each_weight_affects_ranking(self):
        for field, tasks, expected in [
            ("due", [self.task("Later", "2026-12-10"), self.task("Soon")], "Soon"),
            ("exam", [self.task("No exam"), self.task("Exam", exam_date="2026-11-30")], "Exam"),
            ("priority", [self.task("Low"), self.task("High", priority=5)], "High")]:
            weights = dict(due=0, exam=0, priority=0)
            weights[field] = 10
            result = self.run_plan(tasks, {"weights": weights, "top_n": 1})
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn(expected, result.stdout)

    def test_empty_and_completed_only(self):
        for tasks in [[], [self.task("Done", completed=True)]]:
            result = self.run_plan(tasks)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("Nothing is due", result.stdout)

    def test_rest_day_skips_invalid_assignments(self):
        result = self.run_plan(None, {"rest_days": [0]})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Enjoy your day off", result.stdout)

    def test_invalid_input(self):
        for tasks in [None, [{}], [self.task("Bad", "2026-02-30")],
                      [self.task("Bad", priority=6)], [self.task("Bad", completed="false")]]:
            self.assertNotEqual(self.run_plan(tasks).returncode, 0)
        self.assertNotEqual(self.run_plan([], {"top_n": 0}).returncode, 0)
        self.assertNotEqual(self.run_plan([], date="2026-02-30").returncode, 0)

    def test_tie_order_is_deterministic(self):
        result = self.run_plan([self.task("Zebra"), self.task("Alpha")])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertLess(result.stdout.index("Alpha"), result.stdout.index("Zebra"))

    def test_grouped_classes_preserve_selection_and_overdue_precedence(self):
        tasks = [dict(self.task('Late A', '2026-11-28'), **{'class': 'A'}),
                 dict(self.task('Future A', priority=5), **{'class': 'A'}),
                 dict(self.task('Late B', '2026-11-27'), **{'class': 'B'}),
                 dict(self.task('Lower A', priority=1), **{'class': 'A'}),
                 dict(self.task('Excluded', priority=1), **{'class': 'C'})]
        result = self.run_plan(tasks, {'top_n': 4})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn('Excluded', result.stdout)
        self.assertEqual(result.stdout.count('[ ]'), 4)
        overdue, upcoming = result.stdout.split('TO DO')
        self.assertIn('Late A', overdue)
        self.assertIn('Late B', overdue)
        self.assertNotIn('Future A', overdue)
        self.assertIn('\nA\n', upcoming)
        self.assertLess(upcoming.index('Future A'), upcoming.index('Lower A'))

    def test_launchd_preview(self):
        result = subprocess.run(["python3", str(ROOT / "scripts/launchd.py")],
                                capture_output=True, check=True)
        config = plistlib.loads(result.stdout)
        self.assertEqual(config["StartCalendarInterval"], {"Hour": 6, "Minute": 0})
        self.assertEqual(config["ProgramArguments"],
                         ["/usr/bin/open", "-a", "Terminal", str(ROOT / "planner.command")])
        self.assertNotIn("RunAtLoad", config)

    def test_cron_migration_preserves_unrelated_jobs(self):
        spec = importlib.util.spec_from_file_location("scheduler", ROOT / "scripts/launchd.py")
        scheduler = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(scheduler)
        unrelated = "# Keep this comment\n15 8 * * * echo unrelated\n"
        old = unrelated + f'0 6 * * * /usr/bin/open -a Terminal "{ROOT}/demo.command"\n'
        old += "0 6 * * * echo old # cs193-day-planner\n"
        self.assertEqual(scheduler.without_planner_cron(old, ROOT), unrelated)
        self.assertEqual(scheduler.without_planner_cron(unrelated, ROOT), unrelated)

    def test_launchd_every_minute_preview(self):
        result = subprocess.run(["python3", str(ROOT / "scripts/launchd.py"), "--every-minute"],
                                capture_output=True, check=True)
        config = plistlib.loads(result.stdout)
        self.assertEqual(config["StartCalendarInterval"], {})
        self.assertEqual(config["Label"], "edu.cs193.day-planner")
        self.assertNotIn("StartInterval", config)


if __name__ == "__main__":
    unittest.main()
