# Opus 見た目レビュー一式（009 で使ったもの）

| ファイル | 正本（編集はこちら） | 何をする |
|---|---|---|
| `pack.sh` | box `/workspace/ai-games-lab-build/009-look/pack.sh` | 最新の QA 証拠からレビュー用パック `r<N>/pack.tgz` を作る。ルール6（名指しした入力が欠けていたら exit 7） |
| `prompt.template.md` | box `/workspace/ai-games-lab-build/009-look/prompt.template.md` | Art Director（Opus）へのプロンプト。採点軸と JSON 出力形式 |
| `mode-r0.txt` / `mode-review.txt` | box 同上フォルダ | r0（BASELINE）と r1 以降（REVIEW）でプロンプトに差し込む文 |
| `inspect.mjs` | box 同上フォルダ | ヘッドレス Chrome でレビュー用スクショを撮る補助 |
| `review.sh` | **Mac** `~/ai-games-lab-work/009-look/review.sh` | Mac で `claude -p --no-session-persistence --model opus --effort max`（Read だけ許可）を回し、`r<N>/review.md` と時間を書く |

`pack.sh` などは `sync-repo.sh` が box の正本からコピーし直します。`review.sh` は 2026-12-07 に Mac から読んだ写しです（Mac 側を変えたら手で写し直す）。
パスは 009 用に書かれています。次のゲームでは `009` とゲームフォルダ名を直して使ってください。
