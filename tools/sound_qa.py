# Sound & Video audio QA: one-shot hit count, loop inner gaps and seam click, BGM loudness.
# usage: python sound_qa.py <sound_dir> <out.json> "<loops>" "<oneshots>" <bgm_lufs>
import sys, json, subprocess, tempfile, os, numpy as np, soundfile as sf, pyloudnorm as pyln
d, out, loops, ones, target = sys.argv[1], sys.argv[2], sys.argv[3].split(), sys.argv[4].split(), float(sys.argv[5])
tmp = tempfile.mkdtemp(); res = {}
def load(n):
    w = os.path.join(tmp, n + '.wav'); subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', os.path.join(d, n + '.ogg'), w], check=True)
    x, sr = sf.read(w, always_2d=True); return x, sr
def env_db(m, sr, win=0.01):
    h = int(sr * win); e = np.array([np.sqrt(np.mean(m[i:i + h] ** 2)) for i in range(0, len(m) - h, h)]); return 20 * np.log10(e + 1e-9)
for n in ones:
    x, sr = load(n); m = x.mean(1); e = env_db(m, sr); top = e.max()
    # a "hit" = a rise to within 8 dB of the top after the envelope fell 18 dB below the top for >= 60 ms
    hits, armed, low = 0, True, 0
    for v in e:
        if v < top - 18: low += 1
        else:
            if v > top - 8 and (armed or low >= 6): hits += 1; armed = False
            low = 0 if v > top - 18 else low
    res[n] = {'kind': 'oneshot', 'dur': round(len(m) / sr, 2), 'hits': hits, 'peak_db': round(float(20 * np.log10(np.abs(x).max() + 1e-9)), 1)}
for n in loops:
    x, sr = load(n); m = x.mean(1); e = env_db(m, sr); top = np.percentile(e, 95)
    quiet = e < top - 40; gap = run = 0
    for q in quiet: run = run + 1 if q else 0; gap = max(gap, run)
    jump = float(np.abs(x[0] - x[-1]).max()); typ = float(np.median(np.abs(np.diff(m)))) + 1e-9
    p99 = float(np.percentile(np.abs(np.diff(m)), 99)) + 1e-9
    r = {'kind': 'loop', 'dur': round(len(m) / sr, 2), 'max_gap_ms': gap * 10, 'seam_jump': round(jump, 4), 'seam_ratio': round(jump / typ, 1), 'seam_ratio_p99': round(jump / p99, 2)}
    if n == 'bgm': r['lufs'] = round(float(pyln.Meter(sr).integrated_loudness(x)), 2); r['target'] = target
    res[n] = r
json.dump(res, open(out, 'w'), indent=1, ensure_ascii=False); print(json.dumps(res, ensure_ascii=False))
