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

| 軸 | r0 | r1 | r2 |
|---|---|---|---|
| 水面 | 5 | 6 | 7 |
| 空 | 5 | 5 | 8 |
| 紙・摺り | 3 | 6 | 6 |
| 光・ぼかし | 4 | 6 | 6 |
| 線 | 6 | 6 | 8 |
| ポスト | 3 | 4 | 5 |
| 性能 | 10 | 7 | 7 |
| ベンチ比 | 4 | 5 | 6 |
| draw calls 机/スマホ | 84/64 | 84/64 | 84/64 |
| check.sh | PASS | PASS | PASS |
| Builder モデル | - | swe-2-1-high | swe-2-1-high |
| Opus 時間 | 941 s effort max | 932 s effort max | 1346 s effort max |

- 結果: **running**。人に回した（同じ指摘が2回）: なし
- 各ラウンドで直した項目: r1: post-rt-quality, print-grain-baren, land-time-of-day-ramp, water-line-weight, fish-shadow-sumi-rim; r2: post-rt-quality, print-grain-baren, sky-printed-bands, water-line-weight; r3: water-line-weight, hash-without-sine, kento-zure-visible, land-time-of-day-ramp

### 前後スクリーンショット（同じシード・同じカメラ）

- r0: runs/shader-008/r0/contact.jpg （個別: runs/shader-008/r0/shots/desktop-dusk.jpg, desktop-night.jpg, mobile-night.jpg ほか）
- r1: runs/shader-008/r1/contact.jpg （個別: runs/shader-008/r1/shots/desktop-dusk.jpg, desktop-night.jpg, mobile-night.jpg ほか）
- r2: runs/shader-008/r2/contact.jpg （個別: runs/shader-008/r2/shots/desktop-dusk.jpg, desktop-night.jpg, mobile-night.jpg ほか）
