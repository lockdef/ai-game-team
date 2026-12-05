# HANDOFF art_review (Mac, Opus) — Lead/Grok Bot runs this
Mac machineId 652b32fb-b5fd-46d5-8857-e388bd088b7e. If the Mac is offline: `touch /workspace/ai-games-lab-build/team/runs/1205-1914-008-v1/handoff/art_review.offline` and re-run (node becomes 未確認).
1. CopyFromBox /workspace/ai-games-lab-build/team/runs/1205-1914-008-v1/art/pack.tgz -> ~/ai-games-lab-work/team/1205-1914-008-v1/pack.tgz
2. Mac shell: `mkdir -p ~/ai-games-lab-work/team/1205-1914-008-v1 && cd ~/ai-games-lab-work/team/1205-1914-008-v1 && tar xzf pack.tgz && $HOME/.n/bin/claude -p --no-session-persistence --model opus --effort max --permission-mode default --allowedTools Read "$(cat prompt-REVIEW.md)" > look-review.out.md 2>&1; echo EXIT $?`
3. CopyToBox ~/ai-games-lab-work/team/1205-1914-008-v1/look-review.out.md -> /workspace/ai-games-lab-build/team/runs/1205-1914-008-v1/handoff/art_review.response.md
4. `/workspace/ai-games-lab-build/team/run.sh resume 1205-1914-008-v1`
