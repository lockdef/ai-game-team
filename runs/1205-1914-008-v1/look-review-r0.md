Couldn't write look-review.md: the Write permission was denied in this session, so the file doesn't exist. The complete review is below; save it as look-review.md.

# look-review — 藍摺り夕釣り / AIZURI ANGLER (008 v1)

Opened: contact.jpg, desktop-title / waiting / fight / dusk / result.jpg (1280×720), mobile-title / result.jpg (390×844). There is no title.jpg or play.jpg in the folder, so desktop-title and desktop-fight stand in as the full-size pair. References: only the works named in the two method notes, plus the games named below. main.js is not in the packet, so fixes that touch it name the object, not the line.

## BRIEF

### Fonts: 3 families, one face per role
| Role | Face | Reason | Source |
|---|---|---|---|
| Display (title cartouche, cues, seals, catch call) | Yuji Syuku Regular | Brush strokes read like the cut title lettering on a print's cartouche. Use at ≥20px outside seals. Never put 夕 directly before katakana: in this face it looks like タ. | https://fonts.google.com/specimen/Yuji+Syuku |
| HUD numbers (時刻, 尾, cm, 点) | Zen Antique Regular | Old-type Mincho figures sit with the key-block line; a modern sans would not. The 24px desktop / 20px mobile HUD reads cleanly in desktop-waiting. QA: confirm it honours tabular-nums, or the 時刻 box will jitter. | https://fonts.google.com/specimen/Zen+Antique |
| JP heading (本日の釣果, fish name, buttons, labels) | Shippori Mincho B1 ExtraBold 800 | The B1 cut's softened corners look like ink pressed into paper; weight 800 holds on indigo. | https://fonts.google.com/specimen/Shippori+Mincho+B1 |
| JP body (how-to text, flavour lines) | Shippori Mincho B1 Medium 500 | Same family, so the total stays at 3; it reads like a printed page. Sentences ≥13px. | https://fonts.google.com/specimen/Shippori+Mincho+B1 |

Role split follows G-JOB (https://game-matching.jp/g-job-agent/news_articles/229). No Noto, Inter, Dela Gothic, Russo One or Oxanium.

### Palette: 6 colours
墨 #1e1f26 (key line, text) · 濃藍 #1d3557 (top band, near water, night) · 藍 #2f5d8a (water, Fuji, pine) · 浅葱 #8fb3c9 (far water, kasumi, boat) · 生成り #efe6d2 (paper, snow, crests, UI) · 紅 #b8322a (float tip, torii, seals, dusk band, rank; ≤5% of the frame).
Retired: 黄土 #c8a464, paper2 #e4d8bf.

### Banned looks
1. Smooth CG sky or sunset gradients, or hue sweeps (pink → lavender → blue). Use only separately printed bands with ragged edges.
2. Glow, bloom, blurred shadows, gradient text. Use only hard 4–5px offset shadows.
3. Toon shading steps and specular highlights on 3D. Colour comes from linear bokashi; form comes from the sumi line.
4. Sumi outlines on water, sky, clouds or UI icons. Outline only Fuji, pine, boat, float and gyotaku.
5. App chrome: rounded pills, translucent or glass panels, Latin-first labels, default sans fonts.

### JP UI copy
| Where | Copy | Pattern → real game |
|---|---|---|
| Title | Cartouche: 藍摺り夕釣り (one column) / Subtitle: 湾内夕景 / 夕まずめ、大物の気配。 / 16:30〜19:00 | Mood line and session window; no game pattern claimed |
| Title menu | はじめる／あそびかた | Hiragana verb menu → ポケットモンスター 赤・緑「さいしょから はじめる」 |
| HUD | 時刻 17:50／釣果 3尾／時合 | Kanji noun label + value, no particles → 信長の野望「兵数」「兵糧」 |
| HUD cues | アタリ！／巻け！／このまま | One word or an imperative + ！ → メイド イン ワリオ「よけろ！」 |
| HUD verdicts | 空アワセ／バラシ／糸切れ | One-word judgement, no sentence → 太鼓の達人「良・可・不可」 |
| Hook / catch | 掛かった！／釣りあげた！ | Outcome in the past tense + ！ → ドラゴンクエスト「〜を てにいれた！」 |
| Result | 本日の釣果 | Real anglers' wording (catch boards); no game claimed |
| Result rank | 見習い／釣り人… shown alone, large | One-word rating → リズム天国「平凡」「ハイレベル」 |
| Result stats | 点数／尾数／最大／最高点 | Same 信長の野望 label pattern |
| Result notes | ツ抜け／ボウズ | Real anglers' jargon; keep |
| Retry | もう一度 | One short label → マリオカート8 デラックス「リトライ」 (Nintendo source in the de-ai note) |

## REVIEW

**Verdict: FAIL.** The game's title is unreadable on both desktop and mobile, the mobile title crops Fuji, and some text is as small as 10px.
On target: palette discipline; no glow or gradients (UI shadows are hard offsets); the 3-family role split; authentic angler copy; Hiroshige-style mid-water lines.
Smallest text after these fixes: 12px CSS (2-kanji labels, Shippori 800) at both 1280×720 and 390×844.

1. **desktop-title, mobile-title** → The 湾内夕景 subtitle box sits on top of the title's second column. On desktop 夕 is hidden and the title reads "ノ釣り"; on mobile 釣 is hidden. Mobile also breaks the word as 藍摺り夕｜釣り. The cartouche covers the torii too (x≈1110–1163). Cause: at 66px, plus the Latin line, the title can't fit in one column, so it wraps. → **Change:**
   - index.html .daisen: delete the "AIZURI ANGLER" line.
   - style.css .daisen h1: one column, no wrapping. Cap the size at 52px on desktop (was 66; 51px at 1280 wide) and 36px on mobile (was 42; 35px at 390 wide). In the max-height:500px rule, 34px → 26px. Rule of thumb: size ≤ (cartouche height − 30px) ÷ 6.45.
   - Result: the existing .fukudai offset clears the cartouche (17px gap at 1280, 6px at 390) and the torii is visible again.
   - Ref: the title cartouche in 名所江戸百景 (one tall column, subtitle cartouche beside it, never on top); the notes' rule 主役（富士・鳥居）を隠さない.

2. **mobile-title (and mobile-result)** → Portrait just slices the desktop camera. Fuji's summit is at x≈75 of 390 with its left half off-frame, the pine is a sliver, and half the frame is empty mid-water. → **Change:** main.js camera resize, for aspect < 0.75 on title/result only: vertical FOV 38°, yaw ≈4.5° toward Fuji. Targets: summit at x≈175, y≈100 (of 390×844); summit and both upper slopes in frame; pine entering from the top-left across ≥25% of the width. Ref: 名所江戸百景 is a vertical series: the near pine is large and cropped by the frame, the far peak small and whole (八景坂鎧掛松, Artchive URL in the notes).

3. **desktop-title, desktop-fight, desktop-result** → Copy fixes:
   - (a) The tagline 夕マヅメ renders as タマヅメ, and the 1.18em enlarged 夕 looks like a typo → 「夕まずめ、大物の気配。」 and drop the .yuu enlargement.
   - (b) 「16:30 → 19:00　一夜の釣り」: the session is a 2.5-hour dusk, not 一夜, and Japanese writes ranges with 〜 → 「16:30〜19:00」.
   - (c) Fight cue アワセ → 「掛かった！」 (say the outcome; keep 空アワセ for the miss).
   - (d) Catch call 釣り上げ → 「釣りあげた！」.
   - (e) Result label 最高 → 「最高点」 (on its own, 最高 reads as "awesome!").
   - (f) Seals 藍印 and 夕釣 → 「藍摺」 (藍印 isn't a word; 夕釣 reads as タ釣).
   - Ref: ドラゴンクエスト「〜を てにいれた！」 for (c) and (d); 信長の野望 label + value for (e); real anglers' spelling for (a).

4. **desktop-fight, mobile-title** → Text below the minimum size: zone labels 11px; the Latin title line 10px on mobile; the live instruction このまま is 13px under the gauge, too small to catch while watching the float; the brush tagline is 18px on mobile. → **Change (style.css):** .zoneNames 11 → 12px; .fight-msg 13 → 16px; mobile .aim-help 12 → 13px; .catchcopy 18 → 20px on mobile and in the max-height:500px rule; .daisen p removed (fix 1). Ref: CyberConnect2's CEDEC2022 talk (in the notes): check the smallest size at the real resolution.

5. **all desktop shots** → Fuji is a straight-sided cone with a needle point, which reads as low-poly CG. → **Change:** main.js Fuji mesh:
   - Concave slopes, sagging inward by 8% of the base half-width at mid-height.
   - Flat summit 9% of the base width, with 3 notches 2–3% deep.
   - Snowcap: 6 uneven fingers reaching 25–40% of the way down, paper #efe6d2, sumi line on the outer silhouette only.
   - Ref: the profile in Hokusai's 『冨嶽三十六景』「凱風快晴」.

6. **desktop-waiting / fight / dusk / result, mobile-result** → The boat, rod and bucket are 黄土 #c8a464: a mustard block of CG wood at bottom centre that pulls the eye away from the float. → **Change:**
   - Boat and bucket (main.js): print-shader.js createBokashiMaterial with pigment 浅葱 #8fb3c9 and dark 藍 #2f5d8a; rail edge 生成り #efe6d2; plank lines and outline sumi #1e1f26 via addOutline 1.7.
   - Rod: 生成り with a 1.2px sumi outline. Lantern: 生成り with a sumi cap.
   - Remove ochre from PALETTE, and --ochre / --paper2 from style.css (gauge track and gyotaku background become 生成り).
   - Result: the beni float tip becomes the only warm spot in play.
   - Ref: the indigo-only (aizuri-e) impressions of 冨嶽三十六景, e.g. 「甲州石班沢」 (British Museum / Bristol URLs in the notes); the palette rule in the notes.

7. **desktop-dusk** → 時合 is showing, but the red horizon band (beni fukiage) is a pale salmon-pink soft fade, a CG sunset. Cause: the band's opacity is multiplied by uDusk, so mid-dusk gives paper-lifted pink. → **Change:** print-shader.js SKY_FRAG:
   - Band strength fixed at 0.95 once uDusk passes 0.15 (ramp from 0 to 0.15).
   - Dusk makes the band grow upward instead of fading in: upper falloff 0.145 → 0.02 + 0.065×uDusk.
   - Paper pre-lift 0.42 → 0.20; edge raggedness factor 0.11 → 0.6.
   - The band's core must read #b8322a.
   - Ref: ichimonji bokashi (JAANUS) and the woodblock.com gradation tutorial (both in the notes): pigment is full strength at the band's edge and thinned by the wipe, so a later hour means a longer wipe, not a paler ink.

8. **desktop-result, mobile-result** → The fish print (gyotaku) is a clean vector icon: uniform fill, regular wavy scale rows, generic fins, no inscription, seal 藍印. → **Change:** main.js gyotaku SVG:
   - Body sumi #1e1f26 at 0.85, with contact gaps letting 10–15% paper show (belly edge, fin tips, gill line).
   - 1px fin rays on every fin. For スズキ: a spiny first dorsal fin (8–9 spines) plus a separate soft second dorsal.
   - Eye left as paper; pupil added afterward as a sumi dot, 40% of the eye, offset 1px forward.
   - Vertical inscription on the right in Yuji Syuku 18px: 鱸 六三・五糎. Seal 藍摺. Background 生成り #efe6d2.
   - Ref: the USFWS gyotaku procedure (in the notes): ink the fish, leave the eye unpainted, paint it in afterward.

9. **desktop-waiting / fight / dusk, mobile-title** → The near water (bottom ~45%) is flat 濃藍 with a few hairlines. Line width is constant in screen pixels, so near lines match far ones and the foreground reads as a CG fill. → **Change:** print-shader.js WATER_FRAG:
   - Contour width (mix 0.62–1.58) multiplied by a depth factor running from 1.6 near to 0.75 at the horizon.
   - Crest width 0.55–0.92 → 1.1–1.8px.
   - Crest segment threshold 0.22 → 0.10 (denser crests up close).
   - Ref: Worcester Art Museum, "Travels with Hiroshige from a Technical Perspective", and the RISD catalogue (both in the notes): lines swell and widen nearest the viewer.

10. **desktop-waiting, desktop-fight** → The ripple around the float is a solid 3–4px paper ellipse. It reads as a UI target marker and is the brightest mark in the focal area. → **Change:** main.js ripple ring:
    - Two rings, 1.2px and 0.8px, 生成り #efe6d2 at 0.7 opacity, cut into 3 arcs with ~25% gaps.
    - Expand from 1.0 to 1.6× and fade over 1.2s.
    - Spawn only on landing, nibble or アタリ.
    - Ref: the notes' water spec after Hiroshige (lines 0.6–1.6px, grouped and broken).

---
Notes:
- WebSearch was also denied, so I couldn't check the game copy citations online. I only cited games I'm confident about from memory. Where I had no reliable game precedent (本日の釣果, ツ抜け, ボウズ, 時合), I label the copy as real anglers' wording instead of naming a game.
- main.js isn't in the packet, so I couldn't check fixes 2, 5, 6, 8 and 10 against its code. The numbers there are targets measured from the screenshots.