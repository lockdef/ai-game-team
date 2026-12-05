~/.claude/CLAUDE.mdをロードしました。

I couldn't write `look-review.md`: the write was denied, and the v2 folder is outside the allowed directory. The full review is printed below.

# 008 藍摺り夕釣り — look review r2 (aizuri-e)

**Images opened:** contact.jpg, desktop-title.jpg, desktop-fight.jpg, desktop-dusk.jpg, mobile-title.jpg. There is no title.jpg or play.jpg, so desktop-title and desktop-fight stand in for them. I saw desktop-waiting, desktop-result and mobile-result only as thumbnails in contact.jpg.

**Code read:** index.html, style.css, print-shader.js. main.js and fonts/ are not in the folder.

## BRIEF (unchanged from r1)

| Role | Face | Reason | Source |
|---|---|---|---|
| Display | Yuji Syuku | Brush lettering that looks hand-cut, like a print's title box; large, brief text only | https://fonts.google.com/specimen/Yuji+Syuku |
| HUD numbers | Zen Antique | Old-style Mincho numerals, not a digital-clock look | https://fonts.google.com/specimen/Zen+Antique |
| JP heading | Shippori Mincho B1 800 | Mincho is the typeface of printed matter | https://fonts.google.com/specimen/Shippori+Mincho+B1 |
| JP body | Shippori Mincho B1 500 at ≥14px, otherwise 800 | Same family keeps it to 3 fonts, split by role | https://game-matching.jp/g-job-agent/news_articles/229 |

**Smallest text:** 12px at weight 800 (HUD labels 時刻/釣果, tension labels, 力, stat labels). It reads fine at 1280×720. The one violation is the mobile-result list: 13px at weight 500 (fix 5).

**Palette:** `#1e1f26` sumi, `#1d3557`, `#2f5d8a`, `#8fb3c9`, `#efe6d2` paper, `#b8322a` beni (5% of the frame or less).

**Banned looks:**
1. Gradients, neon, glow or bloom, including gradient text.
2. Offset drop shadows.
3. Sticker text.
4. Cel steps, or CG gradients and fog.
5. Opaque panels over the print, English UI labels, or one font for everything.

**JP copy:**

| Where | Copy | Pattern from |
|---|---|---|
| Title | はじめる／あそびかた | Pokémon Red/Green: さいしょから はじめる |
| HUD | 16:30／釣果 3尾／時合 | Monster Hunter quest clock |
| Callouts | アタリ！掛かった！バラシ／糸切れ／巻け！ | Real angler slang; no game cited |
| Catch | アジを釣りあげた！ | Animal Crossing catch message |
| Result | 本日の釣果／点数・尾数・最大／ボウズ／もう一度 | Monster Hunter reward screen, nouns only |

## REVIEW (delta) — **FAIL**

3 of the 10 r1 fixes are done, 7 are not, and nothing regressed.

| # | Fix | Status |
|---|---|---|
| 1 | Title menu as a small strip | **Done.** The menu is a 340px strip and the catchcopy is gone. |
| 2 | Cue text | **Done.** It is sumi with a 2/1px beni offset, and 掛 now looks consistent. I couldn't check the font subset because fonts/ is missing. |
| 3 | Offset shadows | **Done.** Shadows are `none`. |
| 4 | Rod | **Not done.** It is still a white cylinder. |
| 5 | Top sky band | **Not done.** The code still has `0.775`/`0.905`, and the band is about 3% of the height. |
| 6 | Haze | **Not done.** Softness is still 0.015–0.017 and `kasumiPaper` is still 0.66. |
| 7 | Dark wedges | **Not done.** Still visible at (440,395) and (610,505). |
| 8 | Fuji cone | **Not done**, and deferred to next round to stay within 5 fixes. |
| 9 | `.fukudai` | **Not done.** There is no `writing-mode`, so it still reads 内景／湾夕. |
| 10 | Mobile text sizes | **Not done.** Rows are still 13px at 500, stat labels 12px, and the `#aimHelp` copy is unchanged. |

### Fixes

1. **desktop-title / mobile-title**
   - **Problem:** The subtitle box reads 内景／湾夕 top to bottom.
   - **Change (style.css `.fukudai`):** add `writing-mode: vertical-rl`. Desktop: 46×78px box, 19px text. Mobile: 40×66px box, 16px text.
   - **Change (index.html):** use 「湾内夕景」 with no `<br>`.
   - **Moves toward:** Hiroshige's vertical subtitle box beside the title (https://www.artchive.com/artwork/26-the-armour-hanging-pine-at-hakkeizaka-bluff-hiroshige-1857/).

2. **desktop-title / desktop-dusk**
   - **Problem:** The top band looks like a letterbox bar, and the haze reads as CG fog.
   - **Change (print-shader.js `SKY_FRAG`):** set `topBand` to `smoothstep(0.70+rag*0.9, 0.86+rag*0.9, ys)`, all three `cloudBand` softness values to `0.005`, and `kasumiPaper` to `* 0.9`.
   - **Moves toward:** ichimonji-bokashi (JAANUS, https://projects.mcah.columbia.edu/jaanus/record/ichimonjibokashi) and Hiroshige blue (https://www.ukiyoe-ota-muse.jp/hiroshigeblue-eng/).

3. **title / fight / dusk**
   - **Problem:** The rod reads as a white CG cylinder.
   - **Change (main.js rod):** flat `#1e1f26` with no bokashi, tapering from 4px to 1.5px. No outline hull, because the rod is itself the line.
   - **Moves toward:** Hokusai, 千絵の海 (A Thousand Pictures of the Sea), where rods are single ink strokes.

4. **title / fight / dusk / mobile-title**
   - **Problem:** Two dark wedges with no outline.
   - **Change (main.js):** if they are fish shadows, make them flat `#1d3557`, add `addOutline(mesh, 1.0)`, and hide them on the title screen. Otherwise delete them.
   - **Moves toward:** the MDPI ukiyo-e paper, where the outline carries the form (https://www.mdpi.com/2413-4155/2/2/32).

5. **mobile-result (contact) / desktop-waiting**
   - **Problem:** The 13px weight-500 list rows lose their thin strokes, and the aim hint uses particles.
   - **Change (style.css mobile query):** `.catch-list li` to 14px at weight 800, and `.result-stats span` to 13px.
   - **Change (`#aimHelp` text):** 「A・D 向き　SPACE長押し 投げる」.
   - **Moves toward:** the CEDEC2022 CyberConnect2 talk on checking minimum text size on real devices (https://gamemakers.jp/article/2022_08_26_15553/).