---
name: art-style-research-to-threejs
description: >-
  Use when starting or restyling a 3D browser game: research a named art style
  from real human sources, write a knowledge note, implement it in three.js
  (toon, outlines, woodblock, PBR + HDRI) within measured performance tiers.
---
# Art-style research → three.js implementation

This skill was used for 002 (pixel 3D), 004 (Endfield toon), 006 (Blue Archive-like), 007 (PBR world with an MToon character), and 008 (aizuri-e woodblock print).
- Index of styles already done: `knowledge/visual/README.md`.
- Template for a new note: `knowledge-note-template.md`, next to this file.

## 1. Choose the style (box)
1. Read `knowledge/visual/README.md`.
   - Pick a style that **no earlier game used**, or that the brief names.
   - Make it a *named* style with a real origin, such as "aizuri-e / Prussian-blue ukiyo-e" or "Arknights: Endfield toon". A vague mood like "Japanese-ish" does not count.
2. Research human-written sources before writing any code:
   - museum or curator texts about the real medium (for 008: British Museum, Ota Memorial Museum, woodblock.com, JAANUS);
   - papers or devlogs that rebuilt the style in real time (for 008: MDPI Sci 2020 "Making Japanese Ukiyo-e Art 3D in Real-Time", https://www.mdpi.com/2413-4155/2/2/32);
   - official screenshots for game styles (Steam, the publisher site);
   - tutorials on YouTube, Bilibili, Zenn or note, plus GitHub examples.
   Keep each URL next to the fact it supports.
3. Write `knowledge/visual/<style>.md` from the template, covering:
   - the palette and where it comes from;
   - one section per visual element, each saying how the real medium does it and how to implement it;
   - pitfalls;
   - sources.
   Add a row to the README index.

## 2. Implement, element by element
Order: palette constants → sky/background → shading model → lines → texture and paper finish → camera → UI. Shoot a screenshot after each element.
Recipes we have proven (details in the named notes):
- **Toon shading:** quantised ramp with hue-shifted shadows, not `base*0.5` (`toon-ramp-palette.md`). For a PBR world with an anime character, MToon plus pre-compensation for AgX (saturation ×1.25, value ×0.86) (`high-fidelity-threejs-pbr.md`).
- **Outlines:** use an inverted hull with averaged normals for constant screen width (`inverted-hull-outline.md`). Use depth/normal edge detection for 1 px pixel-art lines (`edge-outline-depth-normal.md`). Outline only the key objects; putting outlines on water made it look noisy.
- **Woodblock print (008):**
  - Sky: an ichimonji band drawn as two flat print layers with noisy edges, never a smooth hue gradient.
  - Shading: screen-space linear bokashi from each object's centre toward the light (the MDPI method).
  - Finish: washi-fibre and woodgrain multiply plus a ~1 px colour-layer misregistration, both in one fullscreen pass.
  - Camera: narrow FOV, 28–32°.
- **PBR + HDRI (007):**
  - Colour management: sRGB maps vs NoColorSpace data maps, and `NoToneMapping` on the renderer when the composer tone-maps.
  - Lighting: PMREM from a Poly Haven HDRI, with the sun placed at the HDRI's brightest pixel.
  - Shadows: one tight follow shadow map with `normalBias`.
  - Post: N8AO → SMAA → Bloom (threshold 1.0) → AgX.
  - Textures: KTX2, ETC1S for colour and UASTC+Zstd for normal/ORM. KTX2 can't flipY, so set `repeat.y` negative.
- **Pixel 3D:** a low-resolution render target scaled up with Nearest filtering, plus camera snapping (`pixelated-3d.md`).

## 3. Performance tiers and budgets
1. Set a budget in the brief, for example < 120 draw calls and < 300k triangles during play on the LOW/AUTO tier.
2. Tier knobs in this order: DPR cap (≤ 1.5–2) → shadow map size → AO resolution or off → SMAA → prop counts → full-screen extras such as radial blur.
   - AUTO starts at HIGH and drops one tier when the average frame time stays above 18.5 ms.
3. Draw-call tactics (`threejs-performance.md`):
   - bake flat props into one vertex-coloured BufferGeometry (thousands of parts in 1 call);
   - use InstancedMesh for repeats, and animate in the vertex shader (`aAnim`);
   - share materials;
   - set `matrixAutoUpdate=false` on static meshes;
   - no `backdrop-filter` or full-screen `mix-blend-mode` over the canvas;
   - set `preserveDrawingBuffer:false`.
4. Measure:
   - Expose `renderer.info.render.calls/triangles` and `programs` on `window.__game`. Assert them in the browser check or harness at 120 play frames.
   - Swiftshader timings are **relative only**.
   - For real fps, run a `?bench=1` mode in headless Chrome with ANGLE Metal on the user's Mac. It records warm-up, then average/p95 frame time, calls and tris per tier, at 1× and 2× DPR.

## 4. Checks
- Contact sheet against the reference images (see the de-ai-slop-look-review skill). Opus leads the look if it's available.
- Calls and tris are within budget on every tier. check.sh passes 3 times in a row.
- README names the style, lists the method files used and links the source URLs.
- The knowledge note and README index row are written. Mirror them to the knowledge Page if one exists.
- Page note: there is a cap of 20 images, so reuse existing asset slots.

## Pitfalls we hit
- The first 008 pass read as "flat CG": banded stripes in the water, empty areas, no foreground frame. The fix was to copy how the real prints compose a scene: a foreground pine, layered headlands, comb-line water, and the title cartouche top-right.
- Cel steps per normal don't suit ukiyo-e. In those prints colour does not follow the form; the lines carry it (MDPI).
- In 007 the KTX2 textures came out flipped vertically and the wall text mirrored on one side. Fix with a negative `repeat.y` and by flipping U on one side.
- Icosahedron trees showed faceted faces until `mergeVertices` was run before computing normals.
- A static server sending `connection: close` caused occasional "Failed to fetch" errors on large KTX2/HDR files. Add a retry in the loader.
- XHR loaders hung forever when a request was aborted. Use `fetch` with a retry.

## Known gaps / to verify next build
- Real-GPU fps on iPhone or Android has never been measured; only the M2 Max (headless) and swiftshader have. Add a phone check, even just a screenshot of the HUD fps counter from the user.
- Style fidelity is judged by us or Opus from screenshots. There is no side-by-side check by a human expert, and no metric such as palette coverage or line-density histogram.
- Tier auto-downgrade thresholds (18.5 ms) are untested on low-end hardware.
- The 008 v2 fixes (water, framing) were done once. Nothing has proven that the checklist prevents the "flat CG" first pass; verify on the next new style.
