# EXAMPLE (game-specific): copy, then edit SND path, cue gains and the loop/state formulas to mirror YOUR audio.js exactly.
# Offline mixdown of a 007 ?record run: replays the logged audio.js calls (play/scene/drive) with the same
# gains, rates, fades, ducking and setTargetAtTime smoothing as games/007-sky-carve/audio.js.
import json, sys, numpy as np, soundfile as sf, pyloudnorm as pyln
SND = '/workspace/ai-games-lab/games/007-sky-carve/sound/'
log_path, out_path = sys.argv[1], sys.argv[2]
L = json.load(open(log_path)); fps, frames, log = L['fps'], L['frames'], L['log']
SR = 44100; DUR = frames / fps + 0.0; N = int(DUR * SR) + 1
MASTER = 0.8
CUES = dict(ring=.5, boost=.8, tier=.55, bump=.9, count=.55, go=.6, ui=.5, lap=.55, finish=.6)
BGM = dict(bgm_title=.42, bgm_race=.36)
buf = {}
def load(n):
    if n not in buf:
        x, sr = sf.read(SND + n + '.ogg', always_2d=True, dtype='float32'); assert sr == SR
        buf[n] = np.repeat(x, 2, axis=1) if x.shape[1] == 1 else x
    return buf[n]
out = np.zeros((N, 2), np.float32)
CR = 1000  # control rate for automation
NC = int(DUR * CR) + 2
def to_audio(ctrl):  # control-rate curve -> sample-rate curve
    return np.interp(np.arange(N) / SR, np.arange(len(ctrl)) / CR, ctrl).astype(np.float32)
def settarget(events, v0):  # events: (t, target, k) in time order -> control curve
    c = np.empty(NC, np.float32); v = v0; ei = 0
    tgt, k = v0, None
    for i in range(NC):
        t = i / CR
        while ei < len(events) and events[ei][0] <= t: _, tgt, k = events[ei]; ei += 1
        if k: v += (tgt - v) * (1 - np.exp(-1 / (CR * k)))
        c[i] = v
    return c
def place(x, t, rate=1.0, gain=1.0):
    if rate != 1.0:
        idx = np.arange(0, len(x) - 1, rate); x = np.stack([np.interp(idx, np.arange(len(x)), x[:, ch]) for ch in (0, 1)], 1)
    s = int(t * SR); e = min(N, s + len(x))
    if s < N: out[s:e] += gain * x[:e - s]
# --- one-shot cues + bgm duck events
sfx = np.zeros_like(out); last = {}; duck = []
for t, kind, *a in log:
    if kind != 'play': continue
    name, opts = a[0], (a[1] if len(a) > 1 and a[1] else {})
    if t - last.get(name, -9) < 0.045: continue
    last[name] = t
    b = load(name); place(b, t, opts.get('pitch', 1), CUES[name] * opts.get('gain', 1))
    if name in ('finish', 'lap'):
        d = len(b) / SR; duck = [e for e in duck if e[0] < t] + [(t, .35 if name == 'finish' else .6, .04), (t + d * .8, 1, .4)]
sfx[:] = out; out[:] = 0
bgm_bus = to_audio(settarget(sorted(duck), 1.0))
# --- music: linear fades on scene switches, loops from position 0
music = np.zeros_like(out); cur = None; segs = []  # (name, t_start, fade_in, t_end, fade_out)
for t, kind, *a in log:
    if kind != 'scene': continue
    s = a[0]; want = 'bgm_race' if s == 'race' else ('bgm_title' if s else None)
    if want == cur: continue
    fade = 1.2 if not segs and t == 0 else (0.4 if s == 'race' else 1.6)
    if segs and segs[-1][3] is None: segs[-1][3] = t; segs[-1][4] = fade
    if want: segs.append([want, t, fade, None, None])
    cur = want
tt = np.arange(N) / SR
for name, t0, fi, t1, fo in segs:
    b = load(name); s = int(t0 * SR); e = N if t1 is None else min(N, int((t1 + fo) * SR))
    n = e - s; x = np.tile(b, (n // len(b) + 1, 1))[:n]
    g = np.clip((tt[s:e] - t0) / fi, 0, 1) * BGM[name]
    if t1 is not None: g *= np.clip(1 - (tt[s:e] - t1) / fo, 0, 1)
    music[s:e] += x * g[:, None]
music *= bgm_bus[:, None]
# --- loops driven every frame by drive(speed01, driftTier, racing)
lev = {'hover': [], 'wind': [], 'drift': []}; rat = {'hover': [], 'wind': [], 'drift': []}
for t, kind, *a in log:
    if kind != 'drive': continue
    sp, dt_, racing = a
    lev['hover'].append((t, .18 + .22 * sp if racing else .05, .08)); rat['hover'].append((t, .85 + .4 * sp, .08))
    lev['wind'].append((t, .04 + .34 * sp * sp if racing else .04, .08)); rat['wind'].append((t, .9 + .25 * sp, .08))
    on = racing and dt_ >= 0
    lev['drift'].append((t, .16 + .06 * dt_ if on else 0, .04)); rat['drift'].append((t, .92 + .1 * max(0, dt_), .04))
loops = np.zeros_like(out)
for n in ('hover', 'wind', 'drift'):
    b = load(n); g = to_audio(settarget(lev[n], 0.0)); r = to_audio(settarget(rat[n], 1.0))
    pos = np.cumsum(r, dtype=np.float64) % len(b); i0 = pos.astype(np.int64); fr = (pos - i0)[:, None]; i1 = (i0 + 1) % len(b)
    loops += (b[i0] * (1 - fr) + b[i1] * fr) * g[:, None]
sea = load('sea'); loops += np.tile(sea, (N // len(sea) + 1, 1))[:N] * .12
mix = (sfx + loops + music) * MASTER
# deliver: -16 LUFS integrated (phone-friendly), true-peak-ish ceiling -1 dBFS via soft knee
meter = pyln.Meter(SR); lu = meter.integrated_loudness(mix); mix *= 10 ** ((-16 - lu) / 20)
pk = np.abs(mix).max(); ceil = 10 ** (-1 / 20)
if pk > ceil:
    a = np.abs(mix); over = a > ceil * .8; k = ceil * .8; mix = np.where(over, np.sign(mix) * (k + (ceil - k) * np.tanh((a - k) / (ceil - k))), mix)
print(f'segments {[(s[0], round(s[1],2), s[3] and round(s[3],2)) for s in segs]}  loudness in {lu:.1f} -> {meter.integrated_loudness(mix):.1f} LUFS, peak {20*np.log10(np.abs(mix).max()):.2f} dBFS, dur {N/SR:.2f}s')
sf.write(out_path, mix.astype(np.float32), SR, subtype='PCM_24')
