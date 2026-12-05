# パート3　グラフとループ設計（下書き）

## 図（Mermaid）
このコードを mermaid.live に貼り付けると図を確認できます。

```mermaid
flowchart TD
  Start --> TeamMemory
  TeamMemory --> Lead
  Lead -->|plan and gaps| Plan
  Plan -->|style and refs| ArtBrief
  Plan -->|build prompt| Builder
  ArtBrief -->|fonts and palette| Builder
  Builder -->|run| CheckSh
  CheckSh -->|fail| Builder
  CheckSh -->|pass| FanOut
  FanOut -->|sound spec| SoundVideo
  FanOut -->|contact sheets| ArtReview
  SoundVideo -->|sound and video| Join
  ArtReview -->|look review| Join
  Join -->|all outputs| Checker
  Checker -->|fail round 1 or 2| Rework
  Rework -->|fix lines| Builder
  Rework -->|fix lines| SoundVideo
  Checker -->|round 2 fail or repeat| Escalate
  Escalate -->|open issues| Owner
  Checker -->|pass| Publish
  Publish -->|report draft| Report
  Report -->|URL video scores changelog| Owner
  Owner -->|fix requests| KpiLog
  KpiLog --> Retro
  Retro -->|skill edits| TeamMemory
  KpiLog -->|every Sunday| Weekly
  Weekly -->|one proposal| Approve
  Approve -->|yes| UpdateSkill
  Approve -->|no| TeamMemory
  UpdateSkill --> TeamMemory
```
ノード名は英字だけ、引用符・括弧なし。

## 矢印テキスト版
Start → チームメモ → Lead → 計画
計画 → (並列) Art Director方針 ／ Builder
Art Director方針 →(書体・配色)→ Builder
Builder → check.sh：落ちたら Builder に戻す（Builder自身の回数内）
check.sh 合格 → (並列) Sound & Video ／ Art Directorレビュー → 合流 → Checker
Checker：
- 合格 → commit・tailnet公開 → Lead報告 → あなた
- 不合格（1回目・2回目） → 直し行を該当担当へ → もう一度 Checker
- 2回目でも不合格／同じ指摘が2回 → あなたに上げる
あなた → 直し依頼 → KPI記録 → スキルの振り返り → チームメモ
毎週日曜 → 週次レビュー → 改善案1つ → あなたが承認 → プロンプト／スキル更新 → チームメモ

## if/then（Lead）
- 進捗ログに済みの工程がある → NEXTから再開
- 計画ができた → Art Director方針 と Builder を同時に開始（Builderは書体・配色の行だけ待つ）
- check.sh 合格 → Sound & Video と Art Directorレビューを同時に
- 両方そろった → Checker
- Checker FAIL かつ round<2 → 直し行だけ渡して round+1
- round=2 で FAIL、または repeat → 止めてあなたへ
- Mac オフライン → 音・レビューを未確認にして先に出し、戻ったらやり直す
- 全部 PASS → commit・公開・報告

## 品質ループ
- 回数：Checker の差し戻しは最大2回（ChatDev cycleNum 2、CrewAI guardrail_max_retries の考え方）。
- 同じ指摘が同じ証拠で2回続いたら、その場で上げる（OpenHands Stuck Detector）。
- 記録：`<build>/NNN/checker-r1.json`, `checker-r2.json`。報告には最後の点数を載せる。

## 週次の改善ループ
- いつ：毎週日曜 21:00（日本時間）。Lead（Grok Bot）が実行。※ルーティン作成は承認が要る
- 見るもの：`kpi.jsonl`（直し依頼の件数・担当別）、その週の checker-r*.json、friction ログ。
- 出すもの：いちばん直し依頼が多かった担当1つ、そのプロンプトかスキルの直し1つ（変更の差分つき）。
- 承認されるまで反映しない。反映したら CHANGELOG とチームメモに1行。

## チームメモ（team/memory.md）
- 30行以内。毎回の実行前に Lead が読む。
- 中身：あなたの好み（書体・文言・色・音）、決まりごと（無料モデル、非公開、Milfyの扱い）、最近の直し依頼の上位3つ、今週の改善案と状態、Mac・Devinの状態。
- 古いものは週次レビューで消すか、スキルへ移す。
