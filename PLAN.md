# Must-do implementation plan

Sources: README Eisenhower matrix (Important + Urgent) and DailyPlannerFlowChart.drawio.png.

1. **Configuration and input:** Bash entry point, jq JSON parsing, configurable local assignment file, weights and task count. Validate input and fail clearly. Local JSON is the first data adapter; live Notion/Obsidian import remains future work.
2. **Prioritization:** exclude completed tasks; put overdue tasks ahead of every non-overdue task; score by due-date proximity, next exam proximity and personal priority. Break ties deterministically.
3. **Daily output:** choose top N unfinished assignments, greet the user, print a checklist and handle an empty list. Future assignments can appear as recommended work for today.
4. **Morning execution:** provide an opt-in cron installer for 6 AM with absolute paths and a log. Do not install it automatically.
5. **Documentation and verification:** explain setup, schema, scoring and scheduling; exercise ranking and error paths with fixtures.

The flowchart's rest-day branch is included as an optional configuration field (default: no rest days). Printed checkboxes are output only, not a completion tracker.

Deferred matrix items: keyword weighting, multi-day workload splitting, duration estimates, Brightspace scraping, varied greetings, notifications, home-screen UI, editable checklists and streaks. Secrets should never be committed; no API token is needed for this local MVP.

Acceptance: run the demo without network access; overdue always wins; date/exam/priority weights influence ranking; completed work is omitted; rest/empty branches work; invalid input exits nonzero; cron setup is repeatable.

## Scheduling update

The user requested replacing cron with macOS launchd. The morning schedule now uses a 6 AM StartCalendarInterval LaunchAgent opening Terminal, with catch-up after sleep. This supersedes the cron implementation in step 4.

## Obsidian integration completed

The planner now imports the documented Markdown Classes and Assignments tables
directly from a local vault path. It validates required fields, unique class codes,
real dates and optional 1–5 priorities (blank defaults to 3). This implements the
assignment retrieval must-do for local Obsidian notes; JSON remains supported.
Notion API integration and completed-task history are not part of this change.
