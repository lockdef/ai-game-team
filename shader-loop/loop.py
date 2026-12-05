#!/usr/bin/env python3
"""Shader quality self-loop for one game. Steps are idempotent; state in <run>/state.json.
  loop.py shots  <round>          fixed-seed shots + perf -> <run>/r<N>/shots/
  loop.py pack   <round>          Opus pack (before=r0 shots, after=rN shots, refs, code, notes) -> <run>/r<N>/pack.tgz
  loop.py ingest <round> <md>     parse Opus review (json block), stuck detector, decide next -> prints NEXT
  loop.py build  <round>          Devin builder on the routed fixes for round N (N>=1), then check.sh
Stop: all 8 scores >= 8, or round 5, or a routed key comes back with no gain on its axis (stuck -> escalate that key)."""
import json, os, re, subprocess, sys, shutil, glob, time
HERE = os.path.dirname(os.path.abspath(__file__)); TEAM = os.path.dirname(HERE)
REPO = '/workspace/ai-games-lab'; GAME = 'games/008-aizuri-angler'; GDIR = os.path.join(REPO, GAME)
RUN = os.path.join(TEAM, 'runs', 'shader-008'); REFS = '/workspace/shader-refs-local/benchmark-refs.jpg'
WF = '/home/box/agent-data/workflows'; MAXR = 5; AXES = ['water', 'sky', 'paper', 'lighting', 'outlines', 'postfx', 'perf', 'benchmark']
os.makedirs(RUN, exist_ok=True); SP = os.path.join(RUN, 'state.json')
st = json.load(open(SP)) if os.path.exists(SP) else {'rounds': {}, 'routed': {}, 'escalated': [], 'status': 'running'}
def save(): json.dump(st, open(SP, 'w'), indent=1, ensure_ascii=False)
def log(m):
    line = f'- {time.strftime("%H:%M")} shader-loop {m}'; print(line)
    open(os.path.join(RUN, 'loop.log'), 'a').write(line + '\n'); open(os.path.join(TEAM, 'status.md'), 'a').write(line + '\n')
def rd(n): d = os.path.join(RUN, f'r{n}'); os.makedirs(d, exist_ok=True); return d
cmd, n = sys.argv[1], int(sys.argv[2])
if cmd == 'shots':
    out = os.path.join(rd(n), 'shots'); shutil.rmtree(out, ignore_errors=True)
    p = subprocess.run(['node', os.path.join(TEAM, 'tools', 'shader_shots.mjs'), out, REPO, GAME + '/index.html'], capture_output=True, text=True, timeout=900)
    print(p.stdout[-600:], p.stderr[-600:])
    shots = sorted(glob.glob(os.path.join(out, '*.jpg')))
    subprocess.run(['python3', f'{WF}/de-ai-slop-look-review/contact_sheet.py', os.path.join(rd(n), 'contact.jpg'), '3'] + shots, check=True)
    rep = json.load(open(os.path.join(out, 'shots.json'))); st['rounds'].setdefault(str(n), {})['perf'] = rep['perf']; st['rounds'][str(n)]['night_state'] = [s['state'] for s in rep['shots'] if s['requested'] == 'night']
    save(); log(f'r{n} shots: {json.dumps({k: (v["calls"], v["frameMs"]) for k, v in rep["perf"].items()})} errors={len(rep["errors"])} night={st["rounds"][str(n)]["night_state"]}')
elif cmd == 'pack':
    d = rd(n); pk = os.path.join(d, 'pack'); shutil.rmtree(pk, ignore_errors=True); os.makedirs(pk)
    shutil.copytree(os.path.join(rd(0), 'shots'), os.path.join(pk, 'before')); shutil.copytree(os.path.join(d, 'shots'), os.path.join(pk, 'after'))
    shutil.copy(REFS, pk)
    for f in ['print-shader.js', 'main.js']: shutil.copy(os.path.join(GDIR, f), pk)
    for f in ['knowledge/visual/shader-finish-benchmarks.md', 'knowledge/visual/aizuri-e-woodblock-print.md']:
        if os.path.exists(os.path.join(REPO, f)): shutil.copy(os.path.join(REPO, f), pk)
    json.dump({'before': json.load(open(os.path.join(pk, 'before', 'shots.json')))['perf'], 'after': json.load(open(os.path.join(pk, 'after', 'shots.json')))['perf']}, open(os.path.join(pk, 'shots.json'), 'w'), indent=1)
    prev = os.path.join(rd(n - 1), 'review.md') if n > 0 else None
    if prev and os.path.exists(prev): shutil.copy(prev, os.path.join(pk, 'previous-review.md'))
    if os.path.exists(os.path.join(d, 'fixes.md')): shutil.copy(os.path.join(d, 'fixes.md'), os.path.join(pk, 'routed-fixes.md'))
    t = open(os.path.join(HERE, 'prompt-opus.template.md')).read()
    mode = 'BRIEF' if n == 0 else 'REVIEW'
    t = t.replace('{ROUND}', str(n)).replace('{MODE}', mode).replace('{MODE_TEXT}', open(os.path.join(HERE, f'mode-{mode.lower()}.txt')).read().strip())
    t = t.replace('{AFTER_NOTE}', 'baseline, same as before/' if n == 0 else f'after Builder round {n}')
    open(os.path.join(pk, 'prompt.md'), 'w').write(t)
    subprocess.run(['tar', 'czf', os.path.join(d, 'pack.tgz'), '-C', pk, '.'], check=True); log(f'r{n} pack ready ({mode}) {os.path.getsize(os.path.join(d, "pack.tgz"))//1024} KB')
elif cmd == 'ingest':
    md = open(sys.argv[3]).read(); shutil.copy(sys.argv[3], os.path.join(rd(n), 'review.md'))
    js = json.loads(re.findall(r'```json\s*(\{.*?\})\s*```', md, re.S)[-1])
    sc = js['scores']; r = st['rounds'].setdefault(str(n), {}); r['scores'] = sc; r['fixes'] = js.get('fixes', []); r['backlog'] = js.get('backlog', [])
    low = [a for a in AXES if (sc.get(a) or 0) < 8]
    prev_keys = set(st['routed'].get(str(n - 1), [])) if n > 0 else set()
    prev_sc = st['rounds'].get(str(n - 1), {}).get('scores', {})
    # stuck = the same finding (key) comes back after it was routed AND its axis did not improve -> escalate it now
    repeat = [f['key'] for f in r['fixes'] if f.get('key') in prev_keys and (sc.get(f.get('axis')) or 0) <= (prev_sc.get(f.get('axis')) or 0)]
    for k in repeat:
        if k not in st['escalated']: st['escalated'].append(k)
    route = [f for f in r['fixes'] if f.get('key') not in st['escalated']]
    st['routed'][str(n)] = [f['key'] for f in route]
    if not low: st['status'] = 'PASS'; nxt = 'PUBLISH (all >= 8)'
    elif n >= MAXR: st['status'] = 'CAP'; nxt = 'PUBLISH + ESCALATE (round cap)'
    elif not route: st['status'] = 'STUCK'; nxt = 'PUBLISH + ESCALATE (stuck: ' + ','.join(repeat) + ')'
    else: nxt = f'BUILD r{n + 1}: ' + ', '.join(f['id'] + ':' + f['key'] for f in route)
    save(); log(f'r{n} scores {json.dumps(sc)} low={low} repeat={repeat} -> {nxt}')
    fx = os.path.join(rd(n + 1), 'fixes.md')
    open(fx, 'w').write(f'# Shader round {n + 1}: apply ONLY these (from Opus review r{n}: {os.path.join(rd(n), "review.md")})\n' + '\n'.join(f'- {f["id"]} [{f["axis"]}] {f["where"]}: {f["change"]} (ref: {f.get("ref", "")})' for f in route) + '\n')
    print('NEXT', nxt)
elif cmd == 'build':
    d = rd(n); fx = open(os.path.join(d, 'fixes.md')).read()
    base = open(os.path.join(HERE, 'builder.template.md')).read()
    p = os.path.join(d, 'builder-prompt.md'); open(p, 'w').write(base.replace('{ROUND}', str(n)).replace('{FIXES}', fx).replace('{STATUS}', os.path.join(d, 'builder-status.md')))
    log(f'r{n} builder start (Devin swe-2-1-max)')
    for attempt in (1, 2):
        rc = subprocess.run([f'{WF}/devin-article-to-game-pipeline/run-devin.sh', GDIR, p, os.path.join(d, f'builder-{attempt}.log'), 'swe-2-1-max'], timeout=5400).returncode
        tail = open(os.path.join(d, f'builder-{attempt}.log')).read()[-400:] if os.path.exists(os.path.join(d, f'builder-{attempt}.log')) else ''
        if rc == 0 and 'Permission denied' not in tail: break
        log(f'r{n} builder attempt {attempt} rc={rc}; retry once')
    c = subprocess.run(['sh', 'check.sh'], cwd=GDIR, capture_output=True, text=True, timeout=1800)
    open(os.path.join(d, 'check.log'), 'w').write(c.stdout[-4000:] + c.stderr[-2000:])
    ok = 'ALL CHECKS PASSED' in c.stdout; st['rounds'].setdefault(str(n), {})['check'] = ok; st['rounds'][str(n)]['model'] = 'swe-2-1-max'; save(); log(f'r{n} builder done; check.sh {"PASS" if ok else "FAIL"}')
