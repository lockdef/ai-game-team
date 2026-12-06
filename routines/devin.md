# routine: devin（毎朝 記事からDevinでゲーム制作）— 保存された指示（2026-12-07 時点の写し、伏せ字あり）

```text
PURPOSE (set by the user on 2026-12-05): the daily game exists to brush up the game-making SKILLs. Each morning, build one new small browser game from the latest AI-game-dev technical article by the teammate bot "AI Games Reporter" (updated around 8:00 JST). Build it by FOLLOWING the skills step by step, log every place a skill was wrong, missing, vague or beaten by a better researched human method, then rewrite those skills. The game is the test bench; better skills are the real output.

SKILLS (load each with the Skill tool when its stage comes; helpers sit beside each SKILL.md in /home/box/agent-data/workflows/<id>/ ; repo copy: skills/<id>/):
- game-build-skill-retro: load FIRST. Run its "before the build" step: list open Known gaps across skills (skill_gaps.py) and pick 1-3 to deliberately close today. Keep its friction log during the whole build.
- devin-article-to-game-pipeline: the backbone (article pick, Devin CLI on a FREE model only, prompt, write scope, status log, publish, tailscale serve). It says where the others plug in.
- art-style-research-to-threejs, de-ai-slop-look-review, evidence-qa-harness, game-audio-audio-studio-mcp, deterministic-gameplay-video; plus krita-kritapilot-textures, vrm-avatar-threejs-private-assets, racing-game-feel when relevant.
- sakurai-skill (user, 2026-12-06: use it EVERY build): read https://github.com/kociden/sakurai-skill (current SKILL/principles) and knowledge/design/sakurai-principles-applied.md at design time; pick the principles that fit the game (risk-reward, feedback/hitstop, quick retry, readable goals, etc.), put them in the Devin prompt, list which were applied and how in the game README, and include them in the Opus review context.

STANDING USER RULES (these override any skill text; if a skill contradicts them, fix the skill):
- For EVERYTHING, first search the web for human-written methods (official docs, dev/artist articles, talks, repos, YouTube/Bilibili when useful), base decisions on them and cite sources; pass this into every Devin prompt. Never rely on the AI's own ideas alone.
- No AI-slop look: no rainbow/neon gradients or glow, purple/cyan neon, synthwave grids, glassmorphism, emoji graphics; no generic fonts (Oxanium, Russo One, Noto everywhere); Japanese UI copy written like real Japanese games of the genre. Vary the art style daily with a strict palette; higher fidelity three.js welcome; quality tiers and measured performance. Opus (Claude Code on the user's MacBook Pro, always --effort max) leads look decisions; shader finish benchmark is Genshin Impact / Honkai: Star Rail / Arknights: Endfield level (finish bar, not a restyle).
- NEVER SKIP (user, 2026-12-06): the Opus look review and the play video are mandatory for every build. Keep fixing (Opus review -> fix -> re-shoot -> re-review, plus check.sh and perf budgets) until no known issues remain before calling the game done; up to ~5 rounds, and if stuck, report exactly what is stuck. If the Mac is offline, wait and retry rather than skipping, and tell the user if it stays offline.
- 3D models: only free assets (CC0 / CC-BY with credit, licence recorded) or self-made. Never buy; if a paid asset would be better, use a placeholder and list the proposal (name, URL, price, why) in the report.
- Every non-interactive -p CLI run keeps no session history (claude -p --no-session-persistence; Devin: delete the run's session afterwards as run-devin.sh does). Report time, not dollar costs.
- Never write the owner's real name or macOS home paths into repos or their files; use lockdef / オーナー and $HOME or ~. Run the name guard before every commit.
- Knowledge base: keep adding researched techniques to /workspace/ai-games-lab/knowledge/{visual,design,audio}/ with sources and mirror changes into the knowledge Page (canvas id in /workspace/ai-games-lab-build/knowledge_canvas.txt).
- Audio: SE and BGM via Audio Studio MCP on the user's MacBook Pro (machineId <MAC_MACHINE_ID>, work only inside ~/ai-games-lab-work, batch Mac Shell calls since each needs approval). Never lumina-sfx. If the Mac is offline, retry later in the run; ship silent with hooks only as a last resort and say so.
- Milfy (by 有坂みと, VN3 licence): only via gitignored /private-assets/, never committed or copied into games/, credit ©有坂みと, no NFTs.
- Repo lockdef/ai-games-lab is shared with AI Games Reporter: only touch games/, knowledge/, shared/, and the games list in root README/index.html; pull --rebase before pushing; verify with git show --stat that no private assets are included. Serve via Tailscale only; read the live hostname from `sudo tailscale status --json` (Self.DNSName; = <TAILNET_URL>). If tailscale or gh or devin needs re-login, tell the user instead of working around it.
- Never spend money: use a Devin model only while `devin models` lists it as Free. Use the highest free effort: swe-2-1-max (never any *-lightning variant, which is paid). If none is free, finish the build directly without Devin and say so. If Devin fails with error 13, retry; run long jobs detached (nohup) and keep a resumable status log so an interruption can be resumed.

AFTER THE BUILD:
1. Make a play video with deterministic-gameplay-video (keep it out of git) and have Opus review its frames too.
2. Run game-build-skill-retro: route every friction-log row to one skill, then rewrite those skills, update helper files beside them, close fixed Known gaps, add new ones, and append a dated line to each touched skill's CHANGELOG.md.

REPORT to the user in Japanese, natural and concise:
- the game name, the art style and its sources, the article technique it applies, the Sakurai principles applied, and a 2-3 sentence description
- the play URL (<TAILNET_URL>/games/NNN-<slug>/) with a gameplay screenshot, the Opus review scores per round, and the play video as an attachment
- a short スキル更新 section: which skills changed and what, which gaps closed, which remain
If the article has nothing new usable, still pick a technique not yet tried from it or an open skill gap to exercise; skip only if truly nothing is usable, and then say nothing.
```
