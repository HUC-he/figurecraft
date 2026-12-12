---
name: figurecraft
description: >-
  Build submission-ready figures for SCI papers in any field, experimental or
  computational. Use for 论文配图、科研绘图、作图、出图、重画正文图、multi-panel
  data figures, and any figure where labels must not overlap data marks,
  connector lines, or error bars. Combines a figure contract, journal-width
  styling, collision-safe direct labelling, and a hard QA gate before export.
  Do not use for pure schematics or graphical abstracts; route those to the
  illustration/PPT workflow.
metadata:
  version: "1.2.0"
---

# FigureCraft（图匠）

A figure is a visual argument built at its final print size. Write the claim
first, draw the evidence second, and let geometry—not eyeballing—decide where
labels go. The export gate in `scripts/figkit.py` refuses to publish a figure
whose text overlaps a data mark, a data line, or another text block.

## Workflow

### 1. Establish the contract

Before writing plotting code, state five things in one or two lines each:

1. **Claim** — what the reader should conclude in three seconds.
2. **Evidence chain** — what each panel adds that no other panel adds.
3. **Archetype** — quantitative grid, schematic-led, image + quant, or mixed.
4. **Export** — target journal, reading width, formats.
5. **Review risk** — the statistical or physical claim a referee will attack.

Read [references/figure-contract.md](references/figure-contract.md) when the
figure is new, the claim is contested, or the panel list is still unsettled.

### 2. Protect the data

- Use every row the user supplied. Never downsample scatter points, drop
  systems, or choose a "representative" subset to make the plot easier.
- Record source path, SHA-256, row count and system count in the QA metadata.
- Keep the analysis unit explicit: a biological replicate, a time block, a
  finite-population mean, or whatever the sampling actually produced. State the
  unit in the caption and at first use in the text.
- Error bars must name their quantity (SD, SEM, 95% CI). Do not draw a band,
  star or p-value that the analysis did not produce.

### 3. Set the canvas at final size

| Preset | Width | Typical use |
| --- | --- | --- |
| `single` | 89 mm | one-column journal panel |
| `1.5` | 120 mm | intermediate column |
| `double` | 183 mm | full-width multi-panel figure |

Use `figkit.setup()` for the house style: Arial, 7 pt ticks and legend,
8 pt axis labels, 0.6 pt spines, outward ticks, no top/right spines, no grid,
and 42-pt PDF font embedding. Chinese text inside a figure uses Songti SC /
SimSun while English and numerals stay in Arial.

Core palette: blue `#2166AC`, red `#B2182B`, teal `#1B7837`, orange `#D95F02`,
gray `#6E6E6E`. Always pair colour with marker shape; never encode a
condition by colour alone.

`figkit.PALETTES` also provides restrained six-colour sets for papers and
slides: Ocean Coral, Forest Gold, Plum Mint and Slate Sunrise. Treat them as
starting points, not as an accessibility certification.

### 4. Draw the evidence

Prefer marks over bars for small n; show individual points whenever n < 10.
Use one shared axis per row, direct threshold lines only when the threshold is
part of the argument, and no decorative title. A panel tag `(a)`, `(b)` is
placed with `figkit.panel_tag`, never typed into the data area.

### 5. Place labels against geometry

Never call `ax.text()` for a label that belongs to a data group. Use:

```python
import figkit as fk

fk.place_labels(
    ax,
    [
        {"label": "Benzene", "points": (0.745, 1.40)},
        {"label": "Peptide", "points": [(0.930, 4.60), (0.945, 4.20)]},
    ],
    fontsize=7.2,
    reserved=[legend],
)
```

`place_labels` tries ring positions around the anchor and then a grid over the
axes. A candidate is rejected if its bounding box intersects any marker,
connector, error bar, bar patch, legend, reserved region or previously placed
label. If no inside position passes, it falls back to a leader-line callout.
Pass every point of a group so the anchor and the collision set are correct.

Threshold labels and "no saving" notes are text too: place them in a free
margin and offset them at least 2 pt from the line they describe.

### 6. Audit, then export

```python
qa = fk.save(fig, "output", "Fig2b", width_mm=89)
```

`fk.save` draws the figure once, audits text vs marks/lines/text and page
edges, and raises an error instead of publishing a colliding file. It writes
PDF, 600 dpi PNG, SVG, `_qa.json` and `_qa.md`.

Then confirm the exported PDF:

```bash
python3 scripts/qa_figure.py output/Fig2b.pdf --min-pt 5
```

Report the canvas size, reading width, minimum font size, collision count and
data row count. Do not call a figure submission-ready if the audit was skipped.

### 7. Deliver

Hand over the vector PDF, the 600 dpi PNG, the SVG and the QA report together.
Keep the plotting script next to the outputs so the figure can be rerun from
source data.

## Failure conditions

- Text touching a marker, connector or error bar: move the label; do not shrink
  the type below 5 pt and do not delete the mark.
- A legend covering data: move it outside the axes or reserve space for it.
- Missing systems or dropped rows: stop and report the discrepancy.
- A statistical annotation with no test behind it: remove it.
- A figure that only looks right on screen but changes at 89 mm: rebuild at the
  final width, not scale down afterwards.

## References

- [references/figure-contract.md](references/figure-contract.md) — five-point
  contract, evidence-chain template and an optional computational checklist.
- [examples/make_advanced_gallery.py](examples/make_advanced_gallery.py) —
  synthetic chord, Sankey, network, split violin, ridgeline, bubble matrix,
  streamgraph, 3D bar, GO treemap, clustered bubble heatmap, province map and
  radial bar examples.
