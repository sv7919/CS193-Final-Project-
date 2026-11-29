#!/bin/bash
set -euo pipefail
ROOT=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
export PATH="/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:${PATH:-}"
command -v jq >/dev/null || { echo 'Error: jq is required.' >&2; exit 1; }
CONFIG="$ROOT/config.json"
TODAY=$(date +%F)
while [ "$#" -gt 0 ]; do
    case "$1" in
        --config|--date)
            [ "$#" -ge 2 ] || { echo "Error: $1 needs a value." >&2; exit 1; }
            if [ "$1" = --config ]; then CONFIG=$2; else TODAY=$2; fi
            shift 2 ;;
        --help) echo 'Usage: planner.sh [--config FILE] [--date YYYY-MM-DD]'; exit 0 ;;
        *) echo "Error: unknown argument: $1" >&2; exit 1 ;;
    esac
done
[ -f "$CONFIG" ] || { echo "Error: missing config: $CONFIG (copy config.example.json first)." >&2; exit 1; }
# Configuration is data, never sourced as shell code.
jq -e 'type == "object" and
  (.name | type == "string") and
  (.assignment_file | type == "string" and length > 0) and
  (.top_n | type == "number" and . > 0 and floor == .) and
  (.rest_days | type == "array" and all(.[]; type == "number" and . >= 0 and . <= 6 and floor == .)) and
  (.weights | type == "object" and all(.due, .exam, .priority; type == "number" and . >= 0))' "$CONFIG" >/dev/null || {
    echo 'Error: invalid configuration. See config.example.json.' >&2; exit 1;
}
INPUT=$(jq -r '.assignment_file' "$CONFIG")
case "$INPUT" in /*) ;; *) INPUT="$(cd -- "$(dirname -- "$CONFIG")" && pwd)/$INPUT" ;; esac
# Rest days are resolved before reading assignments, matching the flowchart.
REST=$(jq -nr --arg today "$TODAY" --slurpfile c "$CONFIG" '
  ($today | strptime("%Y-%m-%d") | mktime) as $t |
  if ($t | strftime("%Y-%m-%d")) != $today then error("invalid date") else
  ($c[0].rest_days | index($t | gmtime | .[6])) != null end')
if [ "$REST" = true ]; then echo 'Enjoy your day off!'; exit 0; fi
[ -f "$INPUT" ] || { echo "Error: assignment file not found: $INPUT" >&2; exit 1; }
case "$INPUT" in
    *.[mM][dD]|*.[mM][aA][rR][kK][dD][oO][wW][nN])
        command -v python3 >/dev/null || { echo 'Error: Python 3 is required for Obsidian Markdown input.' >&2; exit 1; }
        IMPORTED=$(mktemp)
        trap 'rm -f "$IMPORTED"' EXIT
        python3 "$ROOT/lib/obsidian.py" "$INPUT" > "$IMPORTED"
        INPUT="$IMPORTED"
        ;;
esac
jq -r --arg today "$TODAY" --slurpfile config "$CONFIG" -f "$ROOT/lib/planner.jq" "$INPUT"
