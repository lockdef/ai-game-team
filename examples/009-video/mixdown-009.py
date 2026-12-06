# Offline mixdown of a 009 ?record run, mirroring games/009-buriki-haitatsu/audio.js:
# MASTER .8, sfx bus 1.0, music bus .4 (bgm loop gain 1), 45 ms retrigger guard per cue (virtual time),
# duck music to .35x (tc .04) for 1.2 s then back (tc .35); run_loop gain=min(.42,.07+speed*.06) rate=.92+min(.28,speed*.035) tc .05.
import json, sys, numpy as np, soundfile as sf, pyloudnorm as pyln
SND = '/workspace/ai-games-lab/games/009-buriki-haitatsu/sound/'
L = json.load(open(sys.argv[1])); fps, frames, log = L['fps'], L['frames'], L['log']
SR = 44100; DUR = frames / fps; N = int(DUR * SR) + 1; CR = 1000; NC = int(DUR * CR) + 2
MASTER, MUSIC = 0.8, 0.4
buf = {}
def load(n):
    if n not in buf:
        x, sr = sf.read(SND + n + '.ogg', always_2d=True, dtype='float32')
        if sr != SR:
            idx = np.arange(0, len(x) - 1, sr / SR); x = np.stack([np.interp(idx, np.arange(len(x)), x[:, c]) for c in range(x.shape[1])], 1).astype(np.float32)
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
    return np.tile(b, (int(np.ceil(N / len(b))) + 1, 1))[:N]
def place(out, x, t, rate=1.0, gain=1.0):
    if rate != 1.0:
        idx = np.arange(0, len(x) - 1, rate); x = np.stack([np.interp(idx, np.arange(len(x)), x[:, ch]) for ch in (0, 1)], 1)
    s = int(t * SR); e = min(N, s + len(x))
    if s < N: out[s:e] += gain * x[:e - s]
sfx = np.zeros((N, 2), np.float32); duck = []; last = {}; run_on = []; speed = []; bgm_on = 0.0; cnt = {}  # BGM already runs from the title before the log starts
for e in log:
    n, t = e['name'], e['t']
    if n == '@duck_music': duck += [(t, 0.35, 0.04), (t + 1.2, 1.0, 0.35)]; continue
    if e.get('loop') == 'bgm': continue
    if n in ('@loop_on', '@loop_off') and e.get('loop') == 'run_loop': run_on.append((t, n == '@loop_on')); continue
    if n == '@speed': speed.append((t, e['speed'])); continue
    if n.startswith('@'): continue
    cue = e.get('cue', n)
    if t - last.get(cue, -1e9) < 0.045: continue
    last[cue] = t; cnt[n] = cnt.get(n, 0) + 1
    place(sfx, load(n), t, e.get('rate', 1), e.get('gain', 0.7))
# run loop: gain from speed while running
ev_g, ev_r = [], []; running = False; sp = 0.0
for t, kind, val in sorted([(t, 'r', v) for t, v in run_on] + [(t, 's', v) for t, v in speed]):
    if kind == 'r': running = val
    else: sp = val
    ev_g.append((t, min(0.42, 0.07 + sp * 0.06) if running else 0.0, 0.05)); ev_r.append((t, 0.92 + min(0.28, sp * 0.035), 0.05))
run = looped('run_loop', curve(ev_r, 0.92)) * curve(ev_g, 0.0)
dk = curve(duck, 1.0)
music = np.zeros((N, 2), np.float32)
if bgm_on is not None:
    s = int(bgm_on * SR); m = looped('bgm')[:N - s]; music[s:] = m * MUSIC
music *= dk
mix = (sfx + run + music) * MASTER
end_fade = np.clip((DUR - np.arange(N) / SR) / 2.0, 0, 1)[:, None]; mix *= end_fade
L0 = pyln.Meter(SR).integrated_loudness(mix); mix *= 10 ** ((-16 - L0) / 20)
pk = np.abs(mix).max(); mix = mix / pk * 0.89 if pk > 0.89 else mix
sf.write(sys.argv[2], mix, SR); print('mix', round(DUR, 2), 's, was', round(L0, 1), 'LUFS -> -16, peak', round(float(np.abs(mix).max()), 3), 'bgm_on', bgm_on, 'cues', cnt)
