#!/usr/bin/env python3
"""Write team/compare.md from run state files (v1, v2, v3) and the shader self-loop. Times only (Opus is a subscription)."""
import json, os, glob
T = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); R = os.path.join(T, 'runs')
runs = [('v1', '1205-1914-008-v1'), ('v2', '1205-2049-008-v2'), ('v3', '1205-2212-008-v3')]
def mins(s): return f'{s/60:.0f} min' if s else '-'
def opus_times(rid):
    out = []
    for f in sorted(glob.glob(os.path.join(R, rid, 'handoff', '*.time.txt'))): out += [l.strip() for l in open(f) if l.strip()]
    return out
rows = []
for v, rid in runs:
    st = json.load(open(os.path.join(R, rid, 'state.json'))); ck = sorted(glob.glob(os.path.join(R, rid, 'checker-r*.json')))
    last = json.load(open(ck[-1])); b = st['nodes']['builder'].get('history', [])
    rows.append((v, rid, st.get('wall_s'), st['round'], last['verdict'], {k: a['score'] for k, a in last['agents'].items()}, [round(h['sec'] / 60) for h in b if h.get('sec')], opus_times(rid), st.get('escalated') or []))
L = ['# 008 改善パス 比較（v1 / v2 / v3 + シェーダー自己ループ）', '', '時間は JST。Opus はサブスクなので金額は載せず、時間だけ記録。', '', '## v1 / v2 / v3', '',
     '| | v1 | v2 | v3 |', '|---|---|---|---|']
def row(name, f): L.append(f'| {name} | ' + ' | '.join(f(r) for r in rows) + ' |')
row('run id', lambda r: r[1]); row('全体の時間', lambda r: mins(r[2])); row('手直しの往復', lambda r: str(r[3])); row('最終判定', lambda r: r[4])
for ag in ['Builder', 'ArtDirector', 'SoundVideo', 'Lead']: row(ag, lambda r, ag=ag: r[5].get(ag, '-'))
row('Builder 1回の時間 (分)', lambda r: ', '.join(map(str, r[6])))
row('Opus 1回の時間', lambda r: '<br>'.join(r[7]) or '未確認')
row('人に回した項目', lambda r: ', '.join(r[8]) or 'なし')
L += ['', '- v2 の Opus は effort high（4.5 分 / 1.6 分 / 2.1 分）。速くなった主因は「前回指摘の差分だけ見る」レビューと小さいパック。以後は常に effort max。',
      '- v1 の Opus r0 は effort max・フルパックで 20 分。r1 は Mac 接続が切れて未確認（あとで届いた分は採点に使わず保存のみ）。',
      '- v3 の Opus 受け入れレビューはシェーダー自己ループ r0 の BRIEF に統合（a: 魚影の墨線 未完了→r1 F5、b: 未確認、c: 富士の凹カーブ 完了）。', '']
sp = os.path.join(R, 'shader-008', 'state.json')
if os.path.exists(sp):
    s = json.load(open(sp)); ax = ['water', 'sky', 'paper', 'lighting', 'outlines', 'postfx', 'perf', 'benchmark']
    jp = {'water': '水面', 'sky': '空', 'paper': '紙・摺り', 'lighting': '光・ぼかし', 'outlines': '線', 'postfx': 'ポスト', 'perf': '性能', 'benchmark': 'ベンチ比'}
    rs = sorted((int(k), v) for k, v in s['rounds'].items() if 'scores' in v)
    L += ['## シェーダー自己ループ（Opus max 採点、1〜10、8 以上で合格）', '', '| 軸 | ' + ' | '.join(f'r{n}' for n, _ in rs) + ' |', '|---|' + '---|' * len(rs)]
    for a in ax: L.append(f'| {jp[a]} | ' + ' | '.join(str(v['scores'].get(a, '-')) for _, v in rs) + ' |')
    L.append('| draw calls 机/スマホ | ' + ' | '.join(f'{v.get("perf", {}).get("desktop", {}).get("calls", "-")}/{v.get("perf", {}).get("mobile", {}).get("calls", "-")}' for _, v in rs) + ' |')
    L.append('| check.sh | ' + ' | '.join({True: 'PASS', False: 'FAIL', None: '-'}[v.get('check')] if n else 'PASS' for n, v in rs) + ' |')
    L.append('| Builder モデル | ' + ' | '.join('-' if n == 0 else ('swe-2-1-high' if n <= 2 else v.get('model', 'swe-2-1-max')) for n, v in rs) + ' |')
    tm = {}
    for f in glob.glob(os.path.join(R, 'shader-008', 'r*', 'opus-time.txt')): tm[int(f.split('/')[-2][1:])] = open(f).read().split(':', 1)[-1].strip()
    L.append('| Opus 時間 | ' + ' | '.join(tm.get(n, '-') for n, _ in rs) + ' |')
    L += ['', f'- 結果: **{s["status"]}**。人に回した（同じ指摘が2回）: {", ".join(s["escalated"]) or "なし"}', '- 各ラウンドで直した項目: ' + '; '.join(f'r{int(k)+1}: ' + ', '.join(v) for k, v in sorted(s['routed'].items(), key=lambda x: int(x[0]))), '',
          '### 前後スクリーンショット（同じシード・同じカメラ）', '']
    for n, _ in rs: L.append(f'- r{n}: runs/shader-008/r{n}/contact.jpg （個別: runs/shader-008/r{n}/shots/desktop-dusk.jpg, desktop-night.jpg, mobile-night.jpg ほか）')
open(os.path.join(T, 'compare.md'), 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
