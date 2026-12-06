# Trim / loop-crossfade / normalise chosen takes and export .ogg (Vorbis) + .m4a (AAC) for the web.
# Generalised from ai-games-lab-build/008-audio/process.py (same maths; picks now come from a JSON file).
# usage: python process_picks.py picks.json <take_dir> <out_dir>
# picks.json: {"name": {"src": "f8_reel_v2", "start": 0.1, "end": 5.0, "xfade_ms": 250,
#                       "norm": ["peak", -3] | ["lufs", -16], "stereo": false}, ...}
#   xfade_ms > 0  -> seamless loop: the last xfade_ms is crossfaded into the head
#   xfade_ms == 0 -> one-shot: 3 ms fade-in, short squared fade-out (<= 80 ms)
#   music: end = start + bars*beats_per_bar*60/bpm  (cut on a bar line, e.g. 16 bars of 4/4 at 72 BPM = 53.33 s)
# deps: numpy soundfile pyloudnorm; ffmpeg on PATH with libvorbis + aac
import json, os, subprocess, sys
import numpy as np, soundfile as sf, pyloudnorm as pyln
picks, T, O = json.load(open(sys.argv[1])), sys.argv[2], sys.argv[3]
os.makedirs(O, exist_ok=True)
for n, p in picks.items():
    x, sr = sf.read(next(f for f in (os.path.join(T, p['src'] + e) for e in ('.flac', '.wav')) if os.path.exists(f)), always_2d=True)
    a, b, xf = p.get('start', 0.0), p['end'], p.get('xfade_ms', 0)
    x = x[int(a * sr):int(b * sr)].copy()
    if xf:
        k = int(xf / 1000 * sr); tail = x[-k:].copy(); x = x[:-k].copy()
        r = np.linspace(0, 1, k)[:, None]; x[:k] = x[:k] * r + tail * (1 - r)
    else:
        fi = int(0.003 * sr); x[:fi] *= np.linspace(0, 1, fi)[:, None]
        fo = int(min(0.08, (b - a) * 0.3) * sr); x[-fo:] *= np.linspace(1, 0, fo)[:, None] ** 2
    kind, target = p.get('norm', ['peak', -1])
    if kind == 'peak':
        x *= 10 ** (target / 20) / np.abs(x).max()
    else:
        L = pyln.Meter(sr).integrated_loudness(x); x *= 10 ** ((target - L) / 20)
        pk = np.abs(x).max()
        if pk > 0.89: x *= 0.89 / pk          # keep ~-1 dBFS headroom after LUFS gain
    if not p.get('stereo', False): x = x.mean(1, keepdims=True)   # one-shots mono: half the bytes, pan in Web Audio if needed
    sf.write(os.path.join(O, n + '.wav'), x, sr)
    big = p.get('stereo', False) or kind == 'lufs'
    w = os.path.join(O, n + '.wav')
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', w, '-c:a', 'libvorbis', '-q:a', '4' if big else '5', os.path.join(O, n + '.ogg')], check=True)
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', w, '-c:a', 'aac', '-b:a', '128k' if big else '96k', os.path.join(O, n + '.m4a')], check=True)
    print(n, round(len(x) / sr, 2), 's', os.path.getsize(os.path.join(O, n + '.ogg')), 'B ogg')
