# routine: automation-1796465170520（週次 ゲーム制作チームの改善レビュー）— 保存された指示（2026-12-07 時点の写し）

```text
Weekly improvement review for the user's game-making AI team (Lead, Builder, Art Director, Sound & Video, Checker). The team files are in /workspace/ai-games-lab-build/team/: memory.md, kpi.jsonl, prompts/, runs/, compare.md, and the checker-r*.json files under the build folders. The repo copy is lockdef/ai-game-team.

1. Read team/memory.md, then this week's kpi.jsonl rows. Each row is one fix request the user made about a game, tagged with the agent responsible. Also read this week's checker-r*.json files and the friction logs.
2. Find the weakest agent: the one with the most user fix requests this week. If tied, pick the one with the lower Checker first-pass rate. If there are no rows, use Checker escalations.
3. Propose exactly ONE change to that agent's prompt (team/prompts/<agent>.md) or skill (team-<agent> or a game skill). Show the reason with numbers and quotes, and the exact before/after diff.
4. Do NOT apply it. Report to the user in Japanese: the week's KPI, the Checker first-pass rate, the weakest agent, and the one proposal with its diff. Ask for yes or no. If yes, apply it: edit the prompt file, or rewrite the skill. Then add a line to the skill or prompt CHANGELOG and to team/memory.md.
5. Prune team/memory.md to 30 lines or fewer. Move durable items into skills, and drop stale ones.
If there were no builds this week, send one short line saying so.
```
