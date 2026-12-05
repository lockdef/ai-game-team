JOB: You are Builder. SHADER QUALITY ROUND {ROUND} on /workspace/ai-games-lab/games/008-aizuri-angler (three.js r170 from ../../shared/vendor/, aizuri-e woodblock-print fishing game). Change shaders/scene code only to apply the fixes below. Nothing else.
READ FIRST: /workspace/ai-games-lab/knowledge/visual/shader-finish-benchmarks.md (techniques + perf guard), /workspace/ai-games-lab/knowledge/visual/aizuri-e-woodblock-print.md, qa/brief.md, qa/handoff.md.
{FIXES}
ALWAYS (every round):
- __qa.setState('night') must exist: clock at 18:52 (night uniforms > 0.6, nightMarks visible), waiting phase, same camera as 'dusk'. Add it in game-core.js installState + it must work from the harness; add a QA row if missing.
- Keep the palette: sumi #1e1f26, #1d3557, #2f5d8a, #8fb3c9, paper #efe6d2, beni #b8322a (<=5% of frame). NO glow, bloom look, neon or rainbow gradients.
- Perf (owner: perf axis must get back to >= 8): q=low (mobile) <= 80 draw calls, no new full-resolution render target, any post at q=low runs at half resolution or not at all; keep an adaptive quality tier (drop grain octaves / MSAA / post on q=low first). Mobile frameMs (shader_shots, swiftshader) must be <= the round-0 value x1.15 (8.52 -> <= 9.8). q=high <= 100 draw calls. Put numbers in qa/handoff.md.
- All 3D models stay self-made/procedural (no downloads, no purchases). Keep/refresh a LICENSES.md in the game folder listing every model/texture/font/sound with source + licence (models: procedural three.js, self-made).
- ./check.sh must end with ALL CHECKS PASSED. Fix anything you broke.
- Append one line per milestone to {STATUS}.
NEVER: run git or gh; npm/pip/CDN installs; touch other games, shared/ or /private-assets/; change gameplay rules, UI copy or fonts; change files outside games/008-aizuri-angler/.
DONE: reply with what changed per fix id, the check.sh result, and draw calls/triangles for q=high and q=low.
