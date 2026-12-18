#!/usr/bin/env bash
# Stop what <run-id> owns and delete its scratch state. Evidence is kept.
#
# Usage: cleanup.sh <run-id>
# Safe to re-run, and safe on a run whose launch failed halfway.
set -uo pipefail

BASE="${TMPDIR:-/tmp}"; BASE="${BASE%/}/verify-study-site"
BASE=$(cd "$BASE" 2>/dev/null && pwd -P || echo "$BASE")
RUN_ID="${1:?usage: cleanup.sh <run-id>}"
RUN="$BASE/runs/$RUN_ID"
case "$RUN_ID" in */*|.*|'') echo "refusing odd run id '$RUN_ID'"; exit 1;; esac

# The Browse tab is not reachable from a shell: close the tab group
# verify-study-site-<run-id> with Browse's tabs tool (action close, group).

if [ -f "$RUN/server.pid" ]; then
  PID=$(cat "$RUN/server.pid")
  # Only kill the pid if it is still this run's server; pids get reused.
  if kill -0 "$PID" 2>/dev/null && ps -o command= -p "$PID" | grep -q 'scripts/serve-docs.mjs' \
     && [ "$(lsof -a -p "$PID" -d cwd -Fn 2>/dev/null | sed -n 's/^n//p')" = "$RUN/repo" ]; then
    kill "$PID" && echo "stopped server pid $PID"
  fi
fi

[ -d "$RUN" ] && rm -rf "$RUN" && echo "removed $RUN"
[ -d "$BASE/evidence/$RUN_ID" ] && echo "evidence kept at $BASE/evidence/$RUN_ID"
exit 0
