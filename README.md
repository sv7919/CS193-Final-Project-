# CS19300 Final Project - Bash Script Day Planner

This script is supposed to run every morning would be connected to databases like Obsidian or Notion where the script pulls the most important or high priority assignments to be done in according to due date, how soon the next exam is, and a personal priority setting from the user. The script will greet the user and then output the most important assignments to get done that day. It can be organized in one big checklist or it can be organized by class.

## Eisenhower Matrix

|                   | Urgent                                                                                                                                                                                                                                                                                                                                                                              | Not Urgent                                                                                                                                                                                                                                                                                                                 |
| ----------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Important**     | - script runs every morning and retrives assignment data<br>- returns assignments that should be completed within that day itself<br>- cronjob script<br>- scoring function that should combine variables like date, upcoming exams, user-input priority, etc.<br>- handling for overdue assignments(1st priority)<br>- config file with important weights/secrets<br>- README file | - Keyword matching on assignments to determine how important assignments are(homework vs a final project)<br>- Allow the user to have work split up over a set amount of days<br>- estimated time per assignment<br>- output formatting for readability                                                                    |
| **Not Important** | - API call or webscrape to Brightspace<br>- greeting variations<br>- desktop notifications<br>                                                                                                                                                                                                                                                                                      | - rest days for the user to not have anything returned(e.g weekends)<br>- home screen UI for the user to see immediately as they open their computer<br>- checklist like features allowing the user to physically mark off their assignment<br>- adjust schedule based on hours of working<br>- Streak/consistency tracker |

## Working MVP

See [PLAN.md](PLAN.md) for the must-do plan derived from the matrix and flowchart.
The implementation uses Bash and jq with JSON or Obsidian Markdown input.
Markdown import uses Python 3 and reads a local vault note directly. No Obsidian
plugin, credentials or network access are required. Notion is not connected.

### Run

Requirements: Bash and jq 1.6 or newer; Python 3 for Markdown input, scheduling, and tests.
From this repository directory:

```bash
# Reproduce the supplied example with a fixed date:
./planner.sh --config config.example.json --date 2026-11-29

# Set up your own daily planner:
cp config.example.json config.json
# Edit config.json: point assignment_file to your Obsidian note.
# Replace the sample assignments in the note with your own deadlines.
./planner.sh
```

`--config FILE` selects another config. Assignment paths are relative to that
config's directory. `--date YYYY-MM-DD` overrides today's local calendar date for
a demo or test. Config and personal assignments are ignored by Git; do not put
secrets in the committed example files. Configuration is parsed as JSON, never
executed as shell code.

### Obsidian Markdown input

The example config now reads [Obsidian Assignments.md](Obsidian%20Assignments.md),
which contains six classes and twelve assignments. Copy this note into your vault,
then set `assignment_file` in `config.json` to its absolute path, for example:

```json
"assignment_file": "/Users/sv/Documents/My Vault/Obsidian Assignments.md"
```

Use a full path rather than `~`. Relative paths are resolved from the config's
folder. `.md` and `.markdown` files are imported automatically. The launcher uses
`config.json` if present, otherwise the example configuration.

Keep the `## Classes` and `## Assignments` headings and table column names exactly
as in the sample. Each assignment requires a nonempty title, a real `YYYY-MM-DD`
due date, and an existing class code. Priority may be blank (default `3`) or an
integer from `1` to `5`. Class codes must be unique; codes are case-sensitive.
Do not use pipes or newlines within table cells.

Add, edit or delete table rows in Obsidian and save. The next run reads the updated
note; no export step is needed. Invalid input reports an error instead of silently
skipping tasks. The planner only reads your note and uses a temporary JSON file
that is cleaned up when it exits. It does not restore interactive checkboxes or
keep completed-task history. Append an optional `Exam date` column after `Class` to enable exam-aware scoring.
Use a real `YYYY-MM-DD` date or leave it blank. Older four-column tables still work.
Upcoming exams contribute `exam_weight / (days_until_exam + 1)`; exams today get
the full exam weight, and past or blank exams contribute zero. Rest days still skip assignment loading.

### JSON assignment format

Existing JSON input remains supported. To use it, set `assignment_file` to
`data/assignments.example.json` or your own JSON file. The input is an array of objects:

```json
[
  {
    "title": "Finish Bash planner",
    "class": "CS193",
    "due_date": "2026-11-30",
    "exam_date": "2026-12-04",
    "priority": 5,
    "completed": false
  }
]
```

Title and class must be nonempty strings. Due dates are required and use
`YYYY-MM-DD`; exam dates are optional or null. Priority is an integer from 1 to 5.
Completed defaults to false. Set it to true to remove a task from the daily plan.
Malformed dates, assignments or configuration cause a nonzero exit with an error.

### Ranking and configuration

Every overdue task ranks above every non-overdue task. Within each group:

```text
score = due_weight / (max(days_until_due, 0) + 1)
      + exam_weight / (days_until_exam + 1)
      + priority_weight * personal_priority
```

The exam term is zero for missing or past exams. Larger scores come first;
ties use due date, class, then title. `top_n` must be a positive integer.
Weights must be nonnegative numbers. The planner recommends the top N unfinished
tasks for today, including future work; it does not estimate how much fits into
your available hours. The selected tasks are grouped under class headings. Overdue tasks appear in a
separate first section, so grouping never moves future work ahead of overdue work.
Within each section, classes appear in order of their highest-ranked task, and
tasks within each class retain their ranking. `top_n` is a total across all classes,
not a per-class limit; increase it to 12 to see all twelve sample assignments.
The output checkboxes are plain text.

`rest_days` uses weekday numbers (0 = Sunday through 6 = Saturday). Its default
is `[]`; use `[0, 6]` for weekends off. A rest day exits before reading assignments,
including overdue work, as shown in the flowchart. An empty unfinished list prints
“Nothing is due, enjoy your day!”

### Run every morning on macOS

The scheduler now uses a per-user launchd LaunchAgent instead of cron. Python 3
is required to run the scheduler installer (the planner itself still uses Bash/jq).

```bash
python3 scripts/launchd.py             # Preview the LaunchAgent plist
python3 scripts/launchd.py --install   # Install/update the daily 6 AM schedule
python3 scripts/launchd.py --run       # Open the planner now to test it
launchctl print gui/$(id -u)/edu.cs193.day-planner
```

For a demo that opens Terminal at every minute, install test mode:

```bash
python3 scripts/launchd.py --install --every-minute
```

This replaces the 6 AM schedule using the same LaunchAgent. While your Mac is
awake, it opens a planner window every minute. To return to daily 6 AM runs:

```bash
python3 scripts/launchd.py --install
```

The job opens `planner.command` in Terminal. It uses today's date and `config.json`
if available, otherwise `config.example.json`. The Terminal window remains open
so you can read the output. The original `demo.command` is still a fixed-date demo.

If your Mac is asleep at 6 AM, launchd runs the missed calendar job when it wakes.
It does not power on your Mac or catch up after a shutdown. You must be logged in
to your desktop session. The schedule uses local time. macOS may ask Terminal for
permission to access Documents.

The installer creates `~/Library/LaunchAgents/edu.cs193.day-planner.plist` and
loads it into your user session. It removes this project's existing cron entries
only after successfully loading launchd; unrelated cron jobs are preserved.
If entries are removed, the previous crontab is backed up locally in
`crontab-before-launchd.backup`. Launch errors go to `launchd-error.log`.

```bash
python3 scripts/launchd.py --uninstall
```

Uninstalling removes the LaunchAgent; it does not restore the old cron schedule.

### Verify

```bash
python3 -m unittest discover -s tests -v
bash -n planner.sh planner.command demo.command
```

Tests cover overdue precedence, each scoring weight, completed tasks, empty input,
rest days, invalid data, deterministic ordering, and launchd configuration and preservation of unrelated cron entries.
