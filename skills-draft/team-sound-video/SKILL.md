---
name: team-sound-video
description: >-
  Use for the team's Sound & Video node: audio QA of every SE/BGM (hits, loop gaps, seam clicks, BGM LUFS),
  box-side fixes (loudnorm, loop crossfade), Audio Studio MCP regeneration on the Mac when needed, and the
  deterministic play video with a cut-seam probe.
---
# Team Sound & Video

Runs inside the orchestrator (`sound_video`, `sv_rework`). Prompt: `prompts/sound-video.md`.
- `tools/sound_qa.py <sound_dir> <out.json> "<loops>" "<oneshots>" <lufs>` (via `uv run --with numpy soundfile pyloudnorm scipy`).
- Video: `tools/record.mjs` = the skill's record.mjs + a probe that writes `seams.json` (ripples visible at each cut frame,
  and how many are stale = older than 1.5 frames). Single process ≈ 110–250 s for 008 on the box.
- Mixdown: per game (`team.json` → mixdown), then ffmpeg H.264 + AAC.
- `cache_video` (v2): reuse the video when the game files' hash is unchanged.
- Box fixes: `sound/<name>.ogg: loudnorm` and `…: crossfade` (tools/loop_fix.py). Regeneration needs the Mac +
  Audio Studio MCP (game-audio-audio-studio-mcp skill) and an ear → escalated.
Uses: game-audio-audio-studio-mcp, deterministic-gameplay-video.

## Known gaps
- Picks are still judged by numbers, not by ear.
- The mixdown script is a hand mirror of audio.js per game.
