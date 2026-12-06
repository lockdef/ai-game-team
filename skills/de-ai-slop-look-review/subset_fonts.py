# Re-subset a game's webfonts to exactly the characters used in its html/js/mjs/css (run after EVERY copy change).
# Generalised from ai-games-lab-build/008-resubset.py.
# usage: python subset_fonts.py <game_dir> <src_font_dir> Source.ttf:OutName [Source2.ttf:OutName2 ...]
# writes <game_dir>/fonts/<OutName>.woff2 ; keep the OFL.txt of each family in <game_dir>/fonts/. deps: fonttools brotli
import os, sys
from fontTools import subset
G, src, jobs = sys.argv[1], sys.argv[2], [a.split(':') for a in sys.argv[3:]]
txt = ''
for dp, _, fs in os.walk(G):
    if '/qa/evidence' in dp: continue
    for fn in fs:
        if fn.endswith(('.html', '.js', '.mjs', '.css')): txt += open(os.path.join(dp, fn), encoding='utf-8').read()
chars = {c for c in set(txt) | {chr(c) for c in range(0x20, 0x7f)} | set('０１２３４５６７８９○×−・…「」『』（）、。！？：／〜ー') if ord(c) >= 0x20}
for f, o in jobs:
    opt = subset.Options(); opt.flavor = 'woff2'; opt.layout_features = ['*']; opt.notdef_outline = True
    fnt = subset.load_font(os.path.join(src, f), opt); s = subset.Subsetter(opt); s.populate(text=''.join(sorted(chars))); s.subset(fnt)
    os.makedirs(os.path.join(G, 'fonts'), exist_ok=True); subset.save_font(fnt, os.path.join(G, 'fonts', o + '.woff2'), opt)
    print(o, os.path.getsize(os.path.join(G, 'fonts', o + '.woff2')), 'B')
print(len(chars), 'chars')
