#!/bin/bash
# One command for the team:  run.sh start <task.md> [v1]  |  run.sh resume <run-id>  |  run.sh approve <run-id> "<who/why>"  |  run.sh status <run-id>
# Exit 0 done, 10 waiting for a handoff (Mac/Opus), 20 waiting for approval.
cd "$(dirname "$0")" && exec python3 orchestrator.py "$@"
