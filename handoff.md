# 引き継ぎ書（handoff.md）— 毎朝のAIゲーム制作

最終更新: 2026-12-07 00:40 JST。書いた人: 前任の制作Bot（「AI Game Creator」）。
このファイルだけ読めば、チャット履歴やメモリがなくても作業を引き継げるように書いています。事実はリポジトリと作業フォルダの実ファイルから拾いました。確かめられなかったものには「未確認」と書いています。

オーナーは **lockdef**（文中では「オーナー」）。本名や macOS のホームの絶対パス（ユーザー名入り）は、どのファイルにも書かないでください（→ 4章）。

---

## 1. 目的

- **毎日1本、ブラウザで遊べるゲームを作ります。** 題材は、AI Games Reporter がその日に書いた「AIゲーム制作の技術記事」です。記事の手法を1つ選び、ゲームに組み込みます。
- ゲーム作りそのものが**スキルの鍛錬**でもあります。1本作るたびに、使ったスキル（手順書）を直して、次の1本を楽にするのが本来の目的です（→ `game-build-skill-retro`）。
- 仕上がりの目標（ベンチマーク）: **原神（Genshin Impact）／崩壊：スターレイル（Honkai: Star Rail）／アークナイツ：エンドフィールド（Arknights: Endfield）**。この3本と並べて見劣りしない見た目・手触りを目指します。

## 2. リポジトリと配信

| 場所 | 中身 | 注意 |
|---|---|---|
| `lockdef/ai-games-lab`（**PRIVATE**、ローカル `/workspace/ai-games-lab`） | ゲーム本体・ナレッジ・記事・レポート | **AI Games Reporter と共用。** 触ってよいのは `games/`、`knowledge/`、`shared/`、ルート `README.md` と `index.html` の「ゲーム一覧」部分だけ。`reports/` と `articles/` は Reporter の担当。**`reports/2026-12-03/index.html` は絶対に触らない。** |
| `lockdef/ai-game-team`（ローカル `/workspace/ai-game-team`） | 5役チーム（Lead / Builder / Art Director / Sound & Video / Checker）の仕組み。このファイルもここ | 作業元は `/workspace/ai-games-lab-build/team/`。`sync-repo.sh` で repo フォルダへコピーしてから commit / push。**2026-12-07 時点で GitHub 上の表示は PUBLIC**（`gh repo view` で確認）。オーナーの認識は「private」なので、秘密情報は絶対に入れない。公開範囲をどうするかはオーナーに確認すること。 |
| `/workspace/ai-games-lab-build/` | 作業フォルダ（git ではない）。`NNN-status.md`、`NNN-friction.md`、プロンプト、ログ、動画、Opus パック | 動画・スクショなど重いものはここに置き、repo には入れない |

**配信:** Tailscale のみ（Funnel オフ）。`tailscale serve --bg /workspace/ai-games-lab` でリポジトリ直下を配信しています。
- 入口: オーナーのTailscale内URL（非公開。ローカルの設定を参照）。実際の URL は `team/local.env` の `TAILNET_URL`（gitignore 済み、repo には無い）か `tailscale serve status` で確認。
- 各ゲーム: `<TAILNET_URL>/games/<NNN-slug>/`
- box 自身からは自分の tailnet 名を curl できません（userspace モード）。これは障害ではありません。確認はオーナーの端末（Mac の Shell で `curl -sI`）か iPhone で行います。
- ホスト名は過去に変わったことがあります。毎回 `tailscale serve status` で URL を確かめてください。
- **この repo（lockdef/ai-game-team）は PUBLIC。Tailscale の URL・ホスト名・tailnet 名は絶対に書かない**（オーナー指示 2026-12-07）。`sync-repo.sh` が tailnet の URL（MagicDNS 名）を伏せ字にし、残っていればコピーを止めます。

### 既存のゲーム（`games/`）

| # | フォルダ | タイトル | 状態 |
|---|---|---|---|
| 001 | `001-neon-dodge` | Ink Dodge | 公開済み（記事 vol.1 の試遊→修正ループ） |
| 002 | `002-lantern-drift` | 灯籠ながし | 公開済み（3Dピクセルアート） |
| 003 | `003-kirie-breaker` | 切り絵くずし | 公開済み（記事 vol.2 の Juice Skills） |
| 004 | `004-depot-restore` | 搬送ライン復旧 | 公開済み（Blender モデル＋エンドフィールド風トゥーン）。旧ルール時代の `lumina-sfx/` が残る |
| 005 | `005-buzz-stroll` | ミルフィのバズさんぽ | 公開済み（Milfy 主役、モデルは非同梱）。`lumina-sfx/` が残る |
| 006 | `006-halo-tactics` | ハロー・タクティクス | 公開済み（Milfy）。`lumina-sfx/` が残る |
| 007 | `007-sky-carve` | ミルフィ・スカイカービング | 公開済み（v5 まで。PBR＋HDRI、Audio Studio の音） |
| 008 | `008-aizuri-angler` | 藍摺り夕釣り | 公開済み（記事 vol.3 の検証ハーネス）。シェーダー自己ループ r4 で停止。**オーナー確認待ちあり**（→ 8章） |
| 009 | `009-buriki-haitatsu` | ブリキの配達便 | **完成**（Opus r12 PASS、最終 commit `79f4c0d`）→ 7章 |

`lumina-sfx` は今は禁止（音は Audio Studio MCP）。004〜006 の作り直しは頼まれていません。

## 3. 毎日のパイプライン（手順）

手順の正本はスキル `devin-article-to-game-pipeline`（`/home/box/agent-data/workflows/devin-article-to-game-pipeline/SKILL.md`）です。ここでは要点だけ書きます。

0. **開始前（2分）:** `game-build-skill-retro` の `skill_gaps.py` で未解決の穴を1〜3個選ぶ。`<build>/NNN-status.md` と `NNN-friction.md`（テンプレは同スキルの `friction-log.template.md`）を作る。ステータスは節目ごとに JST 時刻つきで1行追記し、最後に `NEXT:` を書く。
1. **記事を読む:** その日の技術記事（`ai-games-lab/articles/`）から、ゲームに入れる手法を1つ決める。
2. **先に人の書いた資料を調べる:** ジャンルの核ループ、画風、書体と日本語の文言、音。URL を控え、README と `knowledge/` に出典として書く。
3. **フォルダ準備:** サブセット済みフォント＋`OFL.txt`、先に作った音（`sound/`）、新しく要る three.js アドオンを `shared/vendor/addons/` に入れておく（Devin はダウンロードできない。r170 に合わせる）。
4. **Devin CLI で実装:** `run-devin.sh <repo>/games/<slug> <build>/NNN-prompt.txt <build>/NNN-run.log swe-2-1-max`
   - モデルは **`swe-2-1-max`**。`devin models` で **Free** と表示されている間だけ使う（オーナーの Teams プランでは 12/8 以降も無料と確認済み。ただし毎回表示を確かめる）。
   - **`*-lightning` は有料なので絶対に使わない。** `run-devin.sh` は Free 以外と lightning を拒否する。
   - `run-devin.sh` は error 13 対策のプローブ（max→xhigh→high→medium）をして、実行後に開始・終了時刻とセッション規模を記録し、**セッションを `devin rm --force` で消す**（履歴を残さないルール）。
   - 2回目以降は差分だけの `NNN-prompt2.txt` を同じフォルダに流す。
   - nohup でバックグラウンド実行し、ログの `EXIT` 行を待つ。
5. **Devin が動いている間に:** Mac で音（Audio Studio MCP）、Krita でテクスチャ、参考写真の比較シート。
6. **自分で検証（evidence-qa-harness）:**
   - `games/<slug>/check.sh` を**3回連続**で通す（構文、ヘッドレス試遊、ハーネス）。
   - ハーネスは brief の各行を **built / missing / broken / 未確認** で判定し、証拠の JPEG を残す。
   - **性能予算:** draw calls **<120**（HIGH・LOW 両方）、三角形 **<300k**。
   - **Blender 素材 QA:** `blender/` の asset-qa ゲートが全素材 pass（009 で導入、EL4CTEO/blender-skills）。
7. **Opus 見た目レビューのループ（Mac）— 省略禁止:**
   - box で `009-look/pack.sh <N> [video-sheet.jpg]` がパック（スクショ、前回比較、コンタクトシート、perf.json、主要コード、画風ノート、前回レビュー、直し指示）を作る。**ルール6のチェック:** プロンプトが名指ししたファイルが1つでも欠けていれば exit 7 で止まる。
   - Mac の `~/ai-games-lab-work/009-look/review.sh <N>` で `claude -p --no-session-persistence --model opus --effort max` を読み取り専用で回す（Mac 側スクリプトの中身は box からは未確認。box 側の正本は `009-look/prompt.template.md`）。
   - 採点軸（1〜10）: **material / models / lighting / composition / environment / ui / mobile / perf / overall**。8 =「本物のブリキ玩具を卓上で撮った」と信じられて、手で美術監督した画面に見える。
   - 出力は `must_fix`（最大5、明らかな不具合だけ）と `should_fix`（最大4）。`must_fix` が空なら PASS。同じ問題には同じ key を使う。
   - **Art Director ルール6:** レビューの最初に「欠けている入力」を列挙する。サムネイルだけで判断した直しは **未確認** で、FAIL に数えない。
   - **止めどき:** must_fix も should_fix も空になるまで直して回す（オーナー指示）。
8. **音（game-audio-audio-studio-mcp）:** Mac の Audio Studio MCP（ローカル Stable Audio）で SE と BGM を両方作る。1ジョブ3テイク→波形と耳で選ぶ→`sound/`。クレジット「Powered by Stability AI」。**lumina-sfx は使わない。**
9. **プレイ動画（deterministic-gameplay-video）— 省略禁止:** `?record=30&bot=1&q=high` の固定ステップ録画を並列ヘッドレス Chrome でキャプチャ→ログした音の呼び出しからミックスダウン→H.264＋AAC→約59秒のカット→ffprobe とコンタクトシートで確認。iPhone で再生できる形式にする。
10. **ドキュメントと公開:** ゲーム README（手法・出典・結果・適用した桜井原則）、`knowledge/` ノート＋README の索引行、ルート README と index.html のゲーム一覧。name guard を通してから `publish.sh <repo> "<NNN> <title>: <what>" <パス…>`（pull --rebase、private-asset guard、指定パスだけ add）。
11. **納品（オーナーへ）:** プレイ URL、スクショ1〜2枚、動画、5行のまとめ、正直な注意点。iPhone で読む前提で短く。
12. **スキルのふりかえり（game-build-skill-retro）:** friction ログの各行を1つのスキルに振り分けて SKILL.md を直し、各スキルの `CHANGELOG.md` に1行書く。

### スキル一覧（`/home/box/agent-data/workflows/`）

| スキル | 役割 |
|---|---|
| `devin-article-to-game-pipeline` | 毎日の本線。記事→Devin→検証→公開→納品。`run-devin.sh`、`prompt-template.md`、`publish.sh`、`readme_sources.py`（README の節ごとの出典 URL 数を数える） |
| `game-build-skill-retro` | 作る前に穴を選び、作業中は friction ログ、作った後に SKILL.md を直す。`skill_gaps.py` |
| `art-style-research-to-threejs` | 画風を人の資料から調べてノートを書き、three.js で実装（トゥーン、輪郭、木版、PBR＋HDRI）。性能ティアつき |
| `de-ai-slop-look-review` | 公開前の見た目チェック。役割ごとの書体、日本語 UI 文言、禁止の見た目、コンタクトシート比較。`contact_sheet.py`、`subset_fonts.py`、Opus 用プロンプト |
| `evidence-qa-harness` | brief の各行を証拠で判定するヘッドレス Chrome ハーネス＋決定論ボット試遊＋`check.sh` |
| `game-audio-audio-studio-mcp` | Audio Studio MCP で SE と BGM。`mac-generate.sh`、`analyze.py`、`process_picks.py` |
| `deterministic-gameplay-video` | 決定論録画→並列キャプチャ→音の再構築→iPhone 向け MP4 |
| `krita-kritapilot-textures` | ヘッドレス Krita＋kritapilot で CC0 スキャンからテクスチャ→KTX2 |
| `racing-game-feel` | レース系の手触り（ドリフト、ブースト、ゴースト、コース脇） |
| `vrm-avatar-threejs-private-assets` | VRM アバターを three.js で使い、ライセンス制限のあるデータを git と公開に出さない。`private-asset-guard.sh` |
| sakurai-skill（外部: github.com/kociden/sakurai-skill） | 桜井政博氏のゲームデザイン原則。毎回適用し、使った原則を README に列挙する。適用例: `knowledge/design/sakurai-principles-applied.md` |

チーム用の下書き（未登録）: `team/skills-draft/team-{lead,builder,art-director,sound-video,checker}/SKILL.md` と `team/skills-draft/art-style-research-to-threejs/shader-section.md`。

## 4. オーナーの常設ルール（全部守る）

1. **まず人が書いた方法を調べ、出典を書く。** Google、GitHub、公式ドキュメント、開発者記事、必要なら YouTube / Bilibili。AI の思いつきで決めない。
2. **AI っぽい見た目にしない。**
   - 汎用フォント（Oxanium / Russo One / Noto の多用など）は使わない。ゲームごとにロゴ・数字・和文見出し・本文の書体を選ぶ。
   - 虹色・ネオンの多色グラデーションやグローは禁止。
   - **日本語 UI の文言は、本物の日本のゲームのように書く**（翻訳調にしない）。
3. **見た目の判断は Opus が主導**し、**常に effort max**。費用はサブスクなので**ドル額は報告しない。時間で報告する。**
4. **非対話の `-p` 実行はすべて履歴を残さない:** `claude -p --no-session-persistence`。Devin は `run-devin.sh` が実行後にセッションを消す。
5. **3D 素材は無料（CC0 / CC-BY はクレジットとライセンスを記録）か自作だけ。絶対に買わない。** 有料素材の方が良ければ仮置きで作り、あとで「名前・URL・価格・理由」をつけて提案する。
6. **Opus 見た目レビューとプレイ動画は省略しない。** 既知の問題がなくなるまで直してから「完成」と言う。
7. **sakurai-skill（github.com/kociden/sakurai-skill）の原則を毎回適用し、使った原則を列挙する。**
8. **名前とパスのプライバシー:** オーナーの本名（漢字・ローマ字）や macOS のホームの絶対パス（ユーザー名入り）を、repo やその中のファイル（メモリ、プロンプト、ログ、レポート）に書かない。「lockdef」か「オーナー」、パスは `$HOME` か `~`。**commit 前に name guard を必ず実行**（→ 6章）。
9. **Milfy（VN3 ライセンスのアバター）は絶対に commit しない。** 実行時に `/private-assets/` から読むだけ。クレジットは **©有坂みと**。
10. **PC-5070Ti は使わない。** オーナーのマシンでゲームを勝手に開かない。
11. **GPU 機は Mac（MacBook Pro）。作業は `~/ai-games-lab-work` の中だけ。** machineId は `team/team.json` の `mac_machine_id`。Mac の Shell 呼び出しは毎回承認が要るので、まとめて1回にする。
12. **オーナーは iPhone で読む。返事は短く、自然な日本語で。**
13. **「しゃない○○」（社＋内＋名詞）という言い方は使わない。** ゲーム・README・レポート・コミットメッセージのどこでも。「社＋内」を外すか、チーム内・非公開に言い換える。禁止語リストは `/home/box/agent-data/wording-guard.txt`（sync-repo.sh と pre-commit / commit-msg フックが弾く）。

承認が要るもの（`team/parts/part2.md` の ASK ME FIRST）: 新しいインストール、公開リリースや新規・公開リポジトリ、オーナー以外へのメッセージ、build フォルダ外のファイル削除、有料サービスや Devin 有料モデル、ルーティンの作成・変更、週次改善案の反映。

## 5. ルーティン

ルーティンの設定そのものは box のファイルからは読めないので、時刻は `team/memory.md`、`team/parts/part3.md`、ステータスログから確認したものです。

- **毎朝の制作（devin ルーティン）: 毎日 9:19 JST ごろ開始。** 3章のパイプラインを1周します（009 は 09:23 開始）。今は orchestrator（`team/run.sh`）を通さず、スキル手順で直接回しています。
- **週次レビュー: 毎週日曜 21:00 JST**（初回 2026-12-06）。Lead が `kpi.jsonl`（直し依頼の件数と担当）、その週の `checker-r*.json`、friction ログを見て、いちばん直し依頼の多い担当のプロンプトかスキルに**改善案を1つだけ**出します（`team/weekly/YYYY-MM-DD-proposal.md`、差分つき）。**承認されるまで反映しない。** 反映したら `team/prompts/CHANGELOG.md` と `memory.md` に1行。ルーティンはもうあるので「作りますか」と聞かない。

## 6. 運用の落とし穴

- **実行は約50分ごとに途切れる。** 長い作業（Devin、check.sh×3、録画、Opus）は `nohup` で切り離し、`NNN-status.md` を再開ログにする。再開時はステータスの最後の行、Devin ログの `EXIT`、プロセスを見て続きから。**最初からやり直さない。**
- **Devin「Permission denied … error number 13」:** Free 表示なのにサーバー側で断られることがある（断続的）。再試行する。`run-devin.sh` がプローブとフォールバックをする。何も変えずに終わった run（009 の run2）はプロンプトを短くして再実行（prompt2b で 39 分で完了）。
- **ハーネスのフレーク:** 離した直後に固定 180ms で1回だけ測ると、重い box で遅れて落ちる（009 の R05/R10）。**40ms×25 回のポーリング**に直した。
- **`check.sh` は CSS グラデーションを禁止**している。帯などは疑似要素で描く。
- **`team/memory.md` は30行以内**（今は15行）。Lead が毎回読む。古いものは週次でスキルへ移す。
- **`sync-repo.sh` が何も言わずに終わることがある。** 終わったら `git -C /workspace/ai-game-team status` を見て、手で commit / push する。なお `sync-repo.sh` は repo 側を作業元で丸ごと置き換える（`.git` と `README.md` 以外）。
- **name guard:** パターンは repo の外 `/home/box/agent-data/name-guard.txt`。commit 前に
  `rg -n -i -F -f /home/box/agent-data/name-guard.txt <repoのパス> --glob '!.git'` が**何も出さない**ことを確認する。
- **Mac のシェルは zsh。** 一致しないグロブはエラーで止まるので、Mac のワンライナーでは `find` を使う。入力はヒアドキュメントで1回の Shell 呼び出しにまとめると承認が2回で済む。
- **Audio Studio MCP の出力は .wav**（以前は .flac）。補助スクリプトは両方対応済み。
- **録画:** dry / pre-roll フレームで `film:false` を返すと record.mjs が永遠に進まない（009 で修正済み）。
- **box は自分の tailnet 名を引けない**（上記）。

## 7. 現状（2026-12-07 時点）

### 009 ブリキの配達便 — 完成
- 記事 vol.4（blender-skills）の素材 QA ゲートを適用。昭和のブリキ玩具トラックをぜんまいで走らせる3D配達ゲーム（約2分）。
- **Opus r12 PASS**（2026-12-06 23:19 JST、268 秒）: 全軸 8、perf 10、**overall 8**。must_fix・should_fix ともに空 → 停止。
- **最終 commit `79f4c0d`**（ai-games-lab）。性能 HIGH 103 calls / 約66k tris、LOW 56 calls / 約41k tris。check.sh×3 合格、ハーネス built 15 / missing 0 / broken 0 / 未確認 1。
- 動画: `/workspace/ai-games-lab-build/009-video/buriki-haitatsu-play.mp4`（58.995 秒、1280x720、H.264＋AAC、約14MB）。フル版 `009-full.mp4`、コンタクトシート `buriki-haitatsu-play-sheet.jpg`。最終スクショ `009-deliver/final/`。
- 経過: r0 FAIL 5 → r1 FAIL 6 → r2 FAIL 7 → r3〜r4 PASS 7 → r5 PASS 8 → r7 FAIL 8（落下が机を突き抜け）→ r8〜r12 PASS 8。全記録は `009-status.md`、各回のレビューは `009-look/r<N>/review.md`。
- 適用した桜井原則（README「桜井政博の原則」節）: リスクと報酬（ギリギリ巻き、連続ボーナス）、HUD の「あと N」、短いヒットストップ、ためて離す緊張と解放、出来事に合わせた揺れ、端でのヒヤッ！停止、R / Enter で即リトライ。

### チーム AI（`team/`）
- 5役（Lead / Builder / Art Director / Sound & Video / Checker）のプロンプトは `team/prompts/`。変更履歴は `prompts/CHANGELOG.md`（最新: Art Director ルール6、オーナー承認、pushed `fd29c94`）。
- `run.sh start|resume|approve|status`（`orchestrator.py`）。戻り値 0=完了、10=Mac/Opus 待ち、20=承認待ち。008 v1〜v3 で試運転済み（`team/runs/`）。
- シェーダー自己ループ `team/shader-loop/loop.py`（008 で r4 停止。水面7・ベンチ比7、他は8）。結果と3案は `team/compare.md`。
- KPI: Lead は、オーナーの直し依頼1件ごとに `kpi.jsonl` に1行 `{date, game, quote, agent, fixed?}` を書く決まり。**現在 `kpi.jsonl` は空（0行）。**

## 8. 未完了とこの先

| 項目 | 状態（ファイルで確認） |
|---|---|
| **008 水面の波線（water-line-weight）の直し方** | オーナーの選択待ち。`team/compare.md` 末尾の3案: ①Opus r4 の修正をそのまま（draw call 増なし、1ラウンド）②Krita で手描き波線アトラス（半日）③近景の波頭だけ先細りリボンメッシュ（+1〜2 calls）。前回聞いたが返事がなかったので、オーナーが触れるまで聞き直さない。 |
| **iPhone で URL が開けるか** | 未確認。`START-HERE-FIRST.md` に依頼文あり。 |
| **008 のはい／いいえ3問** | 未回答。①夕方→夜の水面と空の変わり方はきれいか ②本アタリの音がはっきり聞こえるか ③魚が掛かったときのカメラの揺れが分かるか。答えで未確認項目を閉じる。 |
| **team-* スキル下書きの登録** | 未完了。`team/skills-draft/` の5本＋`shader-section.md` をスキルとして保存する。 |
| **009 のスキルふりかえり** | **未完了。** `009-friction.md` に14行あるが、どのスキルの `CHANGELOG.md` にも 009 の行がない（全部 2026-12-05 の初版のみ）。主な振り分け先: pipeline（アドオンの事前 vendor、UV アトラス指示、error 13 プローブ、readme_sources.py）、art-style（素材の質感チェック、背景は「場所」に、blender-skills 手順）、audio（ラチェット音は onset で切る、共有の重みキャッシュ、zsh のグロブ）、harness（レビュー画像の縮小、ポーリング）。 |
| **devin ルーティンを `team/run.sh` に移す** | 未着手。run.sh が安定してから。ルーティン変更はオーナー承認が要る。 |
| **kpi.jsonl を始める** | 未着手（0行）。次のオーナーの直し依頼から1件1行。 |
| その他（`START-HERE-FIRST.md` の7日間プラン） | 12/9: `devin models` で swe-2-1-max が Free か確認、v3 のスマホ結果画面（390x844）を撮り直し。12/10: 音の耳チェック（30秒の試聴 MP3 で OK / NG）。12/11: Checker の誤検知修正。12/12: 波線の修正（選ばれた案で1ラウンド）。 |

## 9. 新しい担当の始め方（チェックリスト）

1. このファイル、`team/memory.md`、`team/START-HERE-FIRST.md` を読む。
2. 最新の `NNN-status.md` の最後の行を読み、途中の作業があればそこから再開する（最初からやり直さない）。
3. `devin models` で `swe-2-1-max` が **Free** か確認。lightning は使わない。
4. Mac（GPU 機）がオンラインか確認。オフラインなら音と Opus を「未確認」にして先に進め、戻ったらやり直す。
5. `gh auth status` で lockdef の repo に push できるか、`tailscale serve status` で配信が生きているか確認。
6. スキル一覧（3章）を開き、今日の作業に合うものを読んでから動く。sakurai-skill も。
7. commit 前は毎回 name guard。秘密情報・トークン・パスワードは書かない。
8. オーナーへの返事は iPhone 向けに短い自然な日本語で。時刻は JST、費用はドルではなく時間で。
