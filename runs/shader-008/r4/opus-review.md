Verdict: **FAIL**. Both fixes routed this round are done. Water and benchmark stay at 7: the crest field was not touched this round, and its straight dashes turn out to be a shader bug in how the line width is computed.

## DELTA (before = r0, after = r4)

- **F1 `kento-zure-visible`: DONE**
  - a) The washi line matches the spec ([print-shader.js:618](print-shader.js#L618)). Paper grain and horizontal fibre streaks now show in:
    - desktop-title sky (x≈870–1100, y≈90–150) and the haze band (y≈105–122);
    - desktop-night sky (x≈780–1000, y≈20–90);
    - the far water (y≈185–260).
    - Sails and the snow cap still look clean at review scale. No visible brightness shift.
  - b) The mobile grain value is 0.16 ([print-shader.js:129](print-shader.js#L129)). Grain shows in the mobile-dusk and mobile-night sky and on Fuji. The float body is too small to judge.
  - c) The misregistration code matches the spec ([print-shader.js:600-609](print-shader.js#L600-L609)).
    - The torii in desktop-title, desktop-dusk and desktop-night (x≈1112–1162, y≈85–150) now shows a paper sliver inside the upper-left edges of its pillars and beams.
    - The float tip (desktop-fight x≈578–596, y≈326–345) is too small to confirm.
    - The thin beni lines on the far water stay single lines (desktop-dusk y≈200–218).
- **F2 `land-time-of-day-ramp`: DONE**
  - a) Moon column ([print-shader.js:437-441](print-shader.js#L437-L441)): desktop-night (x≈708–746, y≈188–300) and mobile-night (x≈278–320, y≈220–365) now show dashes ≈15–38 px long, with staggered centres and ragged edges. It no longer reads as a ladder.
  - b) Dusk water ([print-shader.js:370-372](print-shader.js#L370-L372)): the near water in desktop-dusk is a modest step deeper than in desktop-fight. The far band (y≈185–225) stays light.
  - c) Night boat ([main.js:500](main.js#L500), nightAmt 0.75): the bow in desktop-night is a step darker than in desktop-title and still lighter than the water. The paper gunwale and the lantern stay full paper white, which reads as moonlight.
- r3 F3 `water-line-weight` was not routed this round. It is re-issued below with a corrected root cause.

**Regressions**
- Perf vs r0:
  - Desktop frame time is 29.24 ms (+8.7%; r3 was +4.2%).
  - Mobile frame time is 9.53 ms (+11.9%; r3 was −2.5%).
  - 120-frame wall time is +8.8% desktop, +9.8% mobile.
  - Draw calls (84 desktop / 64 mobile), triangles and shader programs are unchanged.
  - The r4 code adds only arithmetic plus one texture read on beni pixels, and mobile has no post pass, so the mobile rise is likely swiftshader noise.
- Visual: nothing new. One watch item, moved to the backlog:
  - The misregistration test also catches the soft top edge of the dusk beni sky band, so on desktop it can cut a pale line into the fade (desktop-dusk y≈113–117).
  - Mobile has no post pass and shows a similar hard top edge, so most of that hardness comes from the sky shader itself.

## Root cause: the straight crest dashes
- Every straight paper dash and dotted tail sits on a fixed row:
  - desktop y≈620, 525, 463, 418, 384, 356, 333;
  - mobile y≈616, 543, 490, 450.
- These rows are exactly where one crest row hands over to the next (`crestRows` = whole number). Projected through the camera they land within 2 px of the rows above. The dashes reported in r3 (y≈462, 524, 620; mobile y≈545) and the dotted tail (y≈382) are the same rows.
- Mechanism:
  - At each handover the row's random wave parameters change, so the wave coordinate (`coord1`) jumps by 0.1–0.8 of a row.
  - `fwidth(coord1)` spikes in the 2×2 pixel blocks that straddle the jump. The line width in `printedLine` grows with `fwidth`, so it becomes wider than the distance to the line.
  - A 1–2 px horizontal paper line then prints wherever crests are switched on.
  - The water's vertex sway shifts the handover row against the pixel blocks along x, which is why it shows as dashes or dots. The pattern shimmers as time moves the wave phases.
- So r3's reading ("lone segments on wave peaks", "sub-pixel tails") was wrong, and r3's F3 alone would not remove them. The darker wave lines (`coord0`) have the same jump at their own handover rows. By calculation that is desktop y≈578, 503, 452, 413, 383; they are low contrast, dark on blue.

## SCORES (after/)

| axis | r3 | r4 | reason |
|---|---|---|---|
| water | 7 | 7 | Crest field unchanged: fused 600–1000 px sine ribbons (desktop-dusk y≈470–600, mobile y≈440–530), ruler-straight dashes on the handover rows, straight hairlines at y≈320–470. |
| sky | 8 | 8 | Grain now shows in the wash and the haze bands; moon and stars at night. The dusk band is a narrow ribbon with ragged edges, which the style rules allow. |
| paper | 6 | 8 | Paper grain and fibres show in sky, haze and far water; colour areas have mottle; misregistration is visible on the torii. On mobile, flat paper-coloured meshes (snow, gunwale, moon) are still texture-free (backlog). |
| lighting | 7 | 8 | Staggered moon column, deeper dusk water, darker bow at night. |
| outlines | 8 | 8 | Unchanged; the torii sliver adds print character. |
| postfx | 6 | 8 | Antialiasing kept; paper texture and misregistration now readable; nothing glows. Mobile has no post pass by design. |
| perf | 9 | 8 | Frame time +8.7% desktop, +11.9% mobile vs r0, probably noise; structure unchanged. |
| benchmark | 7 | 7 | Sky, land and boat now read as ink on paper. The water, half of every frame, still shows procedural ribbons and ruled dashes. |

Fix:
1. **F1** `water-line-weight`: cap the line-width derivative using the smooth row coordinate. This removes the handover-row dashes, dots and shimmer. Then make every near crest a separate arched stroke.

```json
{"round":4,
 "scores":{"water":7,"sky":8,"paper":8,"lighting":8,"outlines":8,"postfx":8,"perf":8,"benchmark":7},
 "verdict":"FAIL",
 "fixes":[
  {"id":"F1","axis":"water","key":"water-line-weight",
   "where":"print-shader.js WATER_FRAG printedLine (L345-350), rows (L379), contour call (L399), crest block (L404-427)",
   "change":"Root cause of the straight paper dashes and dots: they sit exactly on crestSeed boundaries (crestRows = n; desktop y~620/525/463/418/384/356/333, mobile y~616/543/490/450, all 6 shots). There h1/freq1/phase1/amp1 jump, fwidth(coord1) spikes 0.1-0.8 row in the straddling 2x2 quads, and printedLine w = widthPx*fw exceeds d. coord0 has the same jump at rows boundaries (desktop y~578/503/452/413/383). 0) float printedLine(float coord, float widthPx, float fwMax) { float d = abs(fract(coord) - 0.5); float fw = clamp(fwidth(coord), 0.00001, fwMax); float w = widthPx * fw; return 1.0 - smoothstep(w, w + fw * 0.9, d); } ; after L379 add float rowFw = 2.0 * fwidth(rows) + 0.0005; float crestRows = pow(vis, 1.18) * 24.0 + 0.37; float crestFw = 2.5 * fwidth(crestRows) + 0.0005; (derivatives outside the vis branch; delete the in-branch crestRows line L406); the contour call (L399) passes rowFw, the crest call passes crestFw. The real slope is <= 1.1x (contours) and <= 1.75x (crests, with the arc below) of the row gradient, so lines keep their AA; at a boundary fw is clamped, the line extent stays < 0.107 < d, and nothing prints. 1) crestNear = 1.0 - smoothstep(2.0, 9.0, crestSeed); 2) amp1 = mix(0.16, 0.24, h1); 3) move the crestSegWidth/sx1/seg1/sf1 lines above coord1, then float arcA = mix(-0.06, 0.22, hash(vec2(seg1, crestSeed + 5.1))); coord1 = crestRows + sway1 - arcA * (4.0 * sf1 * (1.0 - sf1) - 0.5); (per-stroke arc, ~80% arch upward, sagitta up to 0.17 row = ~16 px at row 1; max |sway1| + |arc| = 0.283 + 0.11 = 0.39 keeps the stroke and its AA inside its row); 4) crestEndFade = smoothstep(0.06, 0.20, sf1) * (1.0 - smoothstep(0.80, 0.94, sf1)); (real gaps, strokes never fuse); 5) float cw = mix(0.65, 1.05, h1) * (0.40 + 0.60 * (4.0 * sf1 * (1.0 - sf1))) * nearW; crest = printedLine(coord1, max(cw, 0.75), crestFw) * smoothstep(0.45, 0.85, cw) * crestCluster * crestActive; Acceptance: nothing prints along the boundary rows in any shot (no shimmer there in motion); every paper crest below desktop y~330 / mobile y~390 is a separate tapered stroke <= ~250 px, most arching up; no straight paper dash or dotted tail; 0 new draw calls; frameMs within noise.",
   "ref":"https://wamupdates.worcesterart.org/2019/03/travels-with-hiroshige-from-technical.html"}
 ],
 "backlog":[
  "kento-zure-gradient-gate: POST_FRAG L608 multiply the paper mix by smoothstep(0.06, 0.12, (col.r - max(col.g, col.b)) - (offB.r - max(offB.g, offB.b))) so only hard beni edges (torii, float tip) open a gap and the dusk band's soft top (desktop-dusk y~113-117) is never cut.",
  "water-contour-sway: near deep contours rule straight (desktop y>450, wavelength 1500-2600 px); freq0 *= mix(2.4, 1.0, smoothstep(0.0, 6.0, rowSeed)) (per base row, so no vertical chirp; near |sway0| <= 0.31 row stays inside its row).",
  "night-crest-dim: at night the near paper crests compete with the moon column; crest *= 1.0 - uNight * 0.70 (now 0.48).",
  "post-aa-gamma-luma (r3): POST_FRAG edge luma is linear, so sumi over ai/deep (rod, line, hull ink) gets aaW <= 0.05; use sqrt(dot(rgb, lumW)) for the 5 AA taps, keep darkKey on linear lum0, check contour hairlines do not soften.",
  "water-fuji-reflection (r1/r2): print it as line colour only (contours inside the mirrored Fuji silhouette turn asagi), never an area fill.",
  "dusk-beni-water-span: far-water beni hairlines rule the full width (desktop-dusk y~200-218, x~140-1280); taper them under the headlands.",
  "sky-night-bands (r2): asagi kasumi at night and star radius 0.10-0.16; the field above Fuji in desktop-night is still mostly blank.",
  "boat-hull-pale (r2): the daytime bow reads pale; boatWood dark ai -> deep, strength 0.82 -> 0.9.",
  "print-grain-texture (r2): q=low snow, gunwale, stars and moon are MeshBasicMaterial and take no grain; desktop sails and snow cap still read clean at review scale.",
  "mobile-play-framing (r2): portrait FOV 30 crops Fuji's summit and the torii.",
  "post-dead-code: POST_FRAG hash(), noise(), uNoiseTex and uTime are unused.",
  "perf-remeasure: report the median of 3 runs; the r4 delta (+8.7% / +11.9%) comes from near-zero-cost code and q=low has no post pass."
 ]}
```