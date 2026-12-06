# Grok Bot ルーティン（保存されている指示の写し）

本体は Grok Bot アプリの中に保存されていて、このファイルは 2026-12-07 時点の写しです（伏せ字あり）。最新の指示は AI Game Creator から `UpdateRoutine get` で取り出します。

| id | 名前 | いつ動くか |
|---|---|---|
| `devin` | 毎朝 記事からDevinでゲーム制作 | 毎日 9:30 JST ごろ（前後15分。CRON_TZ=Asia/Tokyo 30 9 * * *） → [devin.md](devin.md) |
| `automation-1796465170520` | 週次 ゲーム制作チームの改善レビュー | 毎週日曜 21:00 JST ごろ（前後15分。CRON_TZ=Asia/Tokyo 0 21 * * 0） → [weekly.md](weekly.md) |

伏せ字: Mac の machineId は `<MAC_MACHINE_ID>`（ローカル設定）、Tailscale のホスト名は `<TAILNET_URL>`（`team/local.env`）。
