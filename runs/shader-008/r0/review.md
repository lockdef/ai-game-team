## SHADER BRIEF (round 0, ranked by gain per effort)

**Baseline:** the composition is a coherent aizuri-e print, but the finish looks like flat CG:
- Desktop has no antialiasing on edges.
- Print texture is too faint to see on desktop and absent on mobile.
- Land ignores dusk and night.
- The near water carries faint hairlines only.

after/ is identical to before/ (same file sizes and perf numbers). Both tiers have 16 draw calls of headroom. F1–F4 add no draw calls.

1. **Print render target: MSAA + sRGB storage** (`post-rt-quality`)
   - **Fixes:** every desktop shot. The q=high scene is drawn into a render target with no multisampling ([print-shader.js:396](print-shader.js#L396)), so `antialias:true` only smooths the full-screen post quad. Fuji, headland and sail ribbons, pine pads, rod, line ribbon, torii and fish-shadow edges are all aliased. The target also stores 8-bit linear colour, which risks banding in deep and night gradients.
   - **three.js:** render target options `{samples:4, colorSpace:SRGBColorSpace}`. Create the renderer with `antialias: quality==='low'` ([main.js:32](main.js#L32)), because canvas MSAA is wasted when the post pass is on.
   - **Moves toward:** the benchmark's clean edges (Unite 2017 high-precision outline).
   - **Gain:** outlines +1, postfx +1, benchmark +0.5.

2. **Print grain inside the pigment shaders** (`print-grain-baren`)
   - **Fixes:** flat fields in all 6 shots: near water (about 55% of the frame), the top sky band, the mountains.
     - Mobile q=low has no post pass ([print-shader.js:395](print-shader.js#L395)), so it has zero print texture.
     - The desktop post fibre is at most 5% linear (about 2% sRGB) and the JPEG erases it.
   - **three.js:** a shared `printGrain(col)` GLSL chunk in screen space: baren mottle at 110 and 28 px, plus warped horizontal woodgrain, scaled so paper stays white. It is the last step in the WATER, SKY, LAND and BOKASHI fragment shaders. No extra pass and no render target, so it is allowed on mobile.
   - **Moves toward:** STYLE.md (baren mottling, woodgrain, paper is the white), Alembic woodblock shader, Hazzard screen-space paper.
   - **Gain:** paper +3, postfx +0.5, water +0.5, benchmark +1.

3. **Time-of-day ramp for land and pigments** (`land-time-of-day-ramp`)
   - **Fixes:** desktop-night and mobile-night. The far-hill strip ([main.js:249-253](main.js#L249-L253); y≈150–185 desktop, 178–215 mobile) keeps its paper-grey day colour and is the brightest band in the frame. Headlands, pines, sails and torii are identical to dusk while sky and water darken. At dusk the land never darkens into silhouette.
   - **three.js:** `uDusk`/`uNight` uniforms in LAND_FRAG and BOKASHI_FRAG.
     - Dusk multiplies by (.82,.86,.94).
     - Night mixes toward col×(.30,.40,.62): shifted toward blue, not grey.
     - Driven by `setPrintLight()` from `updateWorld`.
   - **Moves toward:** Genshin's day/night ramp halves, Unite 2018 hue-shifted shadows, Endfield's consistent light ratio.
   - **Gain:** lighting +2, sky +1, benchmark +0.5.

4. **Water: line masks on the visible window + carved stroke taper** (`water-line-weight`)
   - **Fixes:** in every shot the near water is flat ai with hairlines at 28% opacity or less. The full-width crest splines (desktop-title y≈540–600) read as CG curves.
     - Cause: `depthT=vUv.y` starts 27 units behind the camera ([print-shader.js:203](print-shader.js#L203)); the bottom of the frame is depthT 0.26.
     - So the masks meant for near water (depthT < 0.14–0.44) are mostly off-screen or faded.
   - **three.js:** `vis=(vUv.y−0.26)/0.69` drives the line rows and masks. The colour ramp stays on depthT so fish shadows keep their contrast against ai. Strokes taper with `sin(π·sf)`, and crests become short dashes.
   - **Moves toward:** Hiroshige water (Worcester/RISD notes), Roystan toon water.
   - **Gain:** water +1.5, benchmark +0.5.

5. **Sky printed bands** (`sky-printed-bands`)
   - **Fixes:**
     - The kasumi are 1–2 px streaks.
     - The beni fukiage (ys 0.305–0.335, [print-shader.js:337-345](print-shader.js#L337-L345)) sits behind Fuji and the headlands. In desktop-dusk it shows only as two Gaussian red wedges, which reads as airbrush glow.
     - The moon (y 30) and stars (y 23–37) ([main.js:468-481](main.js#L468-L481)) are above the top of the frustum, so the night sky is empty.
   - **three.js:** wider flat kasumi bands with crisp ends. Move the beni band up and give it a flat core with a one-sided bokashi, keeping beni at most 3% of the frame. Bring the moon and stars down into frame.
   - **Moves toward:** GDC 2021 cloud gradient bands, JAANUS ichimonji-bokashi.
   - **Gain:** sky +1.5, lighting +0.5.

6. **Visible misregistration (kentō-zure)** (`kento-zure-visible`)
   - **Fixes:** the current 0.85 px offset at 5.5% blend is invisible in all desktop shots ([print-shader.js:383-385](print-shader.js#L383-L385)).
   - **three.js:** shift only the colour blocks by (1.5, −1) px at 0.35 mix. Never shift the sumi key block. Desktop only.
   - **Moves toward:** STYLE.md (1.5–2.5 px per block).
   - **Gain:** postfx +1, paper +0.5.

7. **Analytic far reflection** (`water-fuji-reflection`)
   - **Fixes:** Fuji and the sails sit on water that does not hold them, so the water lacks depth next to the benchmark.
   - **three.js:** in WATER_FRAG, reflect the view ray at the water and intersect the plane z=−80. Test against the concave Fuji profile and break the result into horizontal strokes. No render target.
   - **Moves toward:** Hokusai 甲州三坂水面; Unite 2018 / Genshin planar reflection, done analytically.
   - **Gain:** water +1, benchmark +0.5.

8. **Fish-shadow sumi rim** (`fish-shadow-sumi-rim`)
   - **Fixes:** ACCEPTANCE (a), below.
   - **three.js:** add a flat mode to OUTLINE_VERT that extrudes in screen space away from the projected centre.
   - **Moves toward:** inverted-hull-outline.md / GGXrd constant-pixel lines.
   - **Gain:** outlines +0.5.

## BASELINE SCORES

| axis | score | reason |
|---|---|---|
| water | 5 | Mid and far contours plus the horizon shimmer are good. The near 55% is flat with faint hairlines, and nothing holds the boats in the water. |
| sky | 5 | The structure is right, but kasumi are streaks, the beni is hidden and glow-like, and the night sky is empty. |
| paper | 3 | Too faint to see on desktop; none on mobile. |
| lighting | 4 | Day depth layering is fine. Land ignores dusk and night. |
| outlines | 6 | Sumi lines are consistent with a good near/far weight hierarchy. Desktop is aliased and the fish-shadow outline is broken. |
| postfx | 3 | The effects are too faint to see, the render target has no AA and stores 8-bit linear colour, and mobile has no post pass. |
| perf | 10 | No change: desktop 84/100 calls, mobile 64/80. |
| benchmark | 4 | Reads as a coherent print but looks flat next to the benchmark finish. |

## ACCEPTANCE v3

- **(a) NOT DONE.**
  - ✓ Flat #1d3557 in dusk, night, fight and mobile.
  - ✓ Hidden on title ([main.js:970](main.js#L970)).
  - ✗ Sumi outline: no outline is visible in any shot. The inverted hull is applied to a flat horizontal disc. Every normal points up (+Y), so the "outline" is the whole shape shifted 1 px up the screen ([main.js:634-638](main.js#L634-L638), [print-shader.js:125-130](print-shader.js#L125-L130)). The tail's normal points down, so it gets a 1 px sliver along its bottom edge. Neither is an outline. Fix is listed in the backlog.
- **(b) 未確認.** Neither the mobile result screen nor the aim state is in this pack.
- **(c) DONE.** Fuji's flanks are concave (steep at the summit, flared at the base; 15°→38° profile, [main.js:198](main.js#L198)) in all desktop shots. Mobile shows only the right flank, which is also concave.

```json
{"round":0,
 "scores":{"water":5,"sky":5,"paper":3,"lighting":4,"outlines":6,"postfx":3,"perf":10,"benchmark":4},
 "verdict":"FAIL",
 "fixes":[
  {"id":"F1","axis":"postfx","key":"post-rt-quality",
   "where":"print-shader.js createPaperPost (WebGLRenderTarget options) / main.js WebGLRenderer ctor (line 32)",
   "change":"RT options: add samples: 4 and colorSpace: THREE.SRGBColorSpace (q=high scene pass gets MSAA on every geometry edge; sRGB8 storage replaces 8-bit linear so deep/night gradients do not band). Renderer: antialias: quality === 'low' (with the post on, the canvas only receives the full-screen quad, so canvas MSAA is wasted; keeps cost about neutral). Perf guard: desktop frameMs <= 35 (1.3x 26.89) else samples: 2. Draw calls unchanged (84/64).",
   "ref":"https://www.cnblogs.com/nafio/p/9137010.html"},
  {"id":"F2","axis":"paper","key":"print-grain-baren",
   "where":"print-shader.js new PRINT_GRAIN chunk used by WATER_FRAG, SKY_FRAG, LAND_FRAG, BOKASHI_FRAG",
   "change":"Shared GLSL string: pgHash/pgNoise (same value noise) + vec3 printGrain(vec3 c){ vec2 fc = gl_FragCoord.xy; float mottle = pgNoise(fc / 110.0) * 0.55 + pgNoise(fc / 28.0 + 7.1) * 0.45; float wood = sin(fc.y * 0.70 + pgNoise(fc * vec2(0.006, 0.05)) * 9.0); float ink = 1.0 - clamp(dot(c, vec3(0.2126, 0.7152, 0.0722)) * 1.6, 0.0, 0.85); return c * (1.0 + ((mottle - 0.5) * 0.30 + wood * 0.035) * ink); }. Interpolate into the 4 frags as the last op: col = printGrain(col); SKY: gl_FragColor = vec4(printGrain(toLin(colS)), 1.0). Target ~4-6% sRGB mottle on ai/deep, ~1% on paper (paper stays the white). 0 draw calls, no RT, so q=low (post off) finally gets print texture; keep POST_FRAG fibre. Perf guard: mobile frameMs <= 11 else drop the 28 px octave on q=low. Re-run check.sh pixel metrics.",
   "ref":"https://github.com/lemomo-ai/lemo-opuscar/blob/main/styles/ukiyoe/STYLE.md"},
  {"id":"F3","axis":"lighting","key":"land-time-of-day-ramp",
   "where":"print-shader.js BOKASHI_FRAG, LAND_FRAG, createBokashiMaterial, createVerticalBokashiMaterial / main.js updateWorld",
   "change":"Add uniforms uDusk, uNight (0) and uNightAmt (createBokashiMaterial option nightAmt, default 1; LAND uses 1). Before printGrain: col *= mix(vec3(1.0), vec3(0.82, 0.86, 0.94), uDusk * (1.0 - uNight)); col = mix(col, col * vec3(0.30, 0.40, 0.62), uNight * uNightAmt); (LAND_FRAG: first store vec3 col = mix(uBottom, uTop, t)). Both factories push their material into an exported printLitMaterials array; export setPrintLight(dusk, night), import it in main.js and call it in updateWorld right after the skyMat uniforms. boatWood nightAmt 0.5, lanternMat nightAmt 0.0 (paper lantern stays lit). Expected night: far-hill strip ~#566887-#6c85a4 (now its paper-grey day value, the brightest band in desktop-night/mobile-night), darker than night horizon water ~#7b8c9a; headlands, pines, sails, torii step down with sky and water.",
   "ref":"https://juejin.cn/post/7080794092669681695"},
  {"id":"F4","axis":"water","key":"water-line-weight",
   "where":"print-shader.js WATER_FRAG",
   "change":"Add float vis = clamp((vUv.y - 0.26) / 0.69, 0.0, 1.0); (0 = frame bottom z~0, 1 = far-hill line z~-72; vUv.y = 0 lies 27 units behind the camera, so near-water crests show at <=28% opacity). Use vis instead of depthT in rows, amp0, crestRows, the crest fade (1.0 - smoothstep(0.30, 0.62, vis)), lightWater (smoothstep(0.30, 0.58, vis) * (1.0 - smoothstep(0.91, 1.0, vis))) and darkWater (1.0 - smoothstep(0.34, 0.62, vis)). Keep depthT for the colour ramp and horizon band (fish-shadow contrast on ai unchanged). Carved strokes: contour width mix(0.62, 1.58, hr) * (0.45 + 0.55 * sin(3.14159 * sf0)); crest width mix(0.65, 1.05, h1) * (0.40 + 0.60 * sin(3.14159 * sf1)); crestSegWidth mix(10.0, 19.0, h1) -> mix(3.0, 6.5, h1); crestSegOn threshold 0.22 -> 0.40.",
   "ref":"https://wamupdates.worcesterart.org/2019/03/travels-with-hiroshige-from-technical.html"}
 ],
 "backlog":[
  "sky-printed-bands: SKY_FRAG kasumi cloudBand thick 0.010-0.013 -> 0.026-0.036, softness 0.004 (flat rounded suyari-gasumi bands, not 1-2 px streaks); beni fukiage bandCenter 0.305+0.03*uDusk -> 0.36+0.05*uDusk, flat core |d|<0.02 with 0.012 lower edge and 0.07 upper bokashi, cap 0.85, so it reads above the ridges instead of two Gaussian glow wedges (beni <=3% of frame); main.js nightMarks moon (38,30,-78.8) -> (5,9.4,-78.8), stars y 23-37 -> 7.5-11.5 (currently above the frustum top, ~2.2 deg elevation).",
  "kento-zure-visible: POST_FRAG misregistration (0.85,0.45) px at 5.5% is invisible; offset colour blocks by (1.5,-1.0) px, mix 0.35 only where chroma differs and lum > 0.06, never shift the sumi key block (desktop only).",
  "water-fuji-reflection: analytic mirrored Fuji (+3 sail uniforms) in WATER_FRAG: reflect (vWorld - cameraPosition) about y, intersect z = -80, test concave profile |x + 7.55| < halfW(y), mix toward uDeep 0.30 broken into horizontal strokes by noise; 0 calls, no RT (Hokusai Koshu Misaka suimen; Unite 2018 planar reflection done analytically).",
  "fish-shadow-sumi-rim (closes ACCEPTANCE a): OUTLINE_VERT flat mode (uFlat, uFlatCenter): extrude along normalize(ndc(vertex) - ndc(center)) with a zero-length guard; body center (0,0,0), tail (-1.19,0,0); keep uWidth 1.0 and the -sumiline child name so __qa.look().fishShadows.outlined stays true.",
  "mobile play framing: portrait play view (FOV 30) cuts Fuji's summit and the torii; reuse scenicPortrait FOV 38 + yaw during play or raise cameraTarget.y (composition, not shader).",
  "boat hull reads as pale plastic: boatWood dark 'ai' -> 'deep', strength 0.82 -> 0.9 so the bow carries a real bokashi under the paper gunwale."
 ]}
```