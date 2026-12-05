# Crossfade a loop's seam (tail blended into head, equal-power, 60 ms) so the wrap point has no click.
# usage: python loop_fix.py <in.ogg> <out.wav>
import sys, subprocess, tempfile, os, numpy as np, soundfile as sf
src, dst = sys.argv[1:3]; w = os.path.join(tempfile.mkdtemp(), 'a.wav')
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', src, w], check=True)
x, sr = sf.read(w, always_2d=True); L = int(0.06 * sr); t = np.linspace(0, np.pi / 2, L)[:, None]
y = x[:-L].copy(); y[:L] = x[:L] * np.sin(t) + x[-L:] * np.cos(t)
sf.write(dst, y, sr); print('loop crossfaded', src, len(x) / sr, '->', len(y) / sr)
