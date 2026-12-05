I compared all 6 before/after pairs, the benchmark sheet, both shader files and shots.json. The verdict is FAIL: no axis reaches 8. Every routed fix (F1–F5) went in, but F1's antialiasing does not appear in any shot, and this round made mobile 31% slower.

## DELTA

- **F1 `post-rt-quality`: PARTIAL.**
  - The code is in: the render target has `samples: 4` and `SRGBColorSpace` ([print-shader.js:457-461](print-shader.js#L457-L461)), and the canvas uses `antialias: quality === 'low'` ([main.js:32](main.js#L32)).
  - The Builder added a runtime MSAA step-down ([main.js:1153-1161](main.js#L1153-L1161)) that reads `frameMsAvg`. That value includes the time between frames, about 72 ms per frame under swiftshader. So during the capture it stepped 4→2→0, and shots.json reports `postSamples: 0`.
  - In desktop-title and desktop-fight, the Fuji outline, rod, fishing line and pine pads still show stair-step edges. Last round's fallback was 2 samples, never 0. Desktop high quality now has no antialiasing at all.
  - Neither night shot shows banding.
- **F2 `print-grain-baren`: PARTIAL.** The look is done; the perf guard was missed.
  - Blotchy print mottle shows on the water, Fuji and the sky in all 6 shots.
  - mobile-dusk and mobile-night (low quality, no post pass) have print texture for the first time. This is the biggest visible gain this round.
  - Mobile frameMs went from 8.52 to 11.2 (+31%), over the 11 ms guard, and the fallback was not applied.
  - The woodgrain is one even 9 px horizontal wave on every surface. On flat blue water (mobile-dusk) it looks like scan lines, not wood.
- **F3 `land-time-of-day-ramp`: DONE.**
  - In desktop-night and mobile-night, the far-hill strip changed from paper-grey (the brightest band in r0) to a muted blue-grey, about the same value as the water at the horizon.
  - Fuji and the headlands darken to navy, the torii to maroon, and the lantern stays paper-white.
  - The dusk tint is barely visible at 17:50–17:51.
- **F4 `water-line-weight`: DONE as specified, but only half effective.**
  - Paper-coloured wave crests now reach the near water (desktop y≈350–720, mobile y≈420–720).
  - The lines are still 2–3 px wide at every distance, so the near water still reads as hairlines.
  - Near the bottom of the frame the crests are 240–520 px arcs, not short dashes.
  - Side effect: a band of tightly packed paper dashes (desktop y≈280–340, mobile y≈320–385) reads as specular glitter. It is worst in desktop-night, where no moon explains it.
- **F5 `fish-shadow-sumi-rim`: DONE.**
  - The fish shadows now get a sumi outline by pushing their edge outward from the centre ([print-shader.js:172-178](print-shader.js#L172-L178)), on both body and tail ([main.js:634-654](main.js#L634-L654)). Acceptance item (a) is met in code.
  - On screen it is a 1 px un-antialiased sumi line on `#1d3557`, barely readable in desktop-fight.

**Regressions:**
- Mobile frameMs is up 31% and the 120-frame wall time up 26%.
- Desktop frameMs is up 7% and wall time up 14%, measured with MSAA off.
- The glitter band in the middle of the water.
- Desktop high quality lost canvas antialiasing while the render target ended at 0 samples.
- Draw calls (84 desktop / 64 mobile), triangles and shader programs are unchanged.

## SCORES (after/)

| axis | r0 | r1 | reason |
|---|---|---|---|
| water | 5 | 6 | Crests and mottle break up the flat blue. Still same-width hairlines up close, glitter in the middle band, nothing reflected. |
| sky | 5 | 5 | Untouched. Haze bands are ~5 px streaks; the dusk red is two soft glow wedges; moon and stars sit above the frame, so the night sky is empty. |
| paper | 3 | 6 | Mottle on both tiers. Woodgrain is a uniform wave, paper areas are flat, no misregistration. |
| lighting | 4 | 6 | Land follows night. The dusk shift is faint; the night has no light source. |
| outlines | 6 | 6 | Still not antialiased in the capture; the fish rim is barely visible. |
| postfx | 3 | 4 | sRGB render target. MSAA is 0 in the capture; misregistration and paper fibre are still invisible. |
| perf | 10 | 7 | Draw calls flat; mobile frameMs +31%, over the guard. |
| benchmark | 4 | 5 | Reads more like a print. Edges, sky and near water are still below the benchmark finish. |

Fixes, ranked by gain per effort: F1 antialiasing floor, F2 cheaper grain, F3 sky bands and moon, F4 near-water line weight.

```json
{"round":1,
 "scores":{"water":6,"sky":5,"paper":6,"lighting":6,"outlines":6,"postfx":4,"perf":7,"benchmark":5},
 "verdict":"FAIL",
 "fixes":[
  {"id":"F1","axis":"outlines","key":"post-rt-quality",
   "where":"main.js frame() MSAA tuner (L1153-1161)",
   "change":"q=high must never fall below 2 samples: replace msaaLevel = msaaLevel === 4 ? 2 : 0; with msaaLevel = 2;, change the guard post.enabled && msaaLevel > 0 to post.enabled && msaaLevel > 2, and delete the frameMsAvg = 16.7 reset so the reported frameMs stays honest. Cause: frameMsAvg blends the rAF interval (~72 ms/frame under swiftshader), so the capture stepped 4->2->0 (shots.json postSamples 0) and every desktop shot is rendered with no AA (canvas antialias is off on q=high); real GPUs at 16.7 ms keep 4. Acceptance: desktop postSamples >= 2; Fuji contour, rod, line ribbon, pine pads and the fish-shadow rim smooth in desktop-title/fight; report frameMs as measured (CPU-raster MSAA cost is not GPU cost, AD judges).",
   "ref":"https://www.cnblogs.com/nafio/p/9137010.html"},
  {"id":"F2","axis":"perf","key":"print-grain-baren",
   "where":"print-shader.js PRINT_GRAIN (pgHash, printGrain)",
   "change":"1) Sin-free hash (12 sin per fragment -> 0 on every pigment/land/sky/water fragment): float pgHash(vec2 p) { vec3 p3 = fract(vec3(p.xyx) * 0.1031); p3 += dot(p3, p3.yzx + 33.33); return fract((p3.x + p3.y) * p3.z); }. 2) Woodgrain as figure, not a uniform 9 px raster: float wood = sin(fc.y * 0.70 + pgNoise(fc * vec2(0.006, 0.05)) * 9.0) * smoothstep(0.40, 0.72, mottle); and wood * 0.035 -> wood * 0.05. Mottle and ink weighting unchanged. Acceptance: mobile frameMs <= 10.2 (+20% vs 8.52; now 11.2 = +31%, over the routed 11 ms guard); if still above, apply the r0 fallback (q=low: material.defines PG_LOW skips the 28 px octave).",
   "ref":"https://github.com/lemomo-ai/lemo-opuscar/blob/main/styles/ukiyoe/STYLE.md"},
  {"id":"F3","axis":"sky","key":"sky-printed-bands",
   "where":"print-shader.js SKY_FRAG (kasumi cloudBand calls, beni fukiage block) / main.js nightMarks (L468-481)",
   "change":"Visible sky is ys 0.34-0.925 (desktop y 150 -> 0). a) Kasumi as flat suyari-gasumi bands, not ~5 px streaks: kasumiPaper cloudBand(0.485, 0.010, 0.005, 2.0) -> (0.485, 0.034, 0.004, 2.0); kasumiHigh (0.635, 0.012, 0.005, 3.0) -> (0.640, 0.026, 0.004, 3.0) (~18 and ~13 px at 720p). b) Beni fukiage as one printed band, not two Gaussian glow wedges: bandCenter = 0.36 + uDusk * 0.05; redBand = (1.0 - smoothstep(0.020, 0.032, -redD)) * (1.0 - smoothstep(0.020, 0.090, redD)) * 0.85 * clamp(uDusk / 0.15, 0.0, 1.0); (flat core, ~3 px lower edge, ~18 px upper bokashi, cap 0.85; keep the paper lift and night factor; beni <= 3% of frame). c) Night motif in frame (moon y 30 and stars y 23-37 are above the frustum top, y ~11.8 at z -79): moon (38, 30, -78.8) -> (5, 9.4, -78.8), scale 1.5 (desktop ~x713 y36 on the deep top band, mobile ~x281 y42, clear of Fuji and HUD); stars y = 7.6 + ((i * 9) % 15) * 0.26, drop i = 4 (x 8, 44 px from the moon), draw the rest as one InstancedMesh (night adds 2 calls: desktop 86/100, mobile 66/80).",
   "ref":"https://projects.mcah.columbia.edu/jaanus/record/ichimonjibokashi"},
  {"id":"F4","axis":"water","key":"water-line-weight",
   "where":"print-shader.js WATER_FRAG",
   "change":"a) Block-space line weight: float nearW = mix(2.6, 1.0, smoothstep(0.0, 0.42, vis)); multiply both printedLine width arguments by nearW (bottom-of-frame strokes ~5-9 px, vis > 0.42 unchanged). b) Shorter near contour strokes, stable per row: segmentWidth = mix(15.0, 29.0, hr) * mix(0.40, 1.0, smoothstep(0.0, 0.45, pow(max(row, 0.0) / 28.0, 0.806))). c) Near contours print as a second deep block instead of a 16% paper ghost: float nearInk = (1.0 - lightWater) * darkWater; col = mix(col, uDeep, clamp(contour * (lightWater * 0.82 + nearInk * 0.50), 0.0, 0.82)); col = mix(col, uPaper, clamp(crest * darkWater * 0.70 + contour * (1.0 - lightWater) * (1.0 - darkWater) * 0.16, 0.0, 0.78)); (horizon shimmer kept). d) Crest fade (1.0 - smoothstep(0.30, 0.62, vis)) -> (1.0 - smoothstep(0.20, 0.46, vis)): paper crests live on the near water and the vis 0.35-0.5 glitter band (desktop y ~280-340) goes. Fish shadows stay the darkest flat shape.",
   "ref":"https://wamupdates.worcesterart.org/2019/03/travels-with-hiroshige-from-technical.html"}
 ],
 "backlog":[
  "kento-zure-visible: POST_FRAG misregistration (0.85,0.45) px at 5.5% is invisible; offset colour blocks by (1.5,-1.0) px, mix 0.35 only where chroma differs and lum > 0.06, never shift the sumi key block (desktop only).",
  "water-fuji-reflection: analytic mirrored Fuji (+3 sail uniforms) in WATER_FRAG: reflect (vWorld - cameraPosition) about y, intersect z = -80, test the concave profile |x + 7.55| < halfW(y), mix toward uDeep 0.30 broken into horizontal strokes by noise; 0 calls, no RT.",
  "print-grain-texture: bake mottle (2 tileable octaves), woodgrain figure and washi fibre into one 256x256 RGB DataTexture sampled twice (fc/256, fc/173) in printGrain: zero ALU noise, and q=low paper areas (sky, sails, snow) get fibre.",
  "fish-shadow-rim-weight: the flat-mode rim is 1 px sumi on #1d3557 and barely readable; scale the extrusion x1.6 inside OUTLINE_VERT when uFlat > 0.5 (uWidth stays 1.0 so __qa outlined stays true).",
  "hash-without-sine everywhere: hash() in WATER_FRAG/SKY_FRAG/LAND_FRAG/BOKASHI_FRAG still uses sin (16+ per water fragment); the same swap as pgHash buys headroom below the r0 baseline.",
  "mobile play framing: portrait play view (FOV 30) cuts Fuji's summit and the torii; reuse scenicPortrait FOV 38 + yaw during play or raise cameraTarget.y (composition, not shader).",
  "boat hull reads as pale plastic: boatWood dark 'ai' -> 'deep', strength 0.82 -> 0.9 so the bow carries a real bokashi under the paper gunwale."
 ]}
```