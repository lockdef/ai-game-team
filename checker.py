#!/usr/bin/env python3
"""Checker: grades each agent against its DONE WELL list with evidence; writes checker-r<round>.json.
Deterministic where a number or a file can decide; Opus's review decides look items; fun/feel stay UNVERIFIED.
Rules: round cap (orchestrator, max 2), and an item failing with the same evidence as last round => repeat => escalate."""
import json, os, sys, re, glob, subprocess
RUN, RND = sys.argv[1], int(sys.argv[2]); st = json.load(open(os.path.join(RUN, 'state.json'))); task = st['task']
REPO = '/workspace/ai-games-lab'; G = os.path.join(REPO, 'games', task['game']); P = lambda *a: os.path.join(RUN, *a)
def rd(p):
    try: return open(p, encoding='utf-8').read()
    except Exception: return ''
def item(i, ok, ev, fix=''): return {'id': i, 'pass': bool(ok), 'evidence': ev, 'fix': '' if ok else fix}
N = st['nodes']; agents = {}; unverified = ['釣りの手触り・楽しさ（人が遊ぶまで）', '音の聞こえ方（人の耳）']
# ---- Builder
ho = rd(os.path.join(G, 'qa', 'handoff.md')); miss = re.search(r'missing:\s*(\d+)', ho); brk = re.search(r'broken:\s*(\d+)', ho)
rows = dict(re.findall(r'^\| (R\d+) \| (\S+) \|', ho, re.M))
ev = sorted(glob.glob(os.path.join(G, 'qa', 'evidence', 'run-*', 'evidence.json')))
E = json.load(open(ev[-1])) if ev else {}
lay = [c for c in E.get('captures', []) if not c.get('report', {}).get('layoutOk', False)]
pt = json.load(open(os.path.join(G, 'qa', 'playtest-report.json'))) if os.path.exists(os.path.join(G, 'qa', 'playtest-report.json')) else {}
nov = pt.get('novice') or []; nov_avg = sum(x.get('count', 0) for x in nov) / len(nov) if nov else None
comp = pt.get('competent') or []; comp_avg = sum(x['count'] for x in comp) / len(comp) if comp else 0
perf = re.search(r'draw calls:\s*(\d+)\s*/\s*budget\s*<\s*(\d+)', ho)
gs = subprocess.run(['git', 'status', '--porcelain'], cwd=REPO, capture_output=True, text=True).stdout.splitlines()
base = set(st.get('git_baseline', [])); outside = [l for l in gs if l not in base and not l[3:].startswith(f'games/{task["game"]}/')]
B = [item('B1', miss and brk and miss.group(1) == '0' and brk.group(1) == '0' and 'R17' in rows, f'handoff missing={miss and miss.group(1)} broken={brk and brk.group(1)} R17={rows.get("R17")}',
          'qa/harness.mjs + qa/brief.md: add row R17 (all sound files decode) and make missing=broken=0'),
     item('B2', ev and not lay and not E.get('errors'), f'{ev[-1] if ev else "no evidence"} layout_fail={len(lay)} errors={len(E.get("errors", []))}', 'fix the layout/console errors listed in evidence.json'),
     item('B3', nov_avg is not None and nov_avg >= 1, f'playtest-report novice avg={nov_avg} competent avg={comp_avg:.1f} (random bot is not a novice)',
          'playtest.mjs + game-core.js: add a "novice" bot (reacts 0.45 s late, hooks the first strong bite, no rod angle) to the report; if it averages <1 fish, widen the hook window until it does, keeping competent avg <= +15%'),
     item('B4', perf and int(perf.group(1)) < int(perf.group(2)), f'handoff {perf.group(0) if perf else "no perf line"}', 'cut draw calls under the budget'),
     item('B5', not outside, f'git changes outside games/{task["game"]}: {outside[:5]}', 'revert changes outside the game folder')]
if os.path.exists(os.path.join(G, 'qa', 'human-check.md')):
    q = len(re.findall(r'^\s*(\d+[.)]|[-*]|Q\d)', rd(os.path.join(G, 'qa', 'human-check.md')), re.M)); B.append(item('B6', q >= 3, f'qa/human-check.md questions={q}', 'qa/human-check.md: write exactly 3 one-word questions'))
else: B.append(item('B6', False, 'qa/human-check.md missing', 'qa/human-check.md: write the 3 one-word questions for the owner (R03/R05)'))
agents['Builder'] = B
# ---- ArtDirector (Opus review via handoff; offline => unverified, not pass)
key = f'art_review_r{RND}' if RND else 'art_review'; rev = rd(P(f'look-review-r{RND}.md')) or rd(P('look-review-r0.md'))
css = rd(os.path.join(G, 'style.css')); fams = sorted(set(f.strip() for f in re.findall(r"font-family:\s*['\"]?([^;'\",]+)", css) if not re.match(r'(inherit|var\(|serif|sans-serif|monospace)', f.strip())))
banned = [f for f in fams if f in ('Oxanium', 'Russo One', 'Dela Gothic One', 'Inter', 'Noto Sans JP')]
glow = subprocess.run(['rg', '-n', '-i', r'text-shadow:\s*0 0 [1-9]|AdditiveBlending|bloom|linear-gradient\([^)]*(#f0f|#0ff|magenta|cyan)', G, '-g', '*.css', '-g', '*.js', '-g', '!vendor'], capture_output=True, text=True).stdout.strip().splitlines()
px = [float(x) for x in re.findall(r'font-size:\s*([\d.]+)px', css)]; rem = [float(x) * 16 for x in re.findall(r'font-size:\s*([\d.]+)rem', css)]; small = min(px + rem) if px + rem else None
revsec = rev.split('## REVIEW', 1)[-1].split('## BACKLOG', 1)[0]; vm = re.search(r'\b(PASS|FAIL)\b', revsec); fixes = re.findall(r'^\d+[.)] .+', revsec, re.M)
A = [item('A1', not banned and len(fams) <= 4, f'style.css families={fams}', 'replace banned fonts'),
     item('A3', not glow, f'glow grep hits={len(glow)} {glow[:2]}', 'remove glow / neon gradient')]
A.append(item('A4', small is not None and small >= 12, f'smallest css font-size={small}px', 'raise the smallest text to >= 12 px at 390x844'))
if N.get(key, {}).get('status') == 'offline' or not rev:
    unverified.append('Art Director のレビュー（Mac オフライン）'); A.append({'id': 'A2', 'pass': None, 'evidence': 'no Opus review', 'fix': ''})
else:
    A.append(item('A2', vm and vm.group(1) == 'PASS', f'look-review verdict={vm and vm.group(1)} fixes={len(fixes)}',
                  f'apply Art Director fixes 1-3 exactly as written in {P(f"look-review-r{RND}.md") if os.path.exists(P(f"look-review-r{RND}.md")) else P("look-review-r0.md")} (' + ' | '.join(re.sub(r"[*]", "", f.strip())[:70] for f in fixes[:3]) + ')'))
    A.append(item('A5', len(fixes) <= 10, f'review fixes={len(fixes)} (<=10)', 'Art Director: at most 10 fixes'))
agents['ArtDirector'] = A
# ---- SoundVideo
sq = json.load(open(P(f'sound-qa-r{RND}.json'))) if os.path.exists(P(f'sound-qa-r{RND}.json')) else {}
VER = int(str(st.get('version', 'v1'))[1:] or 1)
exp = dict(x.split('=') for x in (task.get('expect_hits') or '').split()) if VER >= 2 else {}
rhy = (task.get('rhythmic') or '').split() if VER >= 2 else []
dbl = [k for k, v in sq.items() if v['kind'] == 'oneshot' and v['hits'] != int(exp.get(k, 1))]; gaps = [k for k, v in sq.items() if v['kind'] == 'loop' and v['max_gap_ms'] > 50 and k not in rhy]
clicks = [k for k, v in sq.items() if v['kind'] == 'loop' and ((v['seam_ratio'] > 10) if VER < 2 else (v.get('seam_ratio_p99', 0) > 1.0))]; bgm = sq.get('bgm', {})
svo = N.get('sound_video', {}).get('output', {}); fp = svo.get('ffprobe', {}) if isinstance(svo.get('ffprobe'), dict) else {}
streams = fp.get('streams', []); has_a = any(s['codec_type'] == 'audio' for s in streams); vfps = [eval(s['r_frame_rate']) for s in streams if s['codec_type'] == 'video']
dur = float(fp.get('format', {}).get('duration', 0)); seams = json.load(open(svo['seams'])) if svo.get('seams') and os.path.exists(svo['seams']) else None
stale = sum(s['stale'] for s in seams) if seams is not None and all('stale' in s for s in seams) else None
cred = 'Powered by Stability AI' in rd(os.path.join(G, 'README.md')) and 'Stability AI' in rd(os.path.join(G, 'index.html'))
S = [item('S1', sq and not dbl and not gaps, f'sound-qa oneshot hits!=1: {[(k, sq[k]["hits"]) for k in dbl]}; loop gaps>50ms: {[(k, sq[k]["max_gap_ms"]) for k in gaps]}',
          '; '.join([f'sound/{k}.ogg: trim_first_hit' for k in dbl] + [f'sound/{k}.ogg: close_gap' for k in gaps])),
     item('S2', bgm.get('lufs') is not None and abs(bgm['lufs'] - bgm['target']) <= 1 and not clicks, f'bgm {bgm.get("lufs")} LUFS (target {bgm.get("target")}); seam clicks: {[(k, sq[k]["seam_ratio"]) for k in clicks]}',
          '; '.join(([f'sound/bgm.ogg: loudnorm to {bgm.get("target")} LUFS'] if bgm and abs(bgm['lufs'] - bgm['target']) > 1 else []) + [f'sound/{k}.ogg: crossfade the loop seam' for k in clicks])),
     item('S3', has_a and vfps and vfps[0] >= 30 and dur > 30, f'play.mp4 audio={has_a} fps={vfps} dur={dur:.1f}s', 'Sound & Video: re-encode with audio at 30 fps'),
     item('S4', stale == 0, f'seams.json cuts={len(seams) if seams is not None else None} stale ripples at cut frames={stale}', 'main.js installRecorder: at a cut (film after skipped frames) hide all ripples and flecks before rendering'),
     item('S5', cred, f'"Stability AI" in README={("Powered by Stability AI" in rd(os.path.join(G, "README.md")))} index.html={("Stability AI" in rd(os.path.join(G, "index.html")))}', 'index.html title screen: add a small credit line "Powered by Stability AI" in the existing credit style')]
agents['SoundVideo'] = S
# ---- Lead
L = [item('L1', os.path.exists(P('memory-read.txt')), rd(P('memory-read.txt')).strip() or 'no memory-read.txt', 'Lead: read team/memory.md before the run'),
     item('L2', 1 <= len(task['gaps']) <= 3, f'gaps chosen={len(task["gaps"])}', 'Lead: choose 1-3 gaps'),
     item('L3', RND <= 2, f'round={RND}', 'Lead: stop at 2 rounds'),
     item('L4', os.path.exists(os.path.join(os.path.dirname(os.path.dirname(RUN)), 'kpi.jsonl')), 'team/kpi.jsonl exists', 'Lead: keep kpi.jsonl')]
agents['Lead'] = L
# ---- routing, repeat detection
prev = json.load(open(P(f'checker-r{RND-1}.json'))) if RND and os.path.exists(P(f'checker-r{RND-1}.json')) else None
OWNER = {'B': 'Builder', 'A': 'Builder', 'L': 'Lead', 'S1': 'SoundVideo', 'S2': 'SoundVideo', 'S3': 'SoundVideo', 'S4': 'Builder', 'S5': 'Builder'}
route, esc = {}, []
for a, items in agents.items():
    for i in items:
        if i['pass'] is not False: continue
        if prev:
            pi = next((x for x in prev['agents'][a]['items'] if x['id'] == i['id']), None)
            if pi and pi['pass'] is False and pi['evidence'] == i['evidence']: i['repeat'] = True; esc.append(i['id']); continue
        to = OWNER.get(i['id'], OWNER.get(i['id'][0]))
        if to == 'SoundVideo' and i['id'] == 'S1': esc.append(i['id']); i['note'] = 'needs Mac regeneration + an ear; not automatable here'; continue
        route.setdefault(to, []).append(i['id'])
out = {'game': task['game'][:3], 'round': RND, 'agents': {}, 'unverified': unverified, 'escalated': esc,
       'route': [{'to': k, 'fix_ids': v} for k, v in route.items()]}
for a, items in agents.items():
    graded = [i for i in items if i['pass'] is not None]
    out['agents'][a] = {'score': f'{sum(1 for i in graded if i["pass"])}/{len(graded)}', 'items': items}
fails = any(i['pass'] is False for items in agents.values() for i in items)
out['verdict'] = 'PASS' if not fails else ('FAIL' if route else 'ESCALATE')
json.dump(out, open(P(f'checker-r{RND}.json'), 'w'), indent=1, ensure_ascii=False)
print(out['verdict'], {a: v['score'] for a, v in out['agents'].items()}, 'route', out['route'], 'esc', esc)
