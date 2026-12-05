Verdict: **FAIL**. All five routed items are in the code. F2, F0 and F4 meet their acceptance criteria. F1 and F3 do not yet show on screen. Desktop frame time is back to round 0 plus 4%, and sky and outlines stay at 8.

## DELTA (before = r0, after = r3)

- **F1 `water-line-weight`: PARTIAL**
  - Crest rows 0–2 (desktop y≈470–720) now bend. All six shots show curved, tapered paper crests there.
  - Acceptance not met:
    - Crest segments are 60% on with a 7% end fade, so neighbours join into 600–1000 px sine ribbons with pinched joints. Each row has one period and one amplitude (desktop-dusk y≈470–520 x≈580–1280, y≈540–600 x≈600–1280).
    - A segment that sits alone on a sine peak still prints as a straight dash (desktop-dusk y≈462 x≈415–525, y≈524 x≈190–270 and 1060–1140, y≈620 x≈1100–1160; mobile-dusk y≈545 x≈95–310).
    - Rows 4 and up (crestNear ≤ 0.26, y≈290–420) barely bend and stay straight hairlines.
    - A crest tail thinner than one pixel breaks into dots (desktop-dusk x≈550–585, y≈382).
- **F2 `hash-without-sine`: DONE**
  - Every fragment shader uses the sin-free hash ([print-shader.js:150](print-shader.js#L150), 211, 248, 334, 467, 568). Only WATER_VERT keeps 2 sin per vertex.
  - Mobile is 8.31 ms (target ≤ 9.0).
  - No new glitter band; the haze-band breaks stay clear of Fuji in desktop-title.
  - Part 2 was replaced by F0.
- **F3 `kento-zure-visible`: PARTIAL**
  - The code matches the spec ([print-shader.js:590-606](print-shader.js#L590-L606), mobile tooth at [print-shader.js:129](print-shader.js#L129)).
  - It does not show: the desktop-dusk torii has no paper sliver, and the desktop-title sails, snow and haze band are still flat.
  - Cause: the texture is applied in linear light. ±3.5% at paper white is about ±3–4 sRGB levels and the fibres about −5, which the eye and the JPEG lose. A 1 px sliver is below the review scale.
- **F4 `land-time-of-day-ramp`: DONE, with finish notes**
  - a) Moon path:
    - desktop-night: paper dashes under the moon at x≈712–745, from the horizon (y≈188) to y≈335.
    - mobile-night: the same at x≈280–315, y≈220–350.
    - No colour lift. But every dash has the same length and both edges of the column are straight verticals, so it reads as a ladder.
  - b) Beni hairlines on the far water: desktop-dusk y≈200–218, mobile-dusk y≈232. Beni totals about 2% of the frame.
  - c) In desktop-dusk, Fuji and the headlands are a step darker than in desktop-fight. In mobile-dusk, Fuji is clearly darker than r0. The water itself does not change at dusk: the near water in desktop-dusk matches desktop-fight.
- **F0 (Lead) MSAA replaced by antialiasing in the post shader: DONE**
  - Post render target samples are 0 on both tiers ([print-shader.js:615](print-shader.js#L615)) and the MSAA tuner is gone. Edge antialiasing from 4 neighbour samples plus a guard that keeps ink lines dark is in place ([print-shader.js:574-589](print-shader.js#L574-L589)).
  - Desktop is 28.01 ms (target ≤ 32; r2 was 82.32). Mobile is 8.31 ms (target ≤ 9.8).
  - Fuji, rod and line edges look clean at review scale.
  - Caveat: edge brightness is measured in linear light, so dark ink over the blue water (rod, line, hull ink lines) gets almost no antialiasing (weight ≤ 0.05). Moved to the backlog.

**Regressions**
- Perf vs r0:
  - Desktop frame time is +4.2% (26.89 → 28.01 ms) and the 120-frame wall time +12.8%.
  - Mobile frame time is −2.5%.
  - Draw calls (84 desktop / 64 mobile), triangles and shader programs are unchanged.
- Visual: the palette holds and nothing glows. One new minor artifact: the dotted crest tail in desktop-dusk at x≈550–585, y≈382.

## SCORES (after/)

| axis | r2 | r3 | reason |
|---|---|---|---|
| water | 7 | 7 | Near crests curve, and the moon path and dusk beni strokes are in. The crest field is now the most procedural-looking element: joined sine ribbons, straight dashes at the wave peaks, straight hairlines in the middle band, and a dotted tail. |
| sky | 8 | 8 | Unchanged; the haze bands survived the hash change. |
| paper | 6 | 6 | Colour areas have mottle. Paper-white areas (sails, snow, haze band, crests) are still flat, and the misregistration is not visible. |
| lighting | 6 | 7 | Land darkens at dusk, beni appears on the far water, and the moon path shows at night. The moon path reads as a ladder, the water ignores dusk, and the boat's bow barely darkens at night. |
| outlines | 8 | 8 | Line weights unchanged; edges are clean at review scale without MSAA. |
| postfx | 5 | 6 | Antialiasing kept, with desktop at 28 ms against 82 ms under MSAA. Paper texture and misregistration are still too faint to see. |
| perf | 7 | 9 | Desktop is r0 +4%, mobile −2.5%, draw calls unchanged. |
| benchmark | 6 | 7 | Time of day now reaches land and water. The finish still reads as clean vector art with procedural water strokes rather than ink on paper. |

Fixes, ranked by gain per effort:
1. **F1** `kento-zure-visible`: paper texture strong enough to see, and a 2 px misregistration on solid beni areas.
2. **F2** `land-time-of-day-ramp`: moon-path dashes of different lengths, dusk darkens the water, darker boat at night.
3. **F3** `water-line-weight`: every near crest becomes a separate crescent stroke.

```json
{"round":3,
 "scores":{"water":7,"sky":8,"paper":6,"lighting":7,"outlines":8,"postfx":6,"perf":9,"benchmark":7},
 "verdict":"FAIL",
 "fixes":[
  {"id":"F1","axis":"postfx","key":"kento-zure-visible",
   "where":"print-shader.js POST_FRAG kento-zure + washi block (L590-606) + PRINT_GRAIN printGrain PG_LOW (L129)",
   "change":"r2 F3 is coded but below visibility: tooth/fibre are applied in linear light (+-3.5% at paper white = +-3-4 sRGB levels) and the beni sliver is 1 px. a) Washi: L606 -> col *= 1.0 + tooth * mix(0.05, 0.16, paperArea) - fib * 0.12 * paperArea - grain; (paper white: ~+-8 sRGB levels of 1.8 px tooth, ~-12 levels in 13x2 px fibre streaks; colour areas +-2.5% linear). b) q=low: L129 0.07 -> 0.16. c) Kento-zure 2 px on solid beni only, no overprint copy: offB = texture2D(tDiffuse, vUv - vec2(2.0, -2.0) * px).rgb; add vec3 inB = texture2D(tDiffuse, vUv + vec2(2.0, -2.0) * px).rgb; float beniIn = smoothstep(0.10, 0.22, inB.r - max(inB.g, inB.b)); delete the notInk line and the col = mix(col, offB, ...) line; then col = mix(col, uPaper, beniHere * beniIn * (1.0 - beniOff) * 0.85); -> 2 px paper gap on the upper-left inner edge of the torii, float tip and dusk sky band; the 1-2 px far-water beni hairlines fail beniIn and stay single lines. +1 texture tap. Acceptance: at 1:1 desktop-title sky, kasumi band, sails, snow and paper crests show grain and short fibre streaks; desktop-dusk torii and float tip show the paper gap; mobile-dusk float body shows tooth; mean luminance of paper areas moves < 2%.",
   "ref":"https://github.com/lemomo-ai/lemo-opuscar/blob/main/styles/ukiyoe/STYLE.md"},
  {"id":"F2","axis":"lighting","key":"land-time-of-day-ramp",
   "where":"print-shader.js WATER_FRAG after L369 + moonPath L433 / main.js boatWood (L497-501)",
   "change":"a) Moon column breaks into staggered dashes (now a ladder: equal lengths, straight vertical edges): replace L433 with float mW = mix(0.020, 0.007, vis); float mHalf = mW * mix(0.45, 1.30, hash(vec2(row, 21.7))); float mCx = uMoonSx + (hash(vec2(row, 4.9)) - 0.5) * mW * 0.9; float moonPath = (1.0 - smoothstep(0.35, 1.0, abs(sx - mCx) / mHalf)) * smoothstep(0.28, 0.60, vis) * (1.0 - smoothstep(0.93, 0.99, vis)) * smoothstep(0.34, 0.60, uNight); (row = contour row from L385). b) Dusk deepens the water but not the far band: after L369 add col *= mix(vec3(1.0), vec3(0.70, 0.74, 0.86), uDusk * (1.0 - uNight) * (1.0 - smoothstep(0.70, 0.92, vis))); (same tint as land; contour, crest, moon and beni mixes come later, so lines keep full strength). c) boatWood nightAmt 0.5 -> 0.75. Acceptance: desktop-night/mobile-night moon column = dashes of visibly different lengths with staggered centres, no straight vertical edge; desktop-dusk water below y~230 visibly deeper than desktop-fight while y~185-225 stays light; desktop-night bow darker than desktop-fight but lighter than the water; 0 new draw calls.",
   "ref":"shader-finish-benchmarks.md items 7 and 10; https://automaton-media.com/articles/reportjp/endfield-20251111-365573/"},
  {"id":"F3","axis":"water","key":"water-line-weight",
   "where":"print-shader.js WATER_FRAG crest block (L401-424)",
   "change":"Near crests still read procedural: 60%-on segments with a 7% end fade fuse into 600-1000 px sine ribbons (desktop-dusk y~470-600), lone segments on a sine extreme stay straight dashes (desktop-dusk y~462/524/620, mobile-dusk y~545), rows 4+ barely bend, sub-pixel tails break into dots (desktop-dusk x~550-585 y~382). Make every crest a separate crescent: 1) crestNear = 1.0 - smoothstep(2.0, 9.0, crestSeed); 2) amp1 = mix(0.16, 0.24, h1); 3) move the crestSegWidth/sx1/seg1/sf1 lines above coord1 and set coord1 = crestRows + sway1 + (hash(vec2(seg1, crestSeed + 5.1)) - 0.5) * 0.44 * (4.0 * sf1 * (1.0 - sf1) - 0.5); (per-stroke arc, sagitta up to 0.22 row = ~21 px at row 1, ~14 px at row 2; max |sway1| + arc = 0.283 + 0.11 = 0.39, so crestSeed stays constant along a line and the stroke plus its AA stays clear of the row boundary); 4) crestEndFade = smoothstep(0.06, 0.20, sf1) * (1.0 - smoothstep(0.80, 0.94, sf1)); (real gaps, strokes never fuse); 5) float cw = mix(0.65, 1.05, h1) * (0.40 + 0.60 * (4.0 * sf1 * (1.0 - sf1))) * nearW; crest = printedLine(coord1, max(cw, 0.75)) * smoothstep(0.45, 0.85, cw) * crestCluster * crestActive; (no sub-pixel tails). Acceptance: in all 6 shots every paper crest below desktop y~330 / mobile y~390 is a separate tapered crescent no longer than ~250 px; no straight paper dash; no dotted tail at desktop-dusk x~550-585 y~382.",
   "ref":"https://wamupdates.worcesterart.org/2019/03/travels-with-hiroshige-from-technical.html"}
 ],
 "backlog":[
  "post-aa-gamma-luma: POST_FRAG edge luma is linear, so sumi on ai/deep (rod, line, hull ink over water; linear delta 0.02-0.09) gets aaW <= 0.05; use l = sqrt(dot(rgb, lumW)) for the 5 AA taps (keep darkKey on linear lum0) and check that contour hairlines do not soften.",
  "water-fuji-reflection (r1/r2): print it as line colour only (contours inside the mirrored Fuji silhouette turn asagi), never an area fill, so fish shadows stay readable.",
  "dusk-beni-water-span: far-water beni hairlines rule the full width (desktop-dusk y~200-218, x~140-1280); taper them under the headlands so they read as reflected sky, not a ruled stripe.",
  "sky-night-bands (r2): asagi kasumi at night and star radius 0.10-0.16; the field above Fuji in desktop-night is still mostly blank.",
  "boat-hull-pale (r2): the daytime bow still reads pale; boatWood dark ai -> deep, strength 0.82 -> 0.9.",
  "print-grain-texture (r2): q=low snow, gunwale, stars and moon are MeshBasicMaterial and take no grain.",
  "mobile-play-framing (r2): portrait FOV 30 crops Fuji's summit and the torii.",
  "post-dead-code: POST_FRAG hash(), noise() and uNoiseTex are unused since the paper texture replaced them."
 ]}
```