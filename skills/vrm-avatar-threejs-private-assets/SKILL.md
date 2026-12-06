---
name: vrm-avatar-threejs-private-assets
description: >-
  Use when a three.js game needs a humanoid VRM avatar (e.g. a purchased VRChat
  avatar): slimming it for the web, posing or animating it, and keeping
  licence-restricted model data out of git and public hosting.
---
# VRM avatar in three.js with licence-safe private assets

Used for 005, 006 and 007, with Milfy (©有坂みと, VN3 licence) as the example.
- Method note: `knowledge/visual/vrm-avatar-threejs.md`.
- Shared loader: `shared/humanoid.js`.
- Helper next to this file: `private-asset-guard.sh`.

## 1. Licence first
1. Read the model's licence. For VN3 (https://www.vn3.org/) read every item.
   - Typical terms: editing allowed; **redistribution forbidden, edited versions included**; game embedding allowed only if the data can't easily be extracted; credit optional.
2. Policy that follows from that:
   - The data lives only in a gitignored `private-assets/<model>/`.
   - It is served only on a private network such as the tailnet (no Funnel, no public Pages), and is never listed in a README or a directory index.
   - The credit is always shown (`addCredit()` → `©作者 (Model)`).
   - Never sell the model, mint it, or use it as an NFT.
3. Add `private-assets/` to `.gitignore`. Run `private-asset-guard.sh <repo>` before **every** commit; it checks tracked, staged and untracked files.

## 2. Make a web-weight copy (once per model)
Sources:
- gltf-transform + meshoptimizer: https://gltf-transform.dev/
- SceneOpt "Optimizing VRM models": https://studio.sceneopt.com/en/guides/vrm/
- halby24 "Three.jsでVRMを軽量化する話": https://zenn.dev/halby24/articles/015ffac7cb09b1

Steps:
1. Merge meshes that share a material and have no expressions. Keep the face and other expression meshes separate.
2. Decimate per mesh, protecting face and hair. Ratios used: body 0.22, top 0.32, hair 0.6, face 0.5.
3. Delete hidden parts.
4. Prune unused morphs, keeping blink, joy, angry, sorrow, fun and a/i/u/e/o.
5. Convert textures to 1024 webp.
6. Rewrite the VRM extension indices.

The result for Milfy:

| | Before | After |
|---|---|---|
| Triangles | 155k | 55k |
| File size | 30.4 MB | 6.4 MB |
| Draw calls | 54 | 10 |

## 3. Load and run it (`shared/humanoid.js`)
1. Load with `GLTFLoader` + `VRMLoaderPlugin` (plus `MeshoptDecoder`). For VRM0 call `VRMUtils.rotateVRM0`.
   - Then `removeUnnecessaryVertices`, `combineSkeletons`, `combineMorphs`.
   - Sources: pixiv/three-vrm examples and docs, https://github.com/pixiv/three-vrm , https://pixiv.github.io/three-vrm/docs/classes/three-vrm.VRMUtils.html
2. Every frame call `mixer.update(dt)`, **then** `vrm.update(dt)`. Set `frustumCulled = false` on skinned meshes.
3. Animations:
   - VRMA clips via `VRMAnimationLoaderPlugin` + `createVRMAnimationClip`. The Quaternius CC0 library works: https://quaternius.com/packs/universalanimationlibrary.html
   - Mixamo FBX via a rig map. Mixamo allows use in games but not redistribution of the raw files.
4. Procedural poses (stance on a board, lean):
   - Write them on **normalized bones** (`getNormalizedBoneNode`) and compose rotations as quaternions.
   - Measure the model's axes at load time: forward is eye minus head, side is left shoulder minus right shoulder.
   - With VRM0, measure the root's facing separately (after `rotateVRM0` the scene is turned 180°).
   - Stop any idle clip that would fight the pose.
5. Look: tune MToon `shadeColorFactor`, `parametricRim*` and `outlineWidthFactor` to match the world. Under AgX, pre-compensate MToon colours (see `high-fidelity-threejs-pbr.md`).
6. The game must still run without the model. Fall back to a simple placeholder when the private file returns 404, and report `hasMilfy` (or the equivalent) in `__game` so the checks know which case ran.

## 4. Checks
- `private-asset-guard.sh` is clean right before every commit and push.
- The browser check loads the game with the model (from the private URL) and without it. There are no console errors either way.
- Poses look right in screenshots from 3+ angles (front, side, back) at several moments.
- The credit is visible on the title and in-game screens.

## Pitfalls we hit
- The rider stood **backwards**: the VRM0 root facing had been assumed instead of measured.
- The mixer writes only tracks whose values change. Post-rotating bones every frame therefore accumulates and bends the model. Bake run poses into a clip, or stop the clip.
- gltf-transform writes only textures referenced by materials. The VRM-extension-only outline mask has to be added to `textures` by hand.
- `prune` can break VRM meta and expression references, so run it carefully.

## Known gaps / to verify next build
- The extraction-resistance requirement ("not easily extracted") is met only by private serving. Nothing obfuscates the data or blocks a direct download for someone already on the tailnet. Confirm with the user that this level is acceptable.
- The optimisation script is not saved as a reusable helper. Next time a model is processed, save it next to this skill.
- Expression usage (blink, mouth) in gameplay is minimal and untested on VRM1 models.
- Only one model has been tested. Run the axis-measuring pose code against a second VRM.
