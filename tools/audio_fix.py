# Box-side Sound & Video fixes (the same operations Audio Studio MCP's process_audio does: trim, gain/LUFS, loop crossfade).
# usage: python audio_fix.py <op> <in.ogg> <out.wav> [target_lufs]
#   loudnorm        linear gain to the target LUFS (keeps loop seams intact); limits true peak to -1 dBFS
#   trim_first_hit  keep only the first event: cut where the envelope falls 18 dB under the top before the next rise, 15 ms fade
#   close_gap       splice out inner silences (>50 ms at -40 dB under the loop's P95) with 10 ms crossfades
#   crossfade       blend the last 60 ms into the first 60 ms (equal power) so the wrap has no click
import sys, subprocess, tempfile, os, numpy as np, soundfile as sf, pyloudnorm as pyln
op, src, dst = sys.argv[1:4]; w = os.path.join(tempfile.mkdtemp(), 'a.wav')
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', src, w], check=True); x, sr = sf.read(w, always_2d=True)
def env(m, h): return 20 * np.log10(np.array([np.sqrt(np.mean(m[i:i + h] ** 2)) for i in range(0, len(m) - h, h)]) + 1e-9)
h = int(sr * 0.01); m = x.mean(1)
if op == 'loudnorm':
    tgt = float(sys.argv[4]); L = pyln.Meter(sr).integrated_loudness(x); y = x * 10 ** ((tgt - L) / 20)
    pk = np.abs(y).max(); lim = 10 ** (-1 / 20)
    if pk > lim: y = np.tanh(y / lim) * lim  # gentle soft clip only on the rare peaks
    print('loudnorm', round(L, 2), '->', round(pyln.Meter(sr).integrated_loudness(y), 2), 'peak', round(20 * np.log10(np.abs(y).max()), 2))
elif op == 'trim_first_hit':
    e = env(m, h); top = e.max(); i = int(np.argmax(e > top - 8))
    while i < len(e) and e[i] > top - 18: i += 1
    cut = min(len(m), (i + 3) * h); y = x[:cut].copy(); f = int(0.015 * sr); y[-f:] *= np.linspace(1, 0, f)[:, None]
    print('trim', round(len(m) / sr, 3), '->', round(cut / sr, 3))
elif op == 'close_gap':
    e = env(m, h); top = np.percentile(e, 95); q = e < top - 40; segs = []; k = 0
    while k < len(q):
        if q[k]:
            j = k
            while j < len(q) and q[j]: j += 1
            if j - k > 5 and k > 0 and j < len(q): segs.append((k * h, j * h))
            k = j
        else: k += 1
    y = x; f = int(0.01 * sr)
    for a, b in reversed(segs):
        t = np.linspace(0, np.pi / 2, f)[:, None]; mid = y[a - f:a] * np.cos(t) + y[b:b + f] * np.sin(t)
        y = np.concatenate([y[:a - f], mid, y[b + f:]])
    print('close_gap removed', [(round(a / sr, 3), round((b - a) / sr, 3)) for a, b in segs])
elif op == 'crossfade':
    L = int(0.06 * sr); t = np.linspace(0, np.pi / 2, L)[:, None]; y = x[:-L].copy(); y[:L] = x[:L] * np.sin(t) + x[-L:] * np.cos(t)
    print('crossfade', round(len(x) / sr, 3), '->', round(len(y) / sr, 3))
sf.write(dst, y, sr)
