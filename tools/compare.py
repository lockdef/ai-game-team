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
    import re as _re
    lg = open(os.path.join(R, 'shader-008', 'loop.log')).read()
    def btime(n):
        a = _re.findall(rf'- (\d\d):(\d\d) shader-loop r{n} builder start', lg); b = _re.findall(rf'- (\d\d):(\d\d) shader-loop r{n} builder done', lg)
        if not a or not b: return '-'
        m = (int(b[-1][0]) * 60 + int(b[-1][1])) - (int(a[-1][0]) * 60 + int(a[-1][1]))
        return f'{m % 1440} 分'
    L.append('| Builder 時間 | ' + ' | '.join('-' if n == 0 else btime(n) for n, _ in rs) + ' |')
    L.append('| Opus 時間 | ' + ' | '.join(tm.get(n, '-') for n, _ in rs) + ' |')
    L += ['', f'- 結果: **{s["status"]}**。人に回した（同じ指摘が2回）: {", ".join(s["escalated"]) or "なし"}', '- 各ラウンドで直した項目: ' + '; '.join(f'r{int(k)+1}: ' + ', '.join(v) for k, v in sorted(s['routed'].items(), key=lambda x: int(x[0]))), '',
          '### 前後スクリーンショット（同じシード・同じカメラ）', '']
    L.append('- 前後を横に並べた画像（左 r0 / 右 最終）: runs/shader-008/before-after/desktop-dusk.jpg, desktop-night.jpg, desktop-fight.jpg, desktop-title.jpg, mobile-dusk.jpg, mobile-night.jpg')
    for n, _ in rs: L.append(f'- r{n}: runs/shader-008/r{n}/contact.jpg （個別: runs/shader-008/r{n}/shots/desktop-dusk.jpg, desktop-night.jpg, mobile-night.jpg ほか）')
open(os.path.join(T, 'compare.md'), 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
extra = '''
## 補足
- Builder の時間には、box が一時停止していた時間が入っています（r1 は 23:28 開始、途中で約1時間半止まりました）。Opus r4 の時間には、Mac のスリープ中の時間が入っています。
- 性能：パソコンの frameMs は、ヘッドレス Chrome の SwiftShader で測った相対値です。r2 で 28.7 → 82.3 ms に上がったのは MSAA が原因でした（同じコードで MSAA を切ると 27.1 ms）。r3 で MSAA をやめて、ポスト処理の中のエッジ処理に置き換え、28.0 ms に戻りました。スマホは r0 が 8.52 ms、最終が 9.53 ms です。
- v3 の Builder 44 分にも、box の一時停止（約12分）が入っています。

## 行き詰まり（オーナーに判断をお願いする項目）: water-line-weight（水面の波線）
- r1〜r4 で毎回直しましたが、水面は 6 → 7 → 7 → 7 で止まりました。
- Opus r4 が見つけた根本原因：近くの波頭の線が、行の境目（crestSeed が変わる位置）で fwidth が跳ねて、まっすぐな紙色の破線と点になっています。手続きで描いた「リボン」に見えるのは、ここが主な原因です。
- 選択肢:
  1. Opus r4 の修正をそのまま入れる（printedLine の微分を行ごとに固定、波頭を1本ずつ弧を描くストロークにする）。追加の draw call なし、1ラウンド。効果は「破線と点が消える」ところまでで、8 に届くかは不明。
  2. 波の線を、手描きの線素材にする（Krita と KritaPilot で、広重・北斎風の波線を数種類描いてアトラスにし、水面シェーダーで並べる）。素材は自作なので無料。手間は半日ほど。いちばん「人が彫った線」に近づく。
  3. 近景の波頭だけ、先細りのリボンメッシュ（インスタンス描画、draw call +1〜2）にして、筆の太さの変化を形で出す。スマホは今の線のまま。
'''
open(os.path.join(T, 'compare.md'), 'a').write(extra)
