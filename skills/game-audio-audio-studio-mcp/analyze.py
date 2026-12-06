# Analyse candidate takes: prints dur/peak/LUFS/onset/attack/active length/spectral centroid/flatness/loop seam/steadiness/stereo width,
# writes <dir>/spec/<name>.png spectrograms and <dir>/analysis.json.  usage: python analyze.py <dir-with-flac>
# deps: numpy soundfile pyloudnorm scipy matplotlib
import sys, glob, os, json, numpy as np, soundfile as sf, pyloudnorm as pyln
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy.signal import stft
d = sys.argv[1]; files = sorted(glob.glob(d + '/*.flac') + glob.glob(d + '/*.wav'))  # Audio Studio wrote .flac until 008, .wav from 009
rows = []
def db(x): return 20*np.log10(max(x,1e-9))
for f in files:
    x, sr = sf.read(f); m = x.mean(1) if x.ndim > 1 else x
    n = os.path.splitext(os.path.basename(f))[0]; dur = len(m)/sr; pk = np.abs(x).max()
    try: L = pyln.Meter(sr).integrated_loudness(x) if dur > 0.45 else float('nan')
    except Exception: L = float('nan')
    hop = int(sr*0.01); env = np.array([np.sqrt(np.mean(m[i:i+hop]**2)) for i in range(0, len(m)-hop, hop)])
    edb = 20*np.log10(env+1e-9); top = edb.max()
    act = np.where(edb > top-30)[0]; active = (act[-1]-act[0])*0.01 if len(act) else 0
    onset = act[0]*0.01 if len(act) else 0
    att = (np.argmax(edb > top-6) - (act[0] if len(act) else 0))*0.01
    F, T, Z = stft(m, sr, nperseg=2048); P = np.abs(Z)**2; spec = P.mean(1)
    cent = (F*spec).sum()/spec.sum(); flat = np.exp(np.mean(np.log(spec+1e-20)))/np.mean(spec)
    w = int(sr*0.05); seam = db(np.sqrt(np.mean((m[-w:]-m[:w])**2))) - db(np.sqrt(np.mean(m**2)))
    steady = np.std(edb[int(0.5/0.01):-int(0.5/0.01)]) if dur > 2 else float('nan')
    side = np.sqrt(np.mean((x[:,0]-x[:,1])**2))/(np.sqrt(np.mean(m**2))+1e-9) if x.ndim>1 else 0
    rows.append(dict(n=n, dur=round(dur,2), peak=round(db(pk),1), lufs=round(L,1), onset=round(onset,2), attack=round(att,2), active=round(active,2), cent=int(cent), flat=round(float(flat),3), seam=round(seam,1), steady=round(float(steady),1), side=round(float(side),2)))
    plt.figure(figsize=(6,2.2)); plt.pcolormesh(T, F, 10*np.log10(P+1e-12), shading='auto', vmin=-110, vmax=-20); plt.yscale('symlog', linthresh=500); plt.ylim(40, sr/2); plt.title(n, fontsize=8); plt.tight_layout(); os.makedirs(d+'/spec', exist_ok=True); plt.savefig(d+'/spec/'+n+'.png', dpi=70); plt.close()
json.dump(rows, open(d+'/analysis.json','w'), indent=0)
print(f"{'name':18}{'dur':>6}{'peak':>6}{'lufs':>7}{'onset':>6}{'att':>6}{'act':>6}{'cent':>6}{'flat':>7}{'seam':>6}{'stdy':>6}{'side':>6}")
for r in rows: print(f"{r['n']:18}{r['dur']:6}{r['peak']:6}{r['lufs']:7}{r['onset']:6}{r['attack']:6}{r['active']:6}{r['cent']:6}{r['flat']:7}{r['seam']:6}{r['steady']:6}{r['side']:6}")
