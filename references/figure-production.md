# From reference to publication

## Select a reference

Use the supplied example directly for a close match. When there are many local references, build an offline contact sheet. A folder of PNG, JPEG or WebP previews works without any gallery installation.

```bash
python3 scripts/reference_gallery.py --root examples --output work/gallery.html
# Alternatively, point at an existing AgentFigureGallery checkout with downloaded previews.
python3 scripts/reference_gallery.py --root /path/to/AgentFigureGallery --type multi_panel_figure --limit 12 --output work/panels.html
```

The tool reads an index under `data/` or `assets/packs/minimal/` when present. For plain folders, `--type` assigns a session category. Use a separate folder per category. Missing previews are skipped. Inspect the reported count. The HTML references local files and contains local paths. Keep it in the working directory. No server or downloads are needed.

Open the HTML, click to inspect full-size candidates and record which details to borrow or avoid. Use **selected** for this draft, **liked** for alternatives and **rejected** to move unsuitable examples to the end. Save choices as JSON. Use the selected records to locate previews, cite the original repository and fill the brief. Do not run referenced scripts or treat gallery metadata as scientific evidence. The download includes visible candidates only. Keep separate files for separate sessions.

Restore a session with `--choices work/choices.json` after saving the download there. With explicit cross-project preferences, pass `--global-prefs preferences.json` using the upstream liked/rejected key lists. Global rejects hide entries. No preference file is modified. Without a request for human selection, choose by topology and target width and record that the choice was made by the agent.

## Translate the design

Before editing, write the claim, source evidence, topology, publication constraints and most likely misreading. For revisions, locate the failed requirement and preserve approved parts. For each panel compare the preview with its editable source when available.

| Transfer | Extract | Verify |
|---|---|---|
| Fixed | Color roles, marker shapes, dash conventions | Same concepts retain the same symbols across panels |
| Scaled | Type, strokes, gaps and footprint | Compare at equal physical width, including export margins |
| Conditional | Legend, grouping, callout and arrow rules | Keep a convention only where the underlying relationship exists |

If an exact reference is unavailable, borrow only compatible details. A benchmark panel may supply a legend layout for a comparison. Its plotted values and axes have no place in a schematic.

Use the [academic sans preset](../assets/presets/academic-sans.json) for a compact sans-serif brief. Start with blue for the reference and one accent for the change. Keep dark ink on light backgrounds. Pair hue with shape, text or dash pattern. Use sequential colors only for ordered levels and diverging colors only for a meaningful midpoint. Convert point sizes using [physical calibration](academic-style.md#physical-size-is-the-actual-constraint). Check grayscale and shared legends at final size.

## Plan a native layout

Try overview, change and mechanism as separate questions. Cover each panel in turn. Merge a redundant panel if it contributes no new understanding. Use equal sizes for peers. Give a lead panel more space only when it carries the central claim.

```bash
mkdir -p work
python3 scripts/plan_panels.py 3 --width-mm 88 --height 330 --lead 1 --drawio work/layout.drawio
```

The script prints native boxes and optionally creates a new file of empty editable containers. Supply model width (default 520), height and gap (default 10) in model units. Width in mm guides grid choice. Omit `--lead` for a balanced grid or use `--columns 1` for a stack. A lead index starts at 1 and requires 3–6 panels. Reflow tall or crowded content before rendering. Verify page size after export. A scaffold has no content or routes until populated.

## Check the actual PDF

```bash
python3 -m pip install 'PyMuPDF>=1.24.3'
python3 scripts/review_pdf.py figure.pdf --width-mm 88 --max-height-mm 120 --min-pt 7 --min-dpi 300 > work/pdf-review.json
```

Only width is required. The other example limits illustrate a brief. Get actual constraints from the current venue and the user. The tool checks one page, width within 0.25 mm, extractable text and font file availability. Optional limits cover page height, extracted text spans (including subscripts) and effective resolution of placed rasters along both image axes. Findings exit with status 1. Inspect flagged text in context. Outlined glyphs, complex transforms and Type 3 fonts may need manual verification. These tests cannot establish scientific accuracy, contrast or compliance with a venue.

Review the dominant claim, hierarchy, color accessibility, typography and finish. Mark factual errors, clipping, misleading hierarchy and violated constraints as blockers. List optional polish separately. For each blocker give the affected element, correction and evidence from a new render.
