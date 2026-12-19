# Validation record

## Reference selection, layout and PDF checks, 2026-12-20

All 25 local tests passed with Chromium and PyMuPDF enabled. The offline picker displayed two previews from the AgentFigureGallery minimal pack. A browser download and reload preserved both choices and a note. Layout tests cover bounded, non-overlapping grids and lead positions. The three-panel native scaffold passed structural checks with the expected empty-label and route warnings.

The stored DeepSeek PDF measured 87.88 by 101.26 mm and contained a Liberation Serif Bold font file. Its smallest extracted span measured 5.26 pt. An optional 7 pt minimum flagged 40 spans, which can include parts of labels. This test illustrates a stricter brief. The existing artwork and original review are unchanged.

## SVG expectations, 2026-12-13

All 20 tests passed locally with browser tests enabled. The new cases cover transformed headings, a four-pixel displacement, a duplicate replacing a missing label, and ambiguous anchors. The existing DeepSeek SVG passed four specified label counts and three heading centers had zero horizontal spread. This run checked the stored export without regenerating the artwork.

## Original validation, 2026-11-18

- Skill frontmatter and structure validator: passed.
- Repository required-file, Markdown-link, language-policy, JSON, and machine-path checks: passed. The Chinese README is the explicit language exception.
- Python/tool suite with optional browser tests enabled: 17 tests passed, no skips.
- Deliberate failure cases include missing endpoints, duplicate IDs, parent cycles, short and diagonal flow segments, out-of-frame geometry, nonfinite geometry, stale artifacts, zero detected SVG labels, overlapping text, and text/frame contact.
- Compressed Draw.io pages and wrapped cells were exercised.
- The requested DeepSeek report example passed structural and rendered checks, native/PNG pairing, PDF text/page inspection, and visual review. See its separate review record for exact scope and limitations.

The GitHub workflow runs portable structural checks and unit tests. Browser tests are opt-in because Chromium is not bundled. A CI pass is not a claim that future figures have been visually reviewed.
