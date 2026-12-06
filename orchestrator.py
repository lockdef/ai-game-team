#!/usr/bin/env python3
"""ai-game-team orchestrator: runs the team graph for one task, resumably.
Nodes: lead_plan -> (art_brief || builder) -> checksh -> (sound_video || art_review) -> join -> checker
       -> rework (max 2 rounds, repeat => escalate) -> approval gate -> publish -> report.
LLM steps that a script cannot call (Grok Bot, Opus on the Mac via the bot's machine shell) are HANDOFF nodes:
the orchestrator writes handoff/<node>.request.md with exact commands and exits 10; the bot does the step,
drops handoff/<node>.response.md (or <node>.offline), and re-runs `run.sh resume <run>`.
Exit codes: 0 done, 10 waiting for handoff, 20 waiting for approval, 1 error."""
import json, os, sys, time, subprocess, hashlib, re, shutil, threading, datetime, glob
from concurrent.futures import ThreadPoolExecutor
TEAM = os.path.dirname(os.path.abspath(__file__)); REPO = '/workspace/ai-games-lab'; WF = '/home/box/agent-data/workflows'
PY = ['uv', 'run', '-q', '--no-project', '--with', 'numpy', '--with', 'soundfile', '--with', 'pyloudnorm', '--with', 'scipy', 'python']
def _tailnet():
    # The tailnet URL is private (this repo is PUBLIC): env TAILNET_URL, else gitignored team/local.env.
    v = os.environ.get('TAILNET_URL')
    lf = os.path.join(TEAM, 'local.env')
    if not v and os.path.exists(lf):
        for ln in open(lf):
            if ln.strip().startswith('TAILNET_URL='): v = ln.split('=', 1)[1].strip().strip('"\'')
    return (v or 'http://TAILNET_URL-not-set').rstrip('/')
TAILNET = _tailnet()
CFG = json.load(open(os.path.join(TEAM, 'team.json')))
def now(): return datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
def sh(cmd, cwd=None, timeout=None, log=None):
    t = time.time(); p = subprocess.run(cmd, cwd=cwd, shell=isinstance(cmd, str), capture_output=True, text=True, timeout=timeout)
    out = (p.stdout or '') + (p.stderr or '')
    if log: open(log, 'a').write(f'$ {cmd if isinstance(cmd, str) else " ".join(cmd)}\n{out}\n[rc={p.returncode} {time.time()-t:.0f}s]\n')
    return p.returncode, out
def parse_task(path):
    t = open(path).read(); meta = {}
    for k in ['game', 'kind', 'bgm_lufs', 'loops', 'oneshots', 'record_query', 'expect_hits', 'rhythmic']:
        m = re.search(rf'^{k}:\s*(.+?)\s*(#.*)?$', t, re.M); meta[k] = m.group(1).strip() if m else None
    meta['gaps'] = re.findall(r'^\s+- (.+)$', t.split('## Builder work')[0], re.M); meta['text'] = t; return meta

def V(r): return int(str(r.st.get('version', 'v1'))[1:] or 1)
class Run:
    def __init__(self, rid):
        self.rid = rid; self.dir = os.path.join(TEAM, 'runs', rid); self.sp = os.path.join(self.dir, 'state.json')
        self.st = json.load(open(self.sp)); self.lock = threading.Lock()
        for d in ['nodes', 'handoff', 'art']: os.makedirs(os.path.join(self.dir, d), exist_ok=True)
    def save(self):
        with self.lock: json.dump(self.st, open(self.sp + '.tmp', 'w'), indent=1, ensure_ascii=False); os.replace(self.sp + '.tmp', self.sp)
    def p(self, *a): return os.path.join(self.dir, *a)
    def log(self, msg):
        line = f'- {now()} [{self.rid}] {msg}'; print(line, flush=True); open(self.p('run.log'), 'a').write(line + '\n')
    def node(self, name): return self.st['nodes'].setdefault(name, {'status': 'pending'})
    def record(self, name, status, inp=None, out=None, score=None, note=None, t0=None):
        n = self.node(name); n.update(status=status, end=now())
        if t0: n['sec'] = round(time.time() - t0, 1)
        for k, v in (('input', inp), ('output', out), ('score', score), ('note', note)):
            if v is not None: n[k] = v
        n.setdefault('history', []).append({'status': status, 'at': now(), 'round': self.st['round'], 'sec': n.get('sec')})
        json.dump(n, open(self.p('nodes', f'{name}.json'), 'w'), indent=1, ensure_ascii=False); self.save()
    @property
    def game_dir(self): return os.path.join(REPO, 'games', self.st['task']['game'])

# ---------------- nodes ----------------
def lead_plan(r):
    t0 = time.time(); mem = os.path.join(TEAM, 'memory.md'); m = open(mem).read()
    rc, gaps = sh(['python3', f'{WF}/game-build-skill-retro/skill_gaps.py', WF]); open(r.p('open-gaps.txt'), 'w').write(gaps)
    _, gs = sh(['git', 'status', '--porcelain'], cwd=REPO); r.st['git_baseline'] = [l for l in gs.splitlines() if l.strip()]
    task = r.st['task']; open(r.p('memory-read.txt'), 'w').write(f'memory read {now()} sha1={hashlib.sha1(m.encode()).hexdigest()[:10]}\n')
    prompt = open(os.path.join(TEAM, 'prompts', 'builder.md')).read().replace('<repo>', REPO).replace('<NNN-slug>', task['game']).replace('<build>', r.dir).replace('NNN', task['game'][:3])
    prompt += '\n\n# TODAY\n' + task['text'] + '\n\nGame dir (exists; edit in place): ' + r.game_dir + '\nLook brief: ' + r.p('look-brief.md') + '\n'
    open(r.p('builder-prompt.md'), 'w').write(prompt)
    r.record('lead_plan', 'done', inp={'memory': mem, 'task': task['path']}, out={'gaps_chosen': task['gaps'], 'builder_prompt': r.p('builder-prompt.md'), 'open_gaps_total': gaps.count('\n  - ')}, t0=t0)

def art_brief(r):
    t0 = time.time(); task = r.st['task']
    if task['kind'] == 'improve':  # existing game: the look is already decided; extract it so Builder keeps it
        css = open(os.path.join(r.game_dir, 'style.css')).read()
        fonts = sorted(set(re.findall(r"font-family:\s*['\"]?([^;'\",]+)", css))); hexes = sorted(set(re.findall(r'#[0-9a-fA-F]{6}\b', css)))
        open(r.p('look-brief.md'), 'w').write('# look brief (extracted from the shipped game; keep as is)\nfonts: ' + ', '.join(fonts) + '\npalette: ' + ' '.join(hexes[:12]) + '\nbanned: glow, neon or rainbow gradients, new fonts, translated-sounding JP copy\n')
        r.record('art_brief', 'done', out={'look_brief': r.p('look-brief.md'), 'mode': 'extracted (existing game, no Opus call)', 'fonts': fonts}, t0=t0); return
    handoff(r, 'art_brief', mac_opus_request(r, 'BRIEF'), r.p('look-brief.md'))

def builder(r):
    t0 = time.time(); n = r.node('builder'); rnd = r.st['round']
    log = r.p(f'builder-r{rnd}.log'); prompt = r.p('builder-prompt.md')
    if rnd > 0 and os.path.exists(r.p(f'fixes-r{rnd}-Builder.md')):
        prompt = r.p(f'builder-prompt-r{rnd}.md')
        open(prompt, 'w').write(open(r.p('builder-prompt.md')).read() + '\n\n# REWORK ROUND ' + str(rnd) + ' — fix ONLY these lines, change nothing else:\n' + open(r.p(f'fixes-r{rnd}-Builder.md')).read())
    if os.path.exists(log) and 'EXIT ' in open(log).read(): pass  # resumed after it finished
    else:
        r.node('builder').update(status='running', start=now(), log=log); r.save()
        sh([f'{WF}/devin-article-to-game-pipeline/run-devin.sh', r.game_dir, prompt, log, CFG['devin_model']], timeout=CFG['builder_timeout_s'])
    tail = open(log).read()[-3000:]; m = re.search(r'EXIT (\d+)', tail); rc = int(m.group(1)) if m else -1
    rc2, diff = sh(['git', 'status', '--porcelain'], cwd=REPO)
    changed = [l[3:] for l in diff.splitlines() if l.strip()]
    r.record('builder', 'done' if rc == 0 else 'failed', inp={'prompt': prompt, 'model': CFG['devin_model']}, out={'log': log, 'exit': rc, 'changed': changed}, t0=t0)

def checksh(r):
    t0 = time.time(); rc, out = sh(['sh', 'check.sh'], cwd=r.game_dir, timeout=1800, log=r.p(f'checksh-r{r.st["round"]}.log'))
    ok = rc == 0 and 'ALL CHECKS PASSED' in out
    r.record('checksh', 'done', out={'pass': ok, 'rc': rc, 'tail': out[-600:]}, t0=t0); return ok

def game_hash(r):
    h = hashlib.sha256()
    for f in sorted(glob.glob(r.game_dir + '/*.js') + glob.glob(r.game_dir + '/*.html') + glob.glob(r.game_dir + '/*.css') + glob.glob(r.game_dir + '/sound/*.ogg')):
        h.update(f.encode()); h.update(open(f, 'rb').read())
    return h.hexdigest()[:16]

def sound_video(r):
    t0 = time.time(); task = r.st['task']; rnd = r.st['round']; out = {}
    sq = r.p(f'sound-qa-r{rnd}.json')
    rc, o = sh(PY + [os.path.join(TEAM, 'tools', 'sound_qa.py'), os.path.join(r.game_dir, 'sound'), sq, task['loops'], task['oneshots'], task['bgm_lufs']], log=r.p('sound_video.log'))
    out['sound_qa'] = sq if rc == 0 else f'FAILED rc={rc}'
    # video: re-record only if the game changed (cache by content hash) when cache_video is on
    gh = game_hash(r); cache = os.path.join(TEAM, 'video-cache', gh); vdir = r.p(f'video-r{rnd}'); os.makedirs(vdir, exist_ok=True)
    if (CFG.get('cache_video') or V(r) >= 2) and os.path.exists(os.path.join(cache, 'play.mp4')):
        for f in ['play.mp4', 'seams.json', 'poster.jpg']: shutil.copy(os.path.join(cache, f), vdir)
        out['video_cache'] = 'hit ' + gh
    else:
        q = task.get('record_query') or 'record=30&bot=1&q=high'
        rc, o = sh(['node', os.path.join(TEAM, 'tools', 'record.mjs'), os.path.join(vdir, 'frames'), REPO, f'games/{task["game"]}/index.html', q, '99999', '3', '5', '0', '999999', '0'], timeout=3600, log=r.p('sound_video.log'))
        shutil.copy(os.path.join(vdir, 'frames', 'seams.json'), vdir)
        mix = CFG['mixdown'].get(task['game'])
        if mix: sh(PY + [mix, os.path.join(vdir, 'frames', 'audio-log.json'), os.path.join(vdir, 'mix.wav')], log=r.p('sound_video.log'))
        enc = ['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '30', '-i', os.path.join(vdir, 'frames', 'f%05d.jpg')]
        if mix: enc += ['-i', os.path.join(vdir, 'mix.wav')]
        enc += ['-vf', 'scale=in_range=full:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-maxrate', '3000k', '-bufsize', '6000k', '-g', '60']
        if mix: enc += ['-c:a', 'aac', '-b:a', '160k', '-ar', '44100', '-shortest']
        sh(enc + ['-movflags', '+faststart', os.path.join(vdir, 'play.mp4')], log=r.p('sound_video.log'))
        frames = sorted(glob.glob(os.path.join(vdir, 'frames', 'f*.jpg')))
        if frames: shutil.copy(frames[len(frames) // 2], os.path.join(vdir, 'poster.jpg'))
        shutil.rmtree(os.path.join(vdir, 'frames'), ignore_errors=True)
        os.makedirs(cache, exist_ok=True); [shutil.copy(os.path.join(vdir, f), cache) for f in ['play.mp4', 'seams.json', 'poster.jpg'] if os.path.exists(os.path.join(vdir, f))]
        out['video_cache'] = 'miss ' + gh
    rc, pr = sh(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_type,r_frame_rate:format=duration', '-of', 'json', os.path.join(vdir, 'play.mp4')])
    out.update(video=os.path.join(vdir, 'play.mp4'), seams=os.path.join(vdir, 'seams.json'), ffprobe=json.loads(pr) if rc == 0 else pr[-300:])
    r.record('sound_video', 'done', inp={'game_hash': gh}, out=out, t0=t0)

def mac_opus_request(r, mode):
    slug = r.st['task']['game']; mac = f'~/ai-games-lab-work/team/{r.rid}'
    prompt = open(os.path.join(TEAM, 'prompts', 'art-director.md')).read().replace('<BRIEF | REVIEW>', mode).replace('~/ai-games-lab-work/<NNN>', mac).replace('<style>', CFG['styles'].get(slug, 'see README'))
    files = sorted(os.listdir(r.p('art'))) if os.path.isdir(r.p('art')) else []
    prompt = re.sub(r'^- Game dir:.*$', f'- Everything is in THIS folder ({mac}): screenshots ' + ', '.join(f for f in files if f.endswith('.jpg')) + '; game source ' + ', '.join(f for f in files if f.endswith(('.css', '.html', '.js'))) + '; method notes ' + ', '.join(f for f in files if f.endswith('.md') and not f.startswith('prompt')) + f'. Art style: {CFG["styles"].get(slug, "see README")}.', prompt, flags=re.M)
    prompt = re.sub(r'^- Method notes:.*$', '- There is no separate reference sheet: use the real artworks/games named in the method notes as references.', prompt, flags=re.M)
    open(r.p('art', f'prompt-{mode}.md'), 'w').write(prompt)
    effort = CFG.get('opus_effort', 'max')  # always max (owner 2026-12-05); speed comes from delta review + small pack
    if V(r) >= 3 and mode == 'REVIEW':  # v3: acceptance review — judge only the task's look fixes; new ideas go to a backlog
        shutil.copy(r.st['task']['path'], r.p('art', 'task.md'))
        prompt = prompt.replace('- REVIEW: verdict PASS or FAIL, then at most 10 fixes, each: screenshot -> what is wrong -> exact change (file/function, number, hex).',
            '- REVIEW (acceptance): task.md lists the look fixes that were built this run. Verdict PASS if every one of them is visibly done in the screenshots and nothing from the banned looks appears; else FAIL with at most 3 fixes (only for those items or a clear regression). Put any other improvement ideas under a heading "## BACKLOG" — they do not affect the verdict. Skip the BRIEF section.')
        open(r.p('art', f'prompt-{mode}.md'), 'w').write(prompt)
    prev = r.p('look-review-r0.md')
    if V(r) >= 2 and mode == 'REVIEW' and r.st['round'] > 0 and os.path.exists(prev):
        shutil.copy(prev, r.p('art', 'previous-review.md'))
        prompt = prompt.replace('- REVIEW: verdict PASS or FAIL, then at most 10 fixes', '- REVIEW (delta): previous-review.md lists the fixes routed last round. Check ONLY whether those were done and whether anything regressed. Verdict PASS or FAIL, then at most 5 fixes')
        open(r.p('art', f'prompt-{mode}.md'), 'w').write(prompt)
    return f"""# HANDOFF art_{mode.lower()} (Mac, Opus) — Lead/Grok Bot runs this
Mac machineId {CFG['mac_machine_id']}. If the Mac is offline: `touch {r.p('handoff', f'art_{mode.lower()}.offline')}` and re-run (node becomes 未確認).
1. CopyFromBox {r.p('art', 'pack.tgz')} -> {mac}/pack.tgz
2. Mac shell: `mkdir -p {mac} && cd {mac} && tar xzf pack.tgz && {CFG['claude_bin']} -p --no-session-persistence --model opus --effort {effort} --permission-mode default --allowedTools Read --output-format json "$(cat prompt-{mode}.md)" > look-{mode.lower()}.json 2>&1; echo EXIT $?` (run it in the foreground of a persistent Mac shell; a nohup child died once). Then `python3 -c "import json;d=json.load(open('look-{mode.lower()}.json'));print(round(d['duration_ms']/1000),'s');open('look-{mode.lower()}.out.md','w').write(d['result'])"` and put the wall time (and usage-limit headroom if shown) into handoff/art_{mode.lower()}.time.txt (no dollars: subscription)
3. CopyToBox {mac}/look-{mode.lower()}.out.md -> {r.p('handoff', f'art_{mode.lower()}.response.md')}
4. `{TEAM}/run.sh resume {r.rid}`
"""

def handoff(r, name, request, out_path=None):
    req = r.p('handoff', f'{name}.request.md'); resp = r.p('handoff', f'{name}.response.md'); off = r.p('handoff', f'{name}.offline')
    if os.path.exists(resp):
        if out_path: shutil.copy(resp, out_path)
        r.record(name, 'done', out={'response': resp}); return 'done'
    if os.path.exists(off): r.record(name, 'offline', note='Mac offline -> 未確認'); return 'offline'
    if not os.path.exists(req): open(req, 'w').write(request)
    if r.node(name).get('status') != 'waiting': r.record(name, 'waiting', out={'request': req})
    return 'waiting'

def art_review(r):
    key = f'art_review_r{r.st["round"]}' if r.st['round'] else 'art_review'
    if r.node(key).get('status') in ('done', 'offline'): return r.node(key)['status']
    ev = sorted(glob.glob(os.path.join(r.game_dir, 'qa', 'evidence', 'run-*')))[-1]
    shots = [os.path.join(ev, f) for f in ['desktop-title.jpg', 'desktop-waiting.jpg', 'desktop-fight.jpg', 'desktop-dusk.jpg', 'desktop-result.jpg', 'mobile-title.jpg', 'mobile-result.jpg'] if os.path.exists(os.path.join(ev, f))]
    sh(['python3', f'{WF}/de-ai-slop-look-review/contact_sheet.py', r.p('art', 'contact.jpg'), '4'] + shots)
    for s in (shots if V(r) < 2 else [x for x in shots if os.path.basename(x) in ('desktop-title.jpg', 'desktop-fight.jpg', 'mobile-title.jpg', 'desktop-dusk.jpg', 'mobile-result.jpg')]): shutil.copy(s, r.p('art'))
    for k in CFG['look_notes'].get(r.st['task']['game'], []): shutil.copy(os.path.join(REPO, k), r.p('art'))
    for f in ['style.css', 'index.html', 'print-shader.js', 'main.js']:
        if os.path.exists(os.path.join(r.game_dir, f)): shutil.copy(os.path.join(r.game_dir, f), r.p('art'))
    prompt = mac_opus_request(r, 'REVIEW')  # writes art/prompt-REVIEW.md first, so it is inside the pack
    sh(f'tar czf pack.tgz --exclude=pack.tgz .', cwd=r.p('art'))
    return handoff(r, key, prompt, r.p(f'look-review-r{r.st["round"]}.md'))

def checker(r):
    t0 = time.time(); rnd = r.st['round']
    rc, o = sh(['python3', os.path.join(TEAM, 'checker.py'), r.dir, str(rnd)], log=r.p('checker.log'))
    res = json.load(open(r.p(f'checker-r{rnd}.json')))
    r.record(f'checker_r{rnd}', 'done', out={'file': r.p(f'checker-r{rnd}.json'), 'verdict': res['verdict']}, score={a: v['score'] for a, v in res['agents'].items()}, t0=t0)
    return res

def publish(r):
    t0 = time.time(); g = r.st['task']['game']; log = r.p('publish.log')
    if r.st.get('no_publish'): r.record('publish', 'skipped', note='no_publish'); return
    sh(['git', 'add', f'games/{g}'], cwd=REPO, log=log)
    rc, staged = sh(['git', 'diff', '--cached', '--name-only'], cwd=REPO)
    bad = [f for f in staged.split() if f.startswith('private-assets') or re.search(r'\.(vrm|fbx|psd|unitypackage)$', f, re.I)]
    if bad: sh(['git', 'reset', '-q'], cwd=REPO); r.record('publish', 'failed', note=f'private asset guard: {bad}'); return
    if not staged.strip(): r.record('publish', 'done', note='nothing to commit', t0=t0); return
    msg = r.st.get('commit_msg') or f'{g}: team run {r.rid}'
    sh(['git', 'commit', '-q', '-m', msg], cwd=REPO, log=log); sh(['git', 'pull', '--rebase', '-q'], cwd=REPO, log=log)
    rc, out = sh(['git', 'push', '-q'], cwd=REPO, log=log); _, h = sh(['git', 'rev-parse', '--short', 'HEAD'], cwd=REPO)
    _, code = sh(['curl', '-s', '-o', '/dev/null', '-w', '%{http_code}', f'{TAILNET}/games/{g}/'])
    r.record('publish', 'done' if rc == 0 else 'failed', out={'commit': h.strip(), 'push_rc': rc, 'files': staged.split(), 'tailnet_http': code}, t0=t0)

def report(r):
    rnd = r.st['round']; c = json.load(open(r.p(f'checker-r{rnd}.json'))); g = r.st['task']['game']; pub = r.node('publish').get('output', {})
    sv = r.node('sound_video').get('output', {})
    lines = [f'# 朝の報告（下書き） {g}  run {r.rid}', f'- 遊ぶ: {TAILNET}/games/{g}/', f'- スクショ: {r.p("art", "contact.jpg")}', f'- 動画: {sv.get("video")}',
             '- 採点: ' + ' / '.join(f'{a} {v["score"]}' for a, v in c['agents'].items()) + f'（判定 {c["verdict"]}、差し戻し {rnd} 回）']
    if c.get('unverified'): lines.append('- 未確認: ' + '、'.join(c['unverified']))
    esc = [i for a in c['agents'].values() for i in a['items'] if i['pass'] is False]
    if esc: lines.append('- 残った問題（あなたに上げます）: ' + ' ／ '.join(f'{i["id"]} {i["fix"]}' for i in esc))
    lines.append('- 直す穴: ' + ' ／ '.join(r.st['task']['gaps']))
    lines.append(f'- commit: {pub.get("commit", "-")}  tailnet HTTP {pub.get("tailnet_http", "-")}')
    lines.append('- スキル変更履歴: （Lead がレトロ後に追記）')
    open(r.p('report-draft.md'), 'w').write('\n'.join(lines) + '\n'); r.record('report', 'done', out={'draft': r.p('report-draft.md')})

# ---------------- graph ----------------
def step_graph(r):
    S = r.st; N = lambda k: r.node(k).get('status')
    if N('lead_plan') != 'done': lead_plan(r)
    if N('builder') != 'done' or N('art_brief') not in ('done', 'offline'):
        r.log('fan-out: art_brief || builder')
        with ThreadPoolExecutor(2) as ex:
            fa = ex.submit(art_brief, r) if N('art_brief') not in ('done', 'offline', 'waiting') else None
            fb = ex.submit(builder, r) if N('builder') != 'done' else None
            for f in (fa, fb):
                if f: f.result()
        if N('art_brief') == 'waiting': return 10
    while True:
        if N('checksh') != 'done' or S.get('need_check'):
            ok = checksh(r); S['need_check'] = False; r.save()
            if not ok:
                S['builder_selfretry'] = S.get('builder_selfretry', 0) + 1
                if S['builder_selfretry'] > 1: r.log('check.sh failed twice -> escalate'); S['escalated'] = ['check.sh failed after a self-retry']; break
                open(r.p(f'fixes-r{S["round"]}-Builder.md'), 'w').write('check.sh failed:\n' + r.node('checksh')['output']['tail']); r.node('builder')['status'] = 'pending'; builder(r); S['need_check'] = True; continue
        if N('sound_video') != 'done' or S.get('need_sv'):
            r.log('fan-out: sound_video || art_review')
            with ThreadPoolExecutor(2) as ex:
                fs = ex.submit(sound_video, r); fr = ex.submit(art_review, r); fs.result(); ar = fr.result()
            S['need_sv'] = False; r.save()
        else: ar = art_review(r)
        if ar == 'waiting': r.log('join waits for art_review handoff'); return 10
        r.log('join -> checker')
        res = checker(r)
        if res['verdict'] == 'PASS': break
        if res['verdict'] == 'ESCALATE' or S['round'] >= CFG['max_rounds']:
            S['escalated'] = [i['id'] for a in res['agents'].values() for i in a['items'] if i['pass'] is False]; r.log(f'escalate {S["escalated"]}'); break
        S['round'] += 1; r.save(); r.log(f'rework round {S["round"]}: {res["route"]}')
        for rt in res['route']:
            fixes = [i for a in res['agents'].values() for i in a['items'] if i['id'] in rt['fix_ids']]
            open(r.p(f'fixes-r{S["round"]}-{rt["to"]}.md'), 'w').write('\n'.join(f'- {i["id"]}: {i["fix"]}' for i in fixes) + '\n')
            if rt['to'] == 'Builder':
                for attempt in range(2):  # a Devin infrastructure error (not a code failure) gets one retry
                    r.node('builder')['status'] = 'pending'
                    if attempt: os.rename(r.p(f'builder-r{S["round"]}.log'), r.p(f'builder-r{S["round"]}-try1.log'))
                    builder(r)
                    if r.node('builder')['status'] == 'done': break
                if r.node('builder')['status'] != 'done':
                    S['escalated'] = S.get('escalated', []) + ['Builder failed twice (Devin error)']; r.log('builder failed twice -> escalate'); S['builder_dead'] = True
                S['need_check'] = True; S['need_sv'] = True
            elif rt['to'] == 'SoundVideo': sv_rework(r, fixes); S['need_sv'] = True
            elif rt['to'] == 'ArtDirector': S['need_sv'] = True  # a new review round is requested via handoff
        r.save()
    if not S.get('approved'):
        open(r.p('handoff', 'approval.request.md'), 'w').write(f'Approve publishing {S["task"]["game"]} (commit to private repo + tailnet) and sending the report.\n`{TEAM}/run.sh approve {r.rid} "<who/why>"`\n')
        r.log('approval gate: waiting'); return 20
    if N('publish') != 'done': publish(r)
    report(r); r.log('DONE'); return 0

def sv_rework(r, fixes):
    """Sound & Video rework on the box with Audio Studio-style processing (tools/audio_fix.py): loudnorm, trim_first_hit,
    close_gap, crossfade. Regeneration (new takes) needs the Mac + Audio Studio MCP and an ear; not automated here."""
    t0 = time.time(); g = r.game_dir; done = []
    for f in fixes:
        for part in f['fix'].split('; '):
            for name, op in re.findall(r'sound/(\w+)\.ogg: (loudnorm|trim_first_hit|close_gap|crossfade)', part):
                src = os.path.join(g, 'sound', name + '.ogg'); tmp = r.p(f'{name}.tmp.wav')
                rc, o = sh(PY + [os.path.join(TEAM, 'tools', 'audio_fix.py'), op, src, tmp, str(r.st['task']['bgm_lufs'])], log=r.p('sound_video.log'))
                if rc: done.append(f'{name}:{op}:FAILED'); continue
                for ext, codec in (('ogg', ['-c:a', 'libvorbis', '-q:a', '6']), ('m4a', ['-c:a', 'aac', '-b:a', '192k'])):
                    sh(['ffmpeg', '-y', '-loglevel', 'error', '-i', tmp, *codec, os.path.join(g, 'sound', f'{name}.{ext}')], log=r.p('sound_video.log'))
                os.remove(tmp); done.append(f'{name}:{op} ' + o.strip().splitlines()[-1][:80])
    r.record(f'sv_rework_r{r.st["round"]}', 'done', out={'applied': done}, t0=t0)

def main():
    a = sys.argv[1:]
    if not a: print(__doc__); sys.exit(1)
    if a[0] == 'start':
        task = parse_task(a[1]); task['path'] = os.path.abspath(a[1]); ver = a[2] if len(a) > 2 else 'v1'
        rid = datetime.datetime.now().strftime('%m%d-%H%M') + f'-{task["game"][:3]}-{ver}'; d = os.path.join(TEAM, 'runs', rid); os.makedirs(d)
        json.dump({'rid': rid, 'version': ver, 'task': task, 'round': 0, 'nodes': {}, 'started': now(), 't0': time.time()}, open(os.path.join(d, 'state.json'), 'w'), indent=1, ensure_ascii=False)
        print('RUN', rid); r = Run(rid)
    elif a[0] == 'approve':
        r = Run(a[1]); r.st['approved'] = {'by': a[2] if len(a) > 2 else 'owner', 'at': now()}; r.save(); r.log(f'approved: {r.st["approved"]}')
    elif a[0] == 'resume': r = Run(a[1])
    elif a[0] == 'status': print(json.dumps({k: v.get('status') for k, v in Run(a[1]).st['nodes'].items()}, ensure_ascii=False, indent=1)); return
    rc = step_graph(r); r.st['wall_s'] = round(time.time() - r.st['t0']); r.st['exit'] = rc; r.save(); sys.exit(rc)

if __name__ == '__main__': main()
