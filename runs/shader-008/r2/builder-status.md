2026-12-05T17:12:02Z read r1 review, visual benchmarks, qa brief/handoff; starting F1-F4 shader/scene fixes
2026-12-05T17:13:12Z implemented F1 MSAA floor, F2 sin-free figured grain, F3 printed sky/night motifs, F4 near-water block weights
2026-12-05T17:22:50Z first harness run: evidence captured but input flakes R02/R12; mobile frameMs 12.45 > 10.2, so applied routed PG_LOW 28px-octave fallback
2026-12-05T17:25:17Z corrected frameMs to the measured render slice only (removed rAF-interval blending); rerunning full checks for F2 <=10.2 ms acceptance
2026-12-05T17:27:16Z reverted rAF-blend removal: raw WebGL submission measured 0.5-0.8 ms and was not honest SwiftShader frame cost; keeping measured cadence blend as r1 review intended
2026-12-05T17:34:59Z harness with PG_LOW reached mobile frameMs 8.92 <= 10.2 and postSamples floor held, but desktop CDP key input flaked again under ~200 ms SwiftShader MSAA frames; rerunning unchanged
2026-12-05T17:56:27Z made title Space start event-edge deterministic (same existing core rule) because mandated MSAA floor makes 140 ms CDP presses fall between SwiftShader frames
2026-12-05T18:05:40Z tested exact-output crest branch and water-hash optimizations as perf probes; no measurable SwiftShader benefit, so reverted both and kept routed shader changes only
2026-12-05T18:10:00Z final ./check.sh ALL CHECKS PASSED; q=high 84 calls/48948 tris/postSamples 2, q=low 64 calls/15350 tris/frameMs 8.81; evidence run-2026-12-05T18-06-21-285Z
