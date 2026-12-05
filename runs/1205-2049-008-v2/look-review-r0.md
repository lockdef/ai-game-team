~/.claude/CLAUDE.mdをロードしました。

I wasn't allowed to write `look-review.md`, so it does not exist yet. The full review is printed below; you can save it there or grant write access and I'll write it.

# 008 藍摺り夕釣り — look review (aizuri-e)

**Images opened:** contact.jpg, desktop-title.jpg, desktop-fight.jpg, desktop-dusk.jpg and mobile-title.jpg. The folder has no title.jpg or play.jpg, so desktop-title and desktop-fight stand in as the full-size shots. I only saw desktop-result, mobile-result and desktop-waiting as thumbnails in contact.jpg.

## BRIEF

### Fonts (3 families)
| Role | Face | Reason | Source |
|---|---|---|---|
| Display (vertical title box, pop-up callouts, catch call, seals) | Yuji Syuku | Brush lettering that looks hand-cut, like a print's title box. Use it only for large text that is on screen briefly. | https://fonts.google.com/specimen/Yuji+Syuku |
| HUD numbers | Zen Antique | Old-style Mincho numerals that match the print, not a digital-clock look | https://fonts.google.com/specimen/Zen+Antique |
| JP heading | Shippori Mincho B1 800 | Mincho is the typeface family of printed matter. Weight 800 holds up from 12px to 44px on the paper colour. | https://fonts.google.com/specimen/Shippori+Mincho+B1 |
| JP body | Shippori Mincho B1 500 (14px or larger), otherwise 800 | Same family as the heading, so the count stays at 3. Split by role as G-JOB describes. | https://game-matching.jp/g-job-agent/news_articles/229 |

**Smallest text now:** 12px, Shippori weight 800. This covers the HUD labels 時刻 and 釣果, the tension labels ゆるみ/適正/危険, 力, and the result stat labels. It is readable at 1280×720 in desktop-fight.
- **Rule:** 12px is allowed only at weight 800; weight 500 needs at least 14px.

### Palette (6)
| Name | Hex | Note |
|---|---|---|
| sumi (ink black) | `#1e1f26` | |
| deep indigo | `#1d3557` | |
| ai (indigo) | `#2f5d8a` | |
| asagi (pale blue) | `#8fb3c9` | |
| paper | `#efe6d2` | |
| beni (red) | `#b8322a` | 5% of the frame or less |

Ochre `#c8a464` is dropped.

### Banned looks
1. Rainbow or neon gradients, glow, bloom, CSS gradient fills, or gradient text.
2. Solid offset drop shadows on buttons or panels (a trendy web-UI look).
3. "Sticker" text: paper fill, a thick outline and a coloured drop shadow that makes it look 3D.
4. Stepped cel shading or smooth CG gradients on objects. The MDPI paper says colour is rough and the outline carries the form.
5. Opaque panels covering the print on the title screen, English UI labels, or one font for everything (Oxanium, Noto, Inter).

### JP copy
| Where | Copy | Pattern | Real game |
|---|---|---|---|
| Title | 藍摺り夕釣り ／ 湾内夕景 ／ はじめる・あそびかた (no catchcopy) | Logo plus short hiragana verbs | Pokémon Red/Green: つづきから はじめる / さいしょから はじめる |
| HUD | 16:30 ／ 釣果 3尾 ／ 時合 ／ 音 | Clock with no label; count plus counter word | Monster Hunter series quest clock (icon, no label) |
| HUD callouts | アタリ！／掛かった！／空アワセ／バラシ／糸切れ／巻け！／このまま | Real angler slang, 2–5 characters | Real-world fishing slang; no game cited |
| Catch card | アジを釣りあげた！ 26.4cm | (魚名)を釣りあげた！ | Animal Crossing (どうぶつの森) series catch message |
| Result | 本日の釣果／見習い／点数・尾数・最大・最高点／ツ抜け／ボウズ／もう一度 | Noun-only stat labels | Monster Hunter series reward screen 「基本報酬」 |
| Aim hint | A・D 向き　SPACE長押し 投げる | Key plus verb, no particles | Common key-guide style; no single game cited |

## REVIEW — **FAIL**

It is close: the palette, fonts, water lines, the framed HUD boxes and the foreground pine are right. The main failures are fixes 1–3.

1. **desktop-title / mobile-title**
   - **Problem:** The menu is a 516×188px opaque paper panel that covers the boat. It also carries a catchcopy line and an unexplained 「16:30〜19:00」. The method note asks for a small strip.
   - **Change:** In index.html, delete `.catchcopy` and the `16:30〜19:00` `.smallnote`. Move the time into the how-to-play screen as 「釣り時間 16:30〜19:00」. In style.css, set `.title-menu` width to `min(340px, calc(100vw - 36px))` and padding to `8px 10px`.
   - **Ref:** Hiroshige, One Hundred Famous Views of Edo, where text sits only in the title boxes (https://www.artchive.com/artwork/26-the-armour-hanging-pine-at-hakkeizaka-bluff-hiroshige-1857/).
2. **desktop-fight**
   - **Problem:** 「掛かった！」 is sticker text. The kanji 掛 also looks heavier than かった, so it is probably missing from the Yuji Syuku subset and falling back to another font.
   - **Change:** In style.css `.cue`, set color `#1e1f26`, stroke `0`, and `text-shadow: 2px 1px 0 #b8322a`. Re-subset YujiSyuku-Regular.woff2 to include every string used by `#cue`, `#catchCall`, `.daisen`, `.hanko` and `.nofish`.
   - **Ref:** kentō-zure (slight colour misregistration), https://lab.alembic.space/changelog.
3. **Title buttons and touch pad**
   - **Problem:** The 4px solid offset shadows give the web-UI look from banned item 2.
   - **Change:** Set box-shadow to `none` on `.inkbtn`, `.inkbtn.secondary` and `#touch button`. Change `.inkbtn:active` to `translateY(1px)`.
   - **Ref:** Hiroshige's double-ruled title box, which `.cartouche` already copies.
4. **title / fight / dusk**
   - **Problem:** The rod is a paper-white bar with no outline and reads as a CG cylinder.
   - **Change:** In main.js, make the rod material flat `#1e1f26` and taper it from 4px to 1.5px.
   - **Ref:** Hokusai, A Thousand Pictures of the Sea (千絵の海), where rods are single ink strokes.
5. **title / fight / dusk**
   - **Problem:** The dark band at the top of the sky is about 3% of the height on desktop and looks like a letterbox bar.
   - **Change:** In `SKY_FRAG` `topBand`, change `smoothstep(0.775+rag*0.52, 0.905+rag*0.52)` to `smoothstep(0.70+rag*0.9, 0.86+rag*0.9)`. Target 8–10% of the height.
   - **Ref:** JAANUS, ichimonji-bokashi (https://projects.mcah.columbia.edu/jaanus/record/ichimonjibokashi).
6. **title / dusk**
   - **Problem:** The haze bands behind Fuji are soft grey blurs (about `#9ca5b0`) and read as CG fog.
   - **Change:** In `cloudBand`, set softness to `0.005`. Change `kasumiPaper` from `0.66` to `0.9`.
   - **Ref:** Ota Memorial Museum on Hiroshige blue (https://www.ukiyoe-ota-muse.jp/hiroshigeblue-eng/).
7. **title / fight / dusk**
   - **Problem:** Two dark wedges near (440,395) and (610,505) at 1280×720 have no outline and look like a geometry error.
   - **Change:** If they are fish shadows, use flat `#1d3557`, add `addOutline(mesh, 1.0)`, and hide them on the title screen. Otherwise remove them.
   - **Ref:** MDPI ukiyo-e paper (https://www.mdpi.com/2413-4155/2/2/32).
8. **title**
   - **Problem:** Fuji is a straight-sided cone.
   - **Change:** In main.js, give it concave sides, about 38° near the top easing to about 15° at the base.
   - **Ref:** Hokusai, The Great Wave off Kanagawa (神奈川沖浪裏), Fuji's outline.
9. **title / mobile-title**
   - **Problem:** The subtitle box 湾内夕景 is laid out horizontally next to a vertical title, so read top-to-bottom it comes out as 内景 / 湾夕.
   - **Change:** Add `writing-mode: vertical-rl` to `.fukudai`. On mobile, use 16px text in a 46px box.
   - **Ref:** Hiroshige's subtitle box next to the vertical title.
10. **mobile-result**
    - **Problem:** List rows are 13px at weight 500, and the thin strokes drop out.
    - **Change:** Set `.catch-list li` to 14px at weight 800 and `.result-stats span` to 13px. Change `#aimHelp` to 「A・D 向き　SPACE長押し 投げる」.
    - **Ref:** CEDEC2022 CyberConnect2 talk on checking minimum text size on real devices (https://gamemakers.jp/article/2022_08_26_15553/).

Fixes 4, 7 and 8 need changes in main.js, which wasn't in the folder, so I couldn't check its code. The 掛 font fallback in fix 2 is based on how the screenshot looks; I didn't check the font file.