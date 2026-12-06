---
name: krita-kritapilot-textures
description: >-
  Use when a game needs painted or edited textures (albedo, ORM, normal maps,
  billboards, road markings): script headless Krita on Linux through kritapilot
  from CC0 scans and export to KTX2.
---
# Textures with Krita + kritapilot (headless Linux)

Used for the 007 textures: track, barrier, board, billboards, terrain, and the v4 circuit road.
- Tool: https://github.com/jowinjohnchemban/kritapilot
- Method notes: `knowledge/visual/kritapilot-texture-workflow.md` and `circuit-road-and-crowd.md`.
- Helpers next to this file: `run-krita.sh`, `kp.py` (in-process driver), `example-paint-road.py`, `ktx-encode.sh`.

## Setup (once per box)
1. Download the Krita AppImage (5.3.5 was used) and run `./krita.AppImage --appimage-extract`, which gives you `squashfs-root/`.
   - FUSE is usually unavailable in containers, so run the extracted tree instead of the AppImage.
2. `python3 -m venv kpvenv && kpvenv/bin/pip install kritapilot` (1.0.0 was used).
3. Install the kritapilot Krita plugin into the isolated profile, following the kritapilot README: it goes in `$XDG_DATA_HOME/krita/pykrita/kritapilot_plugin` plus its `.desktop` file. Enable it with `enable_kritapilot_plugin=true` in kritarc.
4. Make `xvfb-run` available. Put everything under one folder, for example `/workspace/krita-tools/{squashfs-root,kpvenv,xdg,kphome,ws}`.

## Steps
1. **Spec first.** Write down the texture's real-world rules and its pixel mapping before painting. For 007 v4 the road:
   - mapping: u = 0..1 is 14.6 m, so 70.1 px/m;
   - white edge line 20 cm wide (14 px), no centre line (FIA Appendix O 7.6, FIM 4.11);
   - a darker groove band (PiBoSo, Assetto Corsa);
   - 5 tyre marks at most.
   If Opus or another reviewer leads the look, take its spec verbatim.
2. **Get CC0 source scans.**
   - Download them with `curl` from Poly Haven (https://polyhaven.com, CC0) into `ws/ph/`.
   - kritapilot's own `import_asset` can be refused by its SSRF guard when the box's DNS returns 198.18.x.x sandbox addresses.
3. **Start Krita:** `KT=/workspace/krita-tools ./run-krita.sh &`. Wait until kritapilot's bridge file exists (`kphome/bridge.json`).
4. **Drive it in-process.** Write a paint script (pattern: `example-paint-road.py`) that calls `await k.t("<tool>", **args)` through `kp.py`:
   - `document_new`, then `import_image` with the base scan (`fit="stretch"`);
   - `create_layer`, then `draw_shapes` (rects for lines and bands) and `brush_stroke` with a hard preset (for example "c) Pencil-2") for chips, blotches and marks;
   - send `batch` in chunks of at most 200 operations;
   - set the blend mode and opacity on layers with `update_layer` (multiply for grime and groove);
   - for headlines that melt into the background, run `outline_layer` twice (dark, then light);
   - `export_image` (full_canvas) → PNG; `canvas_snapshot` → a preview PNG to Read; `save_document` → `.kra` so the layers can be edited later.
   Use seeded `random.Random(n)` for every scatter so a repaint is reproducible.
5. **Derive the data maps.**
   - Build ORM (R = AO, G = roughness, B = metal) and the normal map from the same masks as the albedo (in numpy). Example roughness values: asphalt 219, groove 199, white line 140.
   - Flatten the normal under the paint: about 60% under lines.
6. **Encode:** `./ktx-encode.sh color albedo.png albedo.ktx2` and `./ktx-encode.sh data orm.png orm.ktx2`.
   - This gives ETC1S/sRGB for colour and UASTC+Zstd/linear for data, both with mipmaps (Khronos KTX Artist Guide; Don McCurdy, "Choosing texture formats").
   - Keep the PNG sources in the build folder and ship only the KTX2 files.
7. **Check in the game:** shoot the same situations before and after, *including at speed*, and make a contact sheet.
8. **Close Krita** when you are done: kill the process you started and nothing else.

## Pitfalls we hit
- The MCP stdio transport stalled on write tools such as `document_new` in this headless setup. The fix was `kp.py`, which calls `kritapilot.server.TOOLS[...]` in-process: the same functions the server exposes.
- The SSRF guard blocked Poly Haven downloads because of sandbox DNS. Download with curl, then use `import_image`.
- Leftover open documents break new scripts. Call `document_close(save=False)` a few times at the start.
- A straight, smooth band edge reads as a lane line at speed. Break edges up with dithered hard blotches, never a smooth gradient.
- Paired marks spaced at tread width read as ruts. Use single marks.
- Text shapes in Krita used Russo One and Noto. Apply the de-ai-slop font rules to texture text as well.
- KTX2 can't flipY, so in three.js use a negative `repeat.y`.
- Mirrored text on one side of a wall needs U flipped on that side.

## Known gaps / to verify next build
- The exact plugin install steps were not recorded at install time. Verify them against the kritapilot README on a fresh box and fix step 3.
- The roughness under tyre marks is still the old value. It was never tuned for the v4 road (a 007 leftover).
- The texture-to-screen check is visual only. Add a texel-density check (px/m against the camera distance) and a tiling-visibility screenshot at 20 m and 60 m.
- Krita's AI and ComfyUI features in kritapilot are untested. If they are used, check the licence of any generated image.
