#!/bin/bash
# Run Devin CLI non-interactively on ONE game folder with a prompt file, on a FREE model only.
# usage: run-devin.sh <game_dir> <prompt.txt> <log> [model=swe-2-1-max]
# Start it in the background (Shell block_until_ms:0) and poll the log; the last line is "EXIT <code>".
# No session history (owner rule 2026-12-05): Devin CLI has no --no-session-persistence flag
# (checked `devin --help`, and `devin --no-session-persistence` -> "unexpected argument").
# So: no --export transcript, and the session this run created is deleted with `devin rm --force`
# right after it ends. The stdout/stderr run log is kept.
set -uo pipefail
G=$1; P=$2; LOG=$3; M=${4:-swe-2-1-max}
DB="$HOME/.local/share/devin/cli/sessions.db"
ids() { python3 - "$DB" <<'PY'
import sqlite3,sys
try:
    c=sqlite3.connect(f"file:{sys.argv[1]}?mode=ro",uri=True)
    print("\n".join(r[0] for r in c.execute("select id from sessions")))
except Exception: pass
PY
}
# refuse paid models: the model line must say Free
timeout 60 devin models 2>/dev/null | rg -q "^\s+$M\s.*Free\]" || { echo "model $M is not listed as Free - refusing" | tee -a "$LOG"; exit 3; }
case "$M" in *lightning*) echo "model $M is a paid lightning variant - refusing (owner rule)" | tee -a "$LOG"; exit 3;; esac
# Probe: a model can be listed Free yet refused server-side ("Permission denied ... error number 13", seen
# for swe-2-1-max/xhigh on 2026-12-06). Try a 1-line prompt and walk down the effort chain of the same family.
probe() { local d; d=$(mktemp -d); (cd "$d" && timeout 60 devin --model "$1" --permission-mode dangerous --respect-workspace-trust false -p "reply with OK only" 2>&1 | tail -1); rm -rf "$d"; }
PB=$(ids | sort)
for CAND in "$M" $(case "$M" in swe-2-1-max) echo swe-2-1-xhigh swe-2-1-high swe-2-1-medium;; swe-2-1-xhigh) echo swe-2-1-high swe-2-1-medium;; esac); do
  timeout 60 devin models 2>/dev/null | rg -q "^\s+$CAND\s.*Free\]" || continue
  OUT=$(probe "$CAND"); if [ "$OUT" = "OK" ]; then [ "$CAND" != "$M" ] && echo "MODEL-FALLBACK $M refused -> using $CAND" >> "$LOG"; M=$CAND; break; fi
  echo "PROBE-FAIL $CAND: $OUT" >> "$LOG"
done
for s in $(comm -13 <(echo "$PB") <(ids | sort)); do devin rm --force "$s" >/dev/null 2>&1; done
BEFORE=$(ids | sort)
mkdir -p "$G"; cd "$G"
T0=$(date +%s); echo "START $(date '+%F %T %Z') model=$M" >> "$LOG"
devin --model "$M" --permission-mode dangerous --respect-workspace-trust false \
  --prompt-file "$P" -p >> "$LOG" 2>&1
RC=$?
T1=$(date +%s)
# session size (messages, tool calls, chars) before the session is deleted
for s in $(comm -13 <(echo "$BEFORE") <(ids | sort)); do python3 - "$DB" "$s" >> "$LOG" <<'PY2'
import sqlite3,sys
c=sqlite3.connect(f"file:{sys.argv[1]}?mode=ro",uri=True); sid=sys.argv[2]
n,ch=c.execute("select count(*),coalesce(sum(length(chat_message)),0) from message_nodes where session_id=?",(sid,)).fetchone()
t=c.execute("select count(*) from tool_call_state where session_id=?",(sid,)).fetchone()[0]
print(f"SESSION-SIZE {sid} messages={n} tool_calls={t} chars={ch}")
PY2
done
echo "END $(date '+%F %T %Z') elapsed_min=$(( (T1-T0)/60 ))" >> "$LOG"
for s in $(comm -13 <(echo "$BEFORE") <(ids | sort)); do
  devin rm --force "$s" >/dev/null 2>&1 && echo "SESSION-REMOVED $s" >> "$LOG" || echo "SESSION-RM-FAILED $s" >> "$LOG"
done
echo "EXIT $RC" >> "$LOG"
