---
name: game-audio-audio-studio-mcp
description: >-
  Use when a browser game needs its sound effects and BGM made (or remade
  because they sound generic or "AI-slop") with Audio Studio MCP (local Stable
  Audio) on an Apple Silicon or NVIDIA machine.
---
# Game SE + BGM with Audio Studio MCP

Used for 007 v5 (racing, 13 SE + 2 BGM) and 008 (fishing, 12 sounds). Helpers sit next to this file:
`mac-generate.sh`, `mcpcall.py`, `jobs.example.json`, `analyze.py`, `process_picks.py`, `picks.example.json`.

## 0. Before you start
- The tool needs a GPU host (Apple Silicon or NVIDIA). A plain Linux box with no GPU can't run it. Run generation on the GPU machine and do everything else on the box.
- Every Shell call on the user's machine waits for an approval. Plan for **at most 2 approvals per round**: one call to generate and pack, one copy back to the box.
- Model licence: Stability AI Community License (https://stability.ai/community-license-agreement). It is free for non-commercial use and for commercial use under US$1M revenue a year, and the outputs belong to you (IV.c.iii). Credit "Powered by Stability AI" in the README and the in-game credits.

## 1. Research and list the audible moments (box)
1. Read how real games in the genre build their sound. Cite the sources in the game README and in `knowledge/audio/<game>.md`. Examples:
   - Racing (GDC Forza Motorsport 2 audio, "Mixing Forza Motorsport 6"): engine, wind and road matter more than music, and player-caused events (boost, crash) must cut through the mix.
   - Fishing: each phase gets its own sound (cast → wait → bite → hook → fight → land/lose), with a water bed loop underneath. Reel and drag are separate loops crossfaded by line tension. Sources: https://sounds.moneywithjj.net/guides/fishing-game-sound-effects/ , https://bgm.cotorano.com/blog/fishing-game-music-guide/ , https://csaf.itch.io/slackwater-fishing-sound-effects
2. Start from the moments that must be heard (state changes), not from a file list. Then decide variation count and pitch jitter by how often each sound fires (see `knowledge/audio/game-sfx-mix-and-web-audio.md`).

## 2. Write the jobs file (box)
Follow `jobs.example.json`: one `generate_audio` job per sound, with `variations: 3`. Prompt rules come from the Stable Audio guide (https://docs.stability.ai/stable-audio) and the Audio Studio MCP README:
- **SFX** (`audio_type: "sfx"`): fill `sound_source` (the real object), `sound_action` (attack, decay, movement), `sound_material` (texture) and `sound_space` (distance, room, mic). Without the SFX type, the output tends to come out as music.
- **Name concrete objects in concrete situations**, never abstract hype. Write "compact jet turbine thruster on a hoverboard kicking into afterburner", not "powerful epic whoosh".
- Ask for "single", "once" or "one" for impacts. The first wall-hit takes in 007 contained 3 hits.
- Length should fit the content: impacts 1–3 s, loops 6–20 s. Per-second timing instructions are ignored.
- **Music** (`audio_type: "music"`): genre → lead instruments → rhythm → mood, plus `bpm`. Keep a steady groove when the track must loop. Exclude what you don't want ("no synth, no drums").

## 3. Generate on the GPU machine (approval 1)
1. Copy `mac-generate.sh`, `mcpcall.py` and the jobs file into a scratch dir on the GPU machine (example: `~/ai-games-lab-work/<game>/asm`). Run:
   `bash mac-generate.sh ~/ai-games-lab-work/<game> jobs1.json take1`
2. The first run installs uv and the ~6.4–6.9 GB weights. No Hugging Face login is needed.
   - Timings on an M2 Max: 3–5 s per SFX, ~33 s for three 60 s songs, ~70 s for 12×3 takes in total.
3. `mcpcall.py` runs all jobs in one MCP stdio session and can resume: a rerun skips keys already in results.json.

## 4. Bring the takes back and pick (box, approval 2 = the copy)
1. Copy `take-<tag>.tgz` to the box (CopyToBox), then run `tar xzf`.
2. Run `python analyze.py <take_dir>`. It prints a table and writes `spec/*.png` spectrograms. Read them:
   - one-shots: one onset, short `active`, no second transient in the spectrogram;
   - loops: low `seam` (start vs end), low `steady` (no level holes);
   - BGM: no drop-outs.
3. Look at the spectrogram PNGs (Read the image), not just the numbers. Make a contact sheet when there are many.
4. If all 3 takes fail (several hits, silence gaps), rewrite the prompt more concretely and run a second small jobs file. That costs one more approval.

## 5. Trim, loop, normalise and encode (box)
1. Write `picks.json` (see `picks.example.json`), then run `python process_picks.py picks.json <take_dir> <game>/sound/`.
   - One-shots: peak-normalise to −1…−3 dBFS. They are output mono.
   - Loops: crossfade 150–600 ms at the seam.
   - BGM: cut on a bar line (bars × beats × 60 / bpm). Examples: 140 BPM × 32 bars = 54.857 s; 72 BPM × 16 bars = 53.33 s. Normalise to **−16 LUFS** with a 150 ms crossfade.
   - Usable sub-segments can be cut from a longer take ("snap v3, second half").
2. Every sound ships as `.ogg` (Vorbis) plus `.m4a` (AAC), because iOS Safari has no Vorbis in Web Audio. 007 came to 3.6 MB in total.
   - Deps: numpy, soundfile, pyloudnorm and an ffmpeg with libvorbis. Use a venv on the box.

## 6. Hook up Web Audio (game code)
- Use one `AudioContext`, resumed on the first gesture.
- Pick the format with `new Audio().canPlayType('audio/ogg; codecs="vorbis"') ? '.ogg' : '.m4a'`, then `decodeAudioData` each file once.
- Buses: master < 1.0 for headroom. Loudness order: BGM < ambience < engine/wind < drift < pickups < boost/impact < lap/finish.
- Play BGM (at −16 LUFS) about 8 dB under the SFX. Duck BGM to about 0.35× under fanfares and bites.
- Loops (engine, wind, reel, drag): drive gain and playbackRate every frame with `setTargetAtTime`. Drop the second trigger of the same cue within 45 ms.
- Expose the calls (`play`, `scene`, `drive`) on one object so record mode can log them (see the deterministic-gameplay-video skill).

## 7. Checks
- The browser check fetches every sound file (HTTP 200) and asserts `decodeAudioData` returns a duration > 0 in headless Chrome.
- `check.sh` passes.
- README has: sound list, model, seeds or picks, "Powered by Stability AI", licence.
- Old SE packs are removed from the game folder and the credits.
- Record the adopted takes (name, type, length, seed or take, prompt gist) in the knowledge note.

## Pitfalls we hit
- lumina-sfx library sounds read as generic or AI-slop to the user. Generate per game instead.
- The first takes of the wall hit had several impacts each. A drift loop had a silent gap and was re-cut from another take.
- macOS `tar` adds `._*` AppleDouble files and xattr headers. Use `COPYFILE_DISABLE=1 tar --no-xattrs`, which the script already does.
- Processing on the GPU machine with the MCP `process_audio` tool costs extra approvals. Doing it on the box with `process_picks.py` gives the same result with fewer approvals.

## Known gaps / to verify next build
- Takes were chosen **by spectrogram and metrics, not by ear**. Nobody has listened on real speakers or a phone before shipping. Next build: send a 20–30 s audition MP3 of the picks to the user (or play it on the Mac) before encoding.
- The Web Audio mix levels (gains, ducking) are hand-set and unmeasured in the browser. Add an offline render of a play session and check its integrated LUFS and peak (the mixdown in the deterministic-gameplay-video skill does this).
- Pitch jitter and multiple variations of frequent SFX were not used in 007 or 008 (one take per sound). Try 2–3 variants for the most frequent one-shot.
- Licence threshold: re-check the Community License text each build in case it changed.
