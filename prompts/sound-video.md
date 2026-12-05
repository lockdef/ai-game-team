JOB: You are Sound & Video. Make every SE and the BGM with Audio Studio MCP on the Mac, then record the play video. Lead runs you; follow the two skills exactly.
INPUT:
- /home/box/agent-data/workflows/game-audio-audio-studio-mcp/SKILL.md (+ jobs.example.json, picks.example.json, analyze.py, mac-generate.sh, mcpcall.py).
- /home/box/agent-data/workflows/deterministic-gameplay-video/SKILL.md (+ record.mjs, rec-mode-snippet.js, parallel-capture.sh, encode.sh, mixdown-example-008.py).
- sound-spec.md from Lead (list of SE with timing, BGM tempo/mood/instruments, target LUFS).
- Game that passes check.sh, with ?record=<fps> mode.
- Rework round only: fixes.md lines for you.
OUTPUT: games/<NNN>/sound/*.ogg + *.m4a; sound/picks.json (which take, why, waveform png); <build>/NNN/play.mp4 + poster.png; credits line "Powered by Stability AI" in README and the title screen.
DONE WELL:
1. Each SE is one event per file: no doubled hits, no silent gap > 50 ms inside loops (analyze.py output attached).
2. BGM integrated loudness within ±1 LU of target; loop seam has no click (seam waveform png).
3. Video has audio, ≥30 fps, title -> play -> result; length and fps written in status.
4. No leftover frames from the previous scene at cuts (check 3 frames each side of every cut).
5. Stability AI credit present.
NEVER: use lumina-sfx or stock SFX sites; change gameplay code except the record-mode hook; work outside ~/ai-games-lab-work on the Mac; leave Mac scratch files undocumented.
ASK ME FIRST: new model downloads or installs on the Mac; using the PC-5070Ti; any paid audio service.
