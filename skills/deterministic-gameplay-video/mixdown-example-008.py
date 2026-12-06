# EXAMPLE (game-specific): copy, then edit SND path, cue gains and the loop/state formulas to mirror YOUR audio.js exactly.
# Offline mixdown of a 008 ?record run: replays the logged audio.js calls with the same gains, rates, loop levels,
# setTargetAtTime smoothing and ducking as games/008-aizuri-angler/audio.js.
import json, sys, numpy as np, soundfile as sf, pyloudnorm as pyln
SND = '/workspace/ai-games-lab/games/008-aizuri-angler/sound/'
L = json.load(open(sys.argv[1])); fps, frames, log = L['fps'], L['frames'], L['log']
SR = 44100; DUR = frames / fps; N = int(DUR * SR) + 1; CR = 1000; NC = int(DUR * CR) + 2
MASTER = 0.8
buf = {}
def load(n):
    if n not in buf:
        x, sr = sf.read(SND + n + '.ogg', always_2d=True, dtype='float32'); assert sr == SR, (n, sr)
        buf[n] = np.repeat(x, 2, axis=1) if x.shape[1] == 1 else x
    return buf[n]
def curve(events, v0):
    events = sorted(events, key=lambda e: e[0]); c = np.empty(NC, np.float32); v = v0; tgt, k = v0, None; ei = 0
    for i in range(NC):
        t = i / CR
        while ei < len(events) and events[ei][0] <= t: _, tgt, k = events[ei]; ei += 1
        v = tgt if not k else v + (tgt - v) * (1 - np.exp(-1 / (CR * k)))
        c[i] = v
    return np.interp(np.arange(N) / SR, np.arange(NC) / CR, c).astype(np.float32)[:, None]
def looped(name, rate=None):
    b = load(name)
    if rate is not None:
        pos = np.cumsum(rate[:, 0]) % len(b)
        return np.stack([np.interp(pos, np.arange(len(b)), b[:, ch]) for ch in (0, 1)], 1).astype(np.float32)
    reps = int(np.ceil(N / len(b))) + 1
    return np.tile(b, (reps, 1))[:N]
def place(out, x, t, rate=1.0, gain=1.0):
    if rate != 1.0:
        idx = np.arange(0, len(x) - 1, rate); x = np.stack([np.interp(idx, np.arange(len(x)), x[:, ch]) for ch in (0, 1)], 1)
    s = int(t * SR); e = min(N, s + len(x))
    if s < N: out[s:e] += gain * x[:e - s]
sfx = np.zeros((N, 2), np.float32); duck = []
DUCK = {'atari': (0.45, 0.8), 'snap': (0.5, 0.6), 'catch': (0.35, 1.6), 'catch_big': (0.35, 3.2)}
states = [e for e in log if e['name'] == '@state']
for e in log:
    n = e['name']
    if n == '@state': continue
    place(sfx, load(n), e['t'], e['rate'], e['gain'])
    if n in DUCK: a, d = DUCK[n]; duck += [(e['t'], a, 0.04), (e['t'] + d, 1, 0.4)]
    if n == 'splash' and e['gain'] > 0.55 * 1.15: duck += [(e['t'], 0.56, 0.04), (e['t'] + 0.55, 1, 0.4)]
dk = curve(duck, 1.0)
reel_g = curve([(s['t'], 0.42 if s['reeling'] else 0, 0.05) for s in states], 0)
reel_r = curve([(s['t'], 0.92 + s['tension'] * 0.16, 0.1) for s in states], 0.92)
drag_g = curve([(s['t'], max(0, (s['tension'] - 0.55) / 0.45) * 0.5, 0.08) for s in states], 0)
wind_g = curve([(s['t'], 0.07 + s['night'] * 0.1, 0.8) for s in states], 0.07)
fade_in = np.clip(np.arange(N) / SR / 1.5, 0, 1)[:, None].astype(np.float32)
amb = (looped('sea') * 0.5 + looped('wind') * wind_g) * dk
music = looped('bgm') * 0.42 * dk
loops = looped('reel', reel_r) * reel_g + looped('drag') * drag_g
mix = (amb * fade_in + music * fade_in + sfx + loops) * MASTER
end_fade = np.clip((DUR - np.arange(N) / SR) / 2.0, 0, 1)[:, None]; mix *= end_fade
L0 = pyln.Meter(SR).integrated_loudness(mix); mix *= 10 ** ((-16 - L0) / 20)
pk = np.abs(mix).max(); mix = mix / pk * 0.95 if pk > 0.95 else mix
sf.write(sys.argv[2], mix, SR); print('mix', round(DUR, 2), 's, was', round(L0, 1), 'LUFS -> -16, peak', round(float(np.abs(mix).max()), 3))
