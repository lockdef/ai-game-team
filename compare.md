# 008 改善パス 比較（v1 / v2 / v3 + シェーダー自己ループ）

時間は JST。Opus はサブスクなので金額は載せず、時間だけ記録。

## v1 / v2 / v3

| | v1 | v2 | v3 |
|---|---|---|---|
| run id | 1205-1914-008-v1 | 1205-2049-008-v2 | 1205-2212-008-v3 |
| 全体の時間 | 95 min | 83 min | 76 min |
| 手直しの往復 | 1 | 2 | 1 |
| 最終判定 | ESCALATE | ESCALATE | PASS |
| Builder | 6/6 | 6/6 | 6/6 |
| ArtDirector | 3/3 | 4/5 | 3/3 |
| SoundVideo | 4/5 | 5/5 | 5/5 |
| Lead | 4/4 | 4/4 | 4/4 |
| Builder 1回の時間 (分) | 13, 0, 17 | 30, 15, 16 | 44, 1 |
| Opus 1回の時間 | 1207 s effort max | 268.7 s effort high<br>r1: 98.0 s effort high<br>r2: 126.3 s effort high | 未確認 |
| 人に回した項目 | A2, S1 | A2 | なし |

- v2 の Opus は effort high（4.5 分 / 1.6 分 / 2.1 分）。速くなった主因は「前回指摘の差分だけ見る」レビューと小さいパック。以後は常に effort max。
- v1 の Opus r0 は effort max・フルパックで 20 分。r1 は Mac 接続が切れて未確認（あとで届いた分は採点に使わず保存のみ）。
- v3 の Opus 受け入れレビューはシェーダー自己ループ r0 の BRIEF に統合（a: 魚影の墨線 未完了→r1 F5、b: 未確認、c: 富士の凹カーブ 完了）。

## シェーダー自己ループ（Opus max 採点、1〜10、8 以上で合格）

| 軸 | r0 | r1 | r2 | r3 | r4 |
|---|---|---|---|---|---|
| 水面 | 5 | 6 | 7 | 7 | 7 |
| 空 | 5 | 5 | 8 | 8 | 8 |
| 紙・摺り | 3 | 6 | 6 | 6 | 8 |
| 光・ぼかし | 4 | 6 | 6 | 7 | 8 |
| 線 | 6 | 6 | 8 | 8 | 8 |
| ポスト | 3 | 4 | 5 | 6 | 8 |
| 性能 | 10 | 7 | 7 | 9 | 8 |
| ベンチ比 | 4 | 5 | 6 | 7 | 7 |
| draw calls 机/スマホ | 84/64 | 84/64 | 84/64 | 84/64 | 84/64 |
| check.sh | PASS | PASS | PASS | PASS | PASS |
| Builder モデル | - | swe-2-1-high | swe-2-1-high | swe-2-1-max | swe-2-1-max |
| Builder 時間 | - | 139 分 | 63 分 | 82 分 | 29 分 |
| Opus 時間 | 941 s effort max | 932 s effort max | 1346 s effort max | 939 s effort max | 1128 s effort max (wall incl. Mac sleep) |

- 結果: **STUCK**。人に回した（同じ指摘が2回）: water-line-weight
- 各ラウンドで直した項目: r1: post-rt-quality, print-grain-baren, land-time-of-day-ramp, water-line-weight, fish-shadow-sumi-rim; r2: post-rt-quality, print-grain-baren, sky-printed-bands, water-line-weight; r3: water-line-weight, hash-without-sine, kento-zure-visible, land-time-of-day-ramp; r4: kento-zure-visible, land-time-of-day-ramp; r5: 

### 前後スクリーンショット（同じシード・同じカメラ）

- 前後を横に並べた画像（左 r0 / 右 最終）: runs/shader-008/before-after/desktop-dusk.jpg, desktop-night.jpg, desktop-fight.jpg, desktop-title.jpg, mobile-dusk.jpg, mobile-night.jpg
- r0: runs/shader-008/r0/contact.jpg （個別: runs/shader-008/r0/shots/desktop-dusk.jpg, desktop-night.jpg, mobile-night.jpg ほか）
- r1: runs/shader-008/r1/contact.jpg （個別: runs/shader-008/r1/shots/desktop-dusk.jpg, desktop-night.jpg, mobile-night.jpg ほか）
- r2: runs/shader-008/r2/contact.jpg （個別: runs/shader-008/r2/shots/desktop-dusk.jpg, desktop-night.jpg, mobile-night.jpg ほか）
- r3: runs/shader-008/r3/contact.jpg （個別: runs/shader-008/r3/shots/desktop-dusk.jpg, desktop-night.jpg, mobile-night.jpg ほか）
- r4: runs/shader-008/r4/contact.jpg （個別: runs/shader-008/r4/shots/desktop-dusk.jpg, desktop-night.jpg, mobile-night.jpg ほか）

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
