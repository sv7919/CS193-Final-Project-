#!/bin/bash
set -uo pipefail
ROOT=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
CONFIG="$ROOT/config.json"
if [ ! -f "$CONFIG" ]; then CONFIG="$ROOT/config.example.json"; fi
/bin/bash "$ROOT/planner.sh" --config "$CONFIG"
STATUS=$?
echo
read -r -p 'Press Enter to finish...'
exit "$STATUS"
