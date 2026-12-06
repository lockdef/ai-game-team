---
name: de-ai-slop-look-review
description: >-
  Use before publishing any game screen, and whenever the user says something
  looks "AI-ish": fonts by role, Japanese UI copy written like real Japanese
  games, palette and banned looks, and a contact-sheet review against real
  references with the outside look lead deciding.
---
# De-AI-slop look review

From 007 v2 (the user said the fonts, the Japanese copy and the rainbow neon gradients looked AI-made), 007 v3 and v4, and 008.
Method note: `knowledge/visual/de-ai-typography-and-copy.md`.
Helpers sit next to this file: `contact_sheet.py`, `subset_fonts.py`, `opus-look-review-prompt.txt`.

The core diagnosis: an AI look is **unchosen defaults**. Examples are one font for everything, purple-to-cyan gradients, identical rounded cards, and glow on everything (https://www.925studios.co/blog/ai-slop-design-tells , https://monstric.com/blog/what-is-ai-slop-in-web-design , https://www.joshuasnoddy.com/blog/make-ai-built-site-not-look-ai/). The fix is to make each choice on purpose, by role, from a real product or reference.

## 1. Typography: pick one face per role (before writing UI)
1. Define the roles: logo and countdown (display), HUD numbers, Japanese headings, Japanese body.
   - "Readable" faces are for body and menus; "showing" faces are for the title and big moments only.
   - Use at most 2–3 families (G-JOB https://game-matching.jp/g-job-agent/news_articles/229).
2. Choose each face to fit the genre and the art style, and write down why. Never use the defaults Oxanium, Russo One, Dela Gothic One, Inter, or Noto for everything.
   - 007 racing: Racing Sans One, Barlow Condensed (tabular numbers), RocknRoll One, BIZ UDPGothic.
   - 008 woodblock print: Yuji Syuku (title), Shippori Mincho B1 (body), Zen Antique (numbers).
3. Check the faces at the real resolution: minimum size, contrast against the background, how text fits, and symbols such as ○×「」 (CEDEC 2022 CyberConnect2 https://gamemakers.jp/article/2022_08_26_15553/).
4. Licence: SIL OFL only (or a confirmed embedding licence). Put `OFL.txt` in `fonts/`.
5. Subset to the characters actually used, as woff2. **Re-run after every copy change**:
   `python subset_fonts.py games/<slug> <src_font_dir> YujiSyuku-Regular.ttf:YujiSyuku-Regular ...`

## 2. Japanese copy: real game wording
1. Collect the actual UI terms from same-genre Japanese games: official manuals, the Nintendo JP pages, and wiki or guide sites such as game8. Racing examples: ラップ／ファイナルラップ／ミニターボ／金メダル／リトライ.
2. Rules:
   - HUD text is short and ends in a noun (体言止め), and one concept always uses one word.
   - Keep English only where real Japanese games show English (LAP, GO!, km/h).
   - No 「〜しよう！」 catch-copy tone, no long translated-sounding sentences, no heavy katakana.
   - Tutorial cues follow the input, as in 「SPACEを押しながら曲がろう」.
3. Make a before → after table of every string in the README.

## 3. Palette and banned looks
- 4–7 named colours as constants, taken from the chosen style's real source. Example: the aizuri-e palette in `knowledge/visual/aizuri-e-woodblock-print.md`.
- **Banned:** rainbow or continuous hue gradients, neon glow or `text-shadow` glow, gradient text, purple-to-cyan, glassmorphism or `backdrop-filter`, synthwave grids, generic starfields, meaningless sparkles, bloom on everything, grey PBR shadows (`base*0.5`).
- Gradients are allowed only when they carry meaning, and then as separate **steps**. Example: drift tiers blue → orange → pink as three flat colours, following Mario Kart 8 DX (https://game8.jp/mariokart8dx/145332).
- Grep check before shipping: `rg -n "linear-gradient|radial-gradient|text-shadow|backdrop-filter|shadowBlur|Oxanium|Russo|Noto Sans" games/<slug>`. Every hit must be justified or removed.

## 4. Contact-sheet review against real references
1. Collect **real** reference images:
   - official screenshots from Steam or Nintendo pages for games in the genre (007 used 40 Steam + 7 Nintendo);
   - museum images for an art style.
   Keep them in the build folder; never commit them.
2. Shoot the game in the **same situations**: title, start, mid-play, the key mechanic, result, plus mobile at 390×844. Use the game's `__qa.setState(name)` or warp and query flags.
   - Example scripts: `ai-games-lab-build/007-shot.mjs` and `007-sit.sh`; the evidence harness also writes per-state JPEGs.
3. Build the sheets: `python contact_sheet.py contact-vN-ref.jpg 4 shots/*.png refs/*.jpg`. Read the image yourself and list the gaps in a `gap-analysis.md` table (gap | reference image | fix).
4. **Look lead.** If the user allows it, hand look decisions to Claude Code Opus on their Mac:
   - command: `claude -p --no-session-persistence --model opus --effort max`, with the prompt from `opus-look-review-prompt.txt`;
   - run it inside a scratch dir (example `~/ai-games-lab-work/vN`), with `--output-format stream-json` piped to a file so you can pull snapshots;
   - batch the copy-in, the run and the copy-out into as few approval-gated calls as possible.
   Apply its diff or fixes on the box, then re-shoot.
5. Re-shoot, make a before/after sheet (`contact-vN-1-vN.jpg`), and send it with the result.

## 5. Checks
- The fonts table, copy table and palette constants are all in the README, with source URLs.
- The grep from step 3 is clean or justified.
- Screenshots of every state at desktop and mobile sizes show no overflowing or overlapping text (the evidence harness checks this automatically).
- You have looked at a before/after contact sheet; the numbers alone are not enough.

## Pitfalls we hit
- Opus called through a third-party agent ran out of its daily quota partway through. Use Claude Code on the user's Mac as allowed, and never a paid model without approval.
- Text baked into textures used the very defaults this skill bans (Russo One, Noto in the Krita billboards). Apply the font rules to textures too.
- At speed, straight edges in a texture read as lane lines (007 v4). Review shots in motion or at speed, not only stills.
- The Opus run did not always emit a final result line. Pull the diff from the scratch dir and stop the process yourself.

## Known gaps / to verify next build
- Japanese copy is checked against guide sites, not by a native-speaking game writer. Ask the user to flag any line that feels off, and keep a running list of phrases they've rejected.
- The banned-look grep misses canvas or shader glow (bloom strength, additive blending). Add a pixel metric such as saturation or hue-spread histograms per screenshot.
- No automatic check that a texture's baked text uses the chosen fonts.
- Opus review wall time is now logged per call (handoff/art_review*.time.txt: max 20 min r0, 1.6–4.5 min v2 deltas at effort high; now always max). Opus is on the owner's subscription: track time and usage-limit headroom, never dollars, and keep --effort max (owner 2026-12-05).
