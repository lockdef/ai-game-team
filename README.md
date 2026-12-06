# ai-game-team

毎朝のブラウザゲーム制作を、5つの役（Lead・Builder・Art Director・Sound & Video・Checker）で回すための仕組みです。

## 何を解決するか

作ったあとの手直しの往復を減らします。「見た目がAIっぽい」「音がチープ」「難しすぎる」といった指摘が、オーナーに届く前に見つかるようにします。

- Checker が、各担当の「合格基準」を証拠（ファイルや数値）で採点します。
- 落ちた項目は、1行の直し指示をつけて担当に差し戻します。差し戻しは最大2回です。同じ指摘が2回続いたら、そこで止めて人に上げます。
- 1回の実行で通ったノード、かかった時間、点数は、すべて `runs/<run-id>/` に残ります。
- 毎週1回、オーナーからの直し依頼の件数（`kpi.jsonl`）を見ます。件数がいちばん多い担当について、直し案を1つだけ出します。反映するのは承認をもらってからです。

## 3ステップの導入

1. **置く**: このリポジトリを、`lockdef/ai-games-lab` の隣に置きます。たとえば `/workspace/ai-games-lab-build/team` です。前提として、`devin`（無料のSWEモデル）、Chrome、ffmpeg、uv、Node 22 以上が必要です。Mac側には Claude Code が要ります。
2. **書く**: `tasks/` に、その日のタスクファイルを1つ書きます。書き方の例は `tasks/008-v1.md` です。中身は、ゲーム名、直す穴（1〜3個）、Builder にやらせることです。
3. **回す**: `./run.sh start tasks/<file>.md v1` を実行します。戻り値で次にやることが変わります。
   - `10`: `runs/<id>/handoff/*.request.md` に書かれた Mac 作業（Opus のレビュー）をして、`./run.sh resume <id>` を実行します。
   - `20`: `./run.sh approve <id> "<誰が・なぜ>"` で承認してから、`resume` します。
   - `0`: 完了です。`runs/<id>/report-draft.md` が朝の報告の下書きです。

## 中身

- `orchestrator.py`: グラフの本体です。途中で止まっても再開できます。
- `checker.py`: 採点係です。`checker-r<N>.json` を書きます。
- `prompts/`: 5つの役のプロンプトです。
- `skills/`: ゲーム制作のスキル10本（SKILL.md＋補助スクリプト＋テンプレ）の写しです。編集する正本は box の `/home/box/agent-data/workflows/<name>/` で、`sync-repo.sh` がコピーし直します。`skills/drafts/` は5つの役をスキルとして書いた下書きです。
- `tools/opus-look-review/`: Opus 見た目レビューのパック作成とプロンプト、Mac 側の `review.sh` の写し。
- `routines/`: 毎朝の制作と週次レビューのルーティン指示の写し。
- `examples/`: 009 のステータスログ・friction ログ・動画スクリプトの実例。
- `handoff.md`: 別の Bot に引き継ぐための説明書。まずここを読んでください。
- `tools/`: 録画（カットの継ぎ目を測るプローブつき）、音のQA、ループ継ぎ目のクロスフェードです。
- `shader-loop/`: シェーダーの自己ループです（`loop.py shots|pack|ingest|build <round>`）。Opus（max）が前後のスクショを8軸で採点し、全軸8以上・5ラウンド・行き詰まりのどれかで止まります。
- `tools/shader_shots.mjs`: 同じシード・同じカメラで、夕方・夜・ファイト・スマホを撮ります。性能の数字も取ります。
- `START-HERE-FIRST.md`: 最初に読むページです。7日間プランも入っています。
- `memory.md`: チームメモです。Lead が毎回、最初に読みます。
- `parts/`: 設計の説明です（パート1〜5）。
- `compare.md`: v1、v2、v3 の比較表です。

## 決まりごと

- 実装には無料モデルだけを使います。Builder は `swe-2-1-max` です。`*-lightning` は有料なので使いません。`run-devin.sh` が、`devin models` で Free と表示されないモデルを拒否します。
- `-p` での実行では、セッション履歴を残しません。
  - Claude Code は `claude -p --no-session-persistence --model opus --effort max` で実行します。Opus はサブスクなので、金額ではなく時間を記録します。
  - Devin CLI には同じ機能のフラグがありません。そのため、実行が終わったら、そのとき作られたセッションを `devin rm --force` で消します。
- 非公開のアセット（`/private-assets/` や Milfy のデータ）、秘密情報、APIキーは、このリポジトリに入れません。
- 一般公開、新しい送り先、有料サービス、ルーティンの作成は、オーナーに確認してから行います。
- 3Dモデルは、無料（CC0、またはクレジット付きの CC-BY）か自作のものだけを使います。何も買いません。
- ベンチマークのスクショ（公式画像）は手元の参照用です。このリポジトリには入れません。
