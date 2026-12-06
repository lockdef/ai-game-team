---
name: deterministic-gameplay-video
description: >-
  Use when the user wants a play video of a three.js / WebGL browser game:
  ?record fixed-step mode with a bot, parallel headless-Chrome frame capture,
  offline sound rebuild from logged audio calls, and an iPhone-friendly H.264
  MP4.
---
# Deterministic gameplay video for web games

Used for 007 v5 (`v5-play.mp4`, 97 s, 30 fps, 38.8 MB) and 008 (`aizuri-angler-play.mp4`, 75.5 s, 13 MB, highlight cut).
Helpers sit next to this file:
- `rec-mode-snippet.js`: the game side.
- `record.mjs`: the capture script.
- `parallel-capture.sh`, `encode.sh`.
- `mixdown-example-007.py` and `mixdown-example-008.py`: game-specific examples.

Why this approach: screen-recording headless Chrome at real time stutters, because swiftshader runs at 1–8 s per frame, and headless Chrome has no audible WebAudio. So the game advances exactly 1/fps per captured frame, and the sound is rebuilt offline from a log of audio events.

## Steps
1. **Precondition.** The game core must be deterministic:
   - seeded RNG;
   - `step(state, input, dt)` with a fixed dt;
   - no `Math.random` or `performance.now` in the simulation;
   - a bot input function (`?bot=1`) that plays competently.
   If any of this is missing, add it first (the evidence-qa-harness skill uses the same core).
2. **Add `?record=<fps>`** following `rec-mode-snippet.js`:
   - the page stops its own `requestAnimationFrame` loop;
   - `__rec.step(render)` advances one frame, steps the CSS animations (`document.getAnimations()`) and the virtual `setTimeout` timers, and skips `composer.render` when `render` is false;
   - `__rec.begin()` swaps the public audio calls (`play`, `scene`, `drive`) for a logger keyed to virtual time;
   - `__rec.start()` presses Start;
   - `__rec.audioLog` returns the log.
   Commit this mode. It is cheap and reusable.
3. **Optional highlight edit** (for games with long waits, like fishing):
   - in `begin()`, pre-simulate the session with the same seed and bot to build a keep-mask;
   - keep only the first ~0.8 s and last ~0.6 s of each wait, and the first 3.5 s and last 1.2 s of each fight;
   - `step()` returns `film:false` for frames that are skipped;
   - log audio against **filmed** time.
4. **Test a few frames first:**
   `node record.mjs /tmp/rt <siteRoot> games/<slug>/index.html "record=30&bot=1&q=high" 6 0 5 2 6 0`
   Then Read one JPEG to check the framing, tier and HUD.
5. **Dry run plus parallel capture:**
   `./parallel-capture.sh <work> <siteRoot> games/<slug>/index.html "record=30&bot=1&q=high" 4 3 5`
   - The dry run writes `audio-log.json` and the total frame count. Four segments then fill `frames/` with global frame names, and the script fails if the frame count doesn't match.
   - Run it in the background (Shell with `block_until_ms: 0`) and check `seg*.log` every few minutes.
   - Speed on the box with 4 parallel swiftshader Chromes: about 1.3–8 s per frame. The 007 run took ~73 min for 2,919 HIGH-tier frames.
   - On a Mac (ANGLE Metal) set `REC_GL=native`. It is much faster but needs approvals and the Mac being online.
6. **Offline mixdown:**
   - Copy the closer `mixdown-example-*.py` and mirror **exactly** what the game's `audio.js` does: per-cue gains, pitch, the 45 ms re-trigger guard, BGM scene switches with fades, ducking, loops driven per frame by speed or tension with `setTargetAtTime` smoothing (the time constant `k`), and the master level.
   - Normalise the output to −16 LUFS integrated with a ceiling of −1 dBFS.
   - Run: `python mixdown.py <work>/audio-log.json <work>/mix.wav`.
7. **Encode:** `./encode.sh <work>/frames <work>/mix.wav 30 <out>.mp4`.
   - Settings: H.264 High 4.1, yuv420p, BT.709 tv range, `+faststart`, AAC 160k.
   - These play inline on iPhone and in chat apps. Keep the bitrate at or under ~3 Mbps, which keeps a 90 s clip under ~40 MB.
8. **Check the result:**
   - `ffprobe` duration ≈ frames/fps, and the file has an audio stream;
   - Read `*-sheet.jpg` and confirm title → play → key moments → result are all present;
   - spot-check 3–4 single frames at the important beats (bite, boost, result);
   - listen-proxy: plot the mix waveform and confirm cues line up with the visible events.
9. **Deliver:** send the MP4 as an attachment with a 1–2 line note (run time, what the bot does, any cut edits). Commit the record mode, but **not** the frames or the MP4 (keep those in the build folder).

## Pitfalls we hit
- Capture on the Mac stalled, then the Mac went offline. The box fallback works but is slow, so start it early.
- Real-time `requestAnimationFrame` recording judders. Never time-record the canvas; always step it.
- A `setTimeout` or CSS animation left on wall-clock time runs ahead of the video. Virtualise both.
- Mono one-shot files must be upmixed (`np.repeat`) before they are placed into the stereo mix. Assert the sample rate is 44.1 kHz.
- After a highlight cut, the previous scene's ripple rings and particles briefly linger across the cut seam (008).

## Known gaps / to verify next build
- **Ripple rings and particles linger at the highlight-cut seams** (008). Fix: at a cut, fast-forward or clear the transient effects (call each effect's `update` with the skipped dt, or reset its pools) and add a 4–6 frame crossfade or a short dip.
- The mixdown is a hand-written mirror of `audio.js`, so it can drift silently when `audio.js` changes. Next build: drive both from one shared mix table (JSON) or render with an OfflineAudioContext in the page.
- Nobody has watched the full videos at 1× on a phone. Ask the user for a quick check, or at least scrub the whole contact sheet.
- 30 fps on the box. 60 fps on the Mac is unproven end to end (the capture stalled).
- Nothing yet automates the check that the bot run "looks like a person playing" (it can be too perfect). Consider adding small input noise in record mode.
