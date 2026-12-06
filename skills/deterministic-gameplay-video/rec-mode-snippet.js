// Game-side ?record=<fps> mode (pattern from games/007-sky-carve/main.js and games/008-aizuri-angler/main.js).
// Requirements on the game: fixed-step deterministic core (seeded RNG, step(state, input, dt)), a bot input function,
// a frame(now) function that does sim+render, and an audio object whose public calls can be replaced.
const REC = Number(new URLSearchParams(location.search).get('record')) || 0;
let recSkip = false;                     // when true, frame() must skip composer.render() (fast-forward segments)
function frame(now) {
  if (!REC) requestAnimationFrame(frame); // in record mode the capture script drives frames, the page has no loop
  /* ... sim steps (bot input when ?bot=1), updates, audio.drive(...), if (!recSkip) composer.render(dt) ... */
}
if (REC) {
  let vnow = 0, vt = 0; const timers = [], alog = [];
  window.__rec = {
    begin() {
      vnow = performance.now();
      // virtual timers: setTimeout follows the virtual clock, not wall time
      window.setTimeout = (fn, ms = 0) => { timers.push({ at: vt + ms / 1000, fn }); return 0; };
      // headless capture has no audible WebAudio -> log every public audio call with virtual time
      for (const k of ['play', 'scene', 'drive']) audio[k] = (...a) => { alog.push([+vt.toFixed(4), k, ...a]); };
      alog.push([0, 'scene', 'title']);
      return { ok: true };
    },
    step(render = true) {
      recSkip = !render; const dt = 1 / REC; vt += dt; vnow += 1000 * dt;
      for (const a of document.getAnimations()) { a.pause(); a.currentTime = (a.currentTime || 0) + 1000 * dt; } // CSS anims on virtual clock
      frame(vnow);
      for (let i = 0; i < timers.length; i++) if (timers[i].at <= vt) { const f = timers.splice(i--, 1)[0].fn; f(); }
      return { t: vt, state, film: true };   // return film:false for frames to step but not film (highlight edit)
    },
    start: () => start(),                    // same entry as pressing the start button
    get audioLog() { return alog; },
  };
}
// Highlight edit (008): in begin(), simulate the whole session once off-screen with the same seed+bot, record the phase
// per frame, and build a keep[] mask that keeps only the first W0 s / last W1 s of each long 'waiting'/'fight' phase.
// Log audio against FILMED time (filmed / REC), not simulation time, so the mixdown lines up with the cut video.
