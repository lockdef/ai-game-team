I couldn't write `look-review.md` because write permission was refused, so nothing was saved. The full review is below for you to save.

# 008 藍摺り夕釣り — look review r2 (aizuri-e)

**Images opened:** contact.jpg, desktop-title.jpg, desktop-fight.jpg, desktop-dusk.jpg and mobile-title.jpg. There is no title.jpg or play.jpg, so desktop-title and desktop-fight stand in for them. I only saw desktop-result, mobile-result and desktop-waiting as thumbnails in contact.jpg. main.js and the font files aren't in the folder, so I judged fixes 2, 4, 7 and 8 from the screenshots alone.

## BRIEF (same as last round)

### Fonts (3 families)
| Role | Face | Reason | Source |
|---|---|---|---|
| Display (title box, cue, catch call, seals) | Yuji Syuku | Brush lettering that looks hand-cut. Large text only, on screen briefly. | https://fonts.google.com/specimen/Yuji+Syuku |
| HUD numbers | Zen Antique | Old-style Mincho numerals, not a digital-clock look | https://fonts.google.com/specimen/Zen+Antique |
| JP heading | Shippori Mincho B1 800 | Mincho is the typeface family of printed matter. Readable from 12px to 44px on paper. | https://fonts.google.com/specimen/Shippori+Mincho+B1 |
| JP body | Shippori Mincho B1 500 at 14px or larger, otherwise 800 | Same family as the heading, so the count stays at 3; fonts split by role | https://game-matching.jp/g-job-agent/news_articles/229 |

- **Smallest text:** 12px, Shippori weight 800. Used for 時刻/釣果, ゆるみ/適正/危険, 力, the result stat labels and the mobile aim hint. Readable at 1280×720 in desktop-fight.
- **Rule:** weight 500 needs 14px or larger.

### Palette (6)
| Name | Hex | Note |
|---|---|---|
| sumi (ink black) | `#1e1f26` | |
| deep indigo | `#1d3557` | |
| ai (indigo) | `#2f5d8a` | |
| asagi (pale blue) | `#8fb3c9` | |
| paper | `#efe6d2` | |
| beni (red) | `#b8322a` | 5% of the frame or less |

### Banned looks
1. Rainbow or neon gradients, glow, bloom, CSS gradient fills, or gradient text.
2. Solid offset drop shadows on buttons or panels.
3. "Sticker" text: paper fill, a thick outline and a 3D drop shadow.
4. Stepped cel shading, or smooth CG gradients on objects or sky bands. Bands should be narrow with ragged edges.
5. Opaque panels covering the print on the title screen, English UI labels, or one font for everything.

### JP copy
| Where | Copy | Real game for the pattern |
|---|---|---|
| Title | 藍摺り夕釣り ／ 湾内夕景 ／ はじめる・あそびかた | Pokémon Red/Green: 「さいしょから はじめる」 |
| HUD | 時刻 16:30 ／ 釣果 3尾 ／ 時合 ／ 音 | Monster Hunter series quest clock: short, no sentences |
| Catch card | アジを釣りあげた！ 26.4cm | Animal Crossing (どうぶつの森) series: 「(fish)を釣りあげた！」 |
| Result | 本日の釣果 ／ 点数・尾数・最大・最高点 ／ ツ抜け ／ ボウズ ／ もう一度 | Monster Hunter series reward screen 「基本報酬」: nouns only |
| Callouts | アタリ！／掛かった！／空アワセ／バラシ／糸切れ／巻け！／このまま | No game cited. These are real angler terms, and I won't invent a game source. |
| Aim hint | A・D 向き　SPACE長押し 投げる | No game cited. Key plus verb, no particles. |

## REVIEW (changes since previous-review.md) — **FAIL**

Three routed fixes (7, 8, 10) were not done and fix 2 is only half done.

| # | Fix routed last round | Status |
|---|---|---|
| 1 | Title menu as a small strip; drop the catchcopy and 16:30〜19:00 | **Done.** The strip is about 337×102px and the boat shows. The time moved into あそびかた. |
| 2 | Cue without the sticker look; re-subset Yuji Syuku | **Half done.** The colour and the beni offset are in. 掛 and ！ still look heavier and in a different face from かった, so they are probably still missing from the font. |
| 3 | No offset shadows; `:active` moves 1px | **Done** |
| 4 | Rod as a single ink stroke | **Done.** The rod is a thin sumi line. |
| 5 | Dark band at the top of the sky, 8–10% of the height | **Done** in code (0.70/0.86). **Side effect:** the edge is now a wide, soft gradient (about 70px on mobile-title) that reads as CG. |
| 6 | Sharp haze bands | **Done.** The paper bands behind Fuji are sharp. |
| 7 | Dark wedges | **Not done.** Still at about (380,395) and (610,505) on desktop, and (60,455) and (260,555) on mobile. |
| 8 | Fuji with concave sides | **Not done.** It is still a straight cone. |
| 9 | 湾内夕景 written vertically | **Done.** The mobile box is 40px rather than 46px, which is acceptable. |
| 10 | Mobile result text sizes; aim-hint wording | **Not done.** List rows are 13px at weight 400/500, stat labels are 12px, and the hint still reads 「A/Dで向き SPACE長押しで投げる」. |

**Regressions:** none apart from the soft band edge in #5. The UI has no glow or gradients, and beni stays under 5% of the frame even at dusk.

### Fixes
1. **title / fight / dusk / mobile-title**
   - **Problem:** The wedges have no outline and look like a geometry error.
   - **Change:** In main.js, give the fish-shadow meshes a flat `#1d3557` material and `addOutline(mesh, 1.0)`, and set `visible=false` on the title screen. If they aren't fish shadows, delete them.
   - **Ref:** MDPI ukiyo-e paper (https://www.mdpi.com/2413-4155/2/2/32).
2. **mobile-result and aim hint**
   - **Problem:** The 13px rows lose their thin strokes, and the hint reads like a translated sentence.
   - **Change:**
     - In style.css's `@media` block, set `.catch-list li` to `font-size:14px; font-weight:800`.
     - In style.css's base rule, set `.result-stats span` to 13px.
     - In index.html, change `#aimHelp` to 「A・D 向き　SPACE長押し 投げる」.
   - **Ref:** CEDEC2022 CyberConnect2 talk on checking minimum text size on real devices (https://gamemakers.jp/article/2022_08_26_15553/).
3. **desktop-fight**
   - **Problem:** 掛 and ！ fall back to another font.
   - **Change:** Re-subset fonts/YujiSyuku-Regular.woff2 to include every string used by `#cue`, `#notice`, `#catchCall`, `.daisen`, `.fukudai`, `.hanko` and `.nofish`, including the ones set from main.js. To verify, `document.fonts.check('52px "Yuji Syuku"', '掛！')` should return true.
   - **Ref:** G-JOB on one display face per role (https://game-matching.jp/g-job-agent/news_articles/229).
4. **title / dusk**
   - **Problem:** Fuji is a straight cone.
   - **Change:** In main.js, make Fuji's sides concave: about 38° over the top 25% of the height, easing to about 15° at the base. Keep the snowcap at about 20% of the height in `#efe6d2`.
   - **Ref:** Hokusai, The Great Wave off Kanagawa (神奈川沖浪裏), Fuji's outline.
5. **mobile-title / desktop-title**
   - **Problem:** The dark band at the top of the sky now fades out over a wide, soft gradient.
   - **Change:** In print-shader.js `SKY_FRAG` `topBand`, change `smoothstep(0.70+rag*0.9, 0.86+rag*0.9, ys)` to `smoothstep(0.765+rag*0.9, 0.795+rag*0.9, ys)`. The band covers about the same area, but its edge becomes hard and ragged.
   - **Ref:** JAANUS, ichimonji-bokashi (https://projects.mcah.columbia.edu/jaanus/record/ichimonjibokashi); method note: 「帯の幅は狭く、縁にむらを」.

**Not routed, watch next round:** a soft grey band along the water horizon, at y≈155–190 in desktop-title, comes from the water shader's `horizon` term and reads a little like fog.