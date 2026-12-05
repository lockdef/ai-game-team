#!/bin/bash
# Detached chain: wait for 'loop.py build N' to finish, then (if check.sh passed) commit+push the game, shots N, pack N.
N=$1; cd "$(dirname "$0")"
while pgrep -f "loop.py build $N" >/dev/null; do sleep 20; done
OK=$(python3 -c "import json;print(json.load(open('../runs/shader-008/state.json'))['rounds'].get('$N',{}).get('check'))")
if [ "$OK" = "True" ]; then
  (cd /workspace/ai-games-lab && git add games/008-aizuri-angler && git commit -q -m "008 shader loop r$N: $(head -c 0 /dev/null)$(grep -o '\[[a-z]*\]' /workspace/ai-games-lab-build/team/runs/shader-008/r$N/fixes.md 2>/dev/null | tr -d '[]' | sort -u | tr '\n' ' ')fixes from Opus review r$((N-1))" && git push -q && echo "- $(date +%H:%M) shader-loop r$N published: $(git log --oneline -1)" | tee -a /workspace/ai-games-lab-build/team/status.md /workspace/ai-games-lab-build/team/runs/shader-008/loop.log)
fi
python3 loop.py shots $N && python3 loop.py pack $N && echo "- $(date +%H:%M) shader-loop r$N READY FOR OPUS (pack at runs/shader-008/r$N/pack.tgz)" >> ../status.md
