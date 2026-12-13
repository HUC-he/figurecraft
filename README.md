# FigureCraft（图匠）

<div align="center">

**Publication figures should not fail at the last millimetre.**

FigureCraft builds SCI figures at their final print width, places data labels
against real geometry, and refuses to export a figure whose text collides with
the evidence.

[![GitHub stars](https://img.shields.io/github/stars/HUC-he/figurecraft?style=social)](https://github.com/HUC-he/figurecraft)
[![License](https://img.shields.io/github/license/HUC-he/figurecraft)](https://github.com/HUC-he/figurecraft/blob/main/LICENSE)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB)](https://www.python.org/)
[![Collision QA](https://img.shields.io/badge/QA-collision--safe-1B7837)](https://github.com/HUC-he/figurecraft#the-one-rule)
[![SCI figures](https://img.shields.io/badge/use-SCI%20figures-2166AC)](https://github.com/HUC-he/figurecraft#advanced-gallery)

[Quick start](#quick-start) · [Figure gallery](#advanced-gallery) · [Palettes](#palette-gallery) · [Contribute](#contributing)

</div>

FigureCraft is an open-source, Matplotlib-native figure workflow for papers,
theses, reports and graphical summaries in experimental, computational,
engineering and biomedical research.

It combines four things that are usually handled separately: final-size journal
layouts, geometry-aware labels, reusable paper palettes and a hard export gate
that checks collisions before PDF, PNG and SVG are written.

If FigureCraft saves you one re-export, one reviewer comment or one late-night
alignment fix, **please star the repository** so the next researcher can find
it: [⭐ Star FigureCraft](https://github.com/HUC-he/figurecraft).

If you have any problems, please contact with me. shiyuhe1@163.com

![FigureCraft showcase](docs/showcase.png)

<table>
  <tr>
    <td width="50%" align="center">
      <img src="docs/advanced/network.png" alt="Complex network analysis graph"><br>
      <sub>Communities, hubs and bridging links</sub>
    </td>
    <td width="50%" align="center">
      <img src="docs/advanced/sankey.png" alt="Sankey diagram"><br>
      <sub>Staged flows without stacked boxes</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <img src="docs/advanced/chord.png" alt="Chord diagram"><br>
      <sub>Directed category exchange</sub>
    </td>
    <td width="50%" align="center">
      <img src="docs/advanced/ridgeline.png" alt="Ridgeline plot"><br>
      <sub>Many distributions, one shared scale</sub>
    </td>
  </tr>
</table>

## What it solves

Most plotting libraries stop when a chart appears on screen. A paper figure has
to survive a longer chain: an 89 mm column, a 7 pt label, an error bar, a
legend, a grayscale printer and a reviewer zooming into the PDF.

FigureCraft treats that entire chain as part of the figure:

- **Print-first layout.** Start from the final 89, 120 or 183 mm width instead
  of shrinking a desktop canvas afterwards.
- **Geometry-aware labels.** Candidate positions are tested against markers,
  connectors, error bars, bars, legends and other text.
- **Redundant encodings.** Colour is paired with shape, line style or a direct
  label; rainbow ramps are not the default.
- **Honest statistics.** Do not draw a band, star or significance mark unless
  the analysis produced it.
- **One export contract.** Every example writes vector PDF, 600 dpi PNG, SVG,
  a QA report and reproducible plotting code.

## Choose your figure

| Reader question | Figure | Why it works |
| --- | --- | --- |
| How do categories exchange flow? | [Chord](#chord-diagram) | Circular layout keeps relationships compact |
| Where do units split across stages? | [Sankey](#sankey-diagram) | Ribbon width makes flow loss and transfer visible |
| Which groups form modules and bridges? | [Network](#network-analysis-graph) | Communities, hubs and cross-links share one view |
| How do two groups differ by condition? | [Split violin](#split-violin) | Distribution shape is retained on a shared scale |
| How do many distributions differ? | [Ridgeline](#ridgeline-plot) | Dense comparison without dozens of tiny boxplots |
| Which condition wins on several metrics? | [Bubble matrix](#bubble-matrix) | Size and colour encode two quantities per cell |
| How does composition evolve? | [Streamgraph](#streamgraph) | Continuous trends replace a sequence of pie charts |
| How do two categorical axes combine? | [3D bars](#3d-bar-chart) | Height makes the condition-by-metric grid explicit |
| How are enriched GO terms organised? | [GO treemap](#go-enrichment-treemap) | Area encodes count and colour encodes significance |
| Which rows and columns form clusters? | [Clustered bubbles](#hierarchically-clustered-bubble-heatmap) | Linkage order plus two encodings per cell |
| Where is the response spatially concentrated? | [Province map](#china-province-heatmap) | Geographic pattern at a glance |
| How do many radial scores compare? | [Radial bars](#radial-bar-chart) | Circular layout for compact multi-group comparison |

The repository includes sixteen reproducible chart types in total: scatter,
curve, bar, correlation heatmap, chord, Sankey, network, split violin,
ridgeline, bubble matrix, streamgraph, 3D bar, GO treemap, clustered bubble
heatmap, province heatmap and radial bars.

## Why FigureCraft

| Typical plotting script | FigureCraft |
| --- | --- |
| Designed on screen, shrunk later | Built at final journal width |
| Labels adjusted by eye | Candidate placement checked against geometry |
| PNG only | PDF + 600 dpi PNG + SVG + QA report |
| Legend covers the data | Legend becomes a reserved obstacle |
| Decoration first | Claim, evidence chain and review risk first |

## The one rule

Direct labels are placed against real geometry. Candidate positions are checked
against scatter marks, connector lines, error bars, bars, legends and other
text. If nothing inside the axes is free, the label moves to a margin and gets
a leader line. `figkit.save` audits the finished canvas and raises an error
instead of publishing a colliding figure.

## What it does

- **Figure contract first.** Claim, evidence chain, archetype, export contract
  and review risk are written before plotting.
- **Journal widths.** 89 mm single column, 120 mm intermediate, 183 mm double
  column. Arial, 7 pt ticks, 8 pt axis labels, 0.6 pt spines, no grid.
- **Collision-safe labels.** `place_labels` handles ring and grid candidates,
  leader lines, reserved legends and group anchors.
- **Advanced chart gallery.** Chord, Sankey, network, split violin, ridgeline,
  bubble matrix, streamgraph, 3D bars, GO treemap, clustered bubble heatmap,
  province map and radial bars demonstrate the same layout rules far beyond
  bar and line charts.
- **Paper palettes.** Four restrained six-colour sets are included for figures,
  slides and graphical abstracts.
- **Honest statistics.** No bands, stars or p-values that the analysis did not
  produce; error-bar quantities must be named.
- **Hard QA gate.** PDF, 600 dpi PNG, SVG and a QA report with collision count,
  minimum font size, canvas size and data metadata.

## Install

```bash
git clone https://github.com/HUC-he/figurecraft.git ~/.codex/skills/figurecraft
python3 -m pip install -r ~/.codex/skills/figurecraft/requirements.txt
```

Codex discovers the skill automatically. Invoke it explicitly with
`$figurecraft` or just ask for a paper figure.

The base renderer needs Python 3.10+, NumPy and Matplotlib. Hierarchical
clustering examples also use SciPy; PDF inspection uses PyMuPDF.

## Quick start

```python
import sys
from pathlib import Path

sys.path.insert(0, str(Path.home() / ".codex/skills/figurecraft/scripts"))
import figkit as fk

fk.setup()
fig, axs = fk.figure("single", 95, 1, 1)
ax = axs[0, 0]

ax.plot([0.74, 0.86, 0.95], [1.4, 2.3, 4.6], "o", color=fk.BLUE, ls="none")
ax.set_xlabel("Correlation")
ax.set_ylabel("Calls saved (×)")

fk.place_labels(
    ax,
    [
        {"label": "Benzene", "points": (0.74, 1.4)},
        {"label": "Peptide", "points": (0.95, 4.6)},
    ],
    min_gap_pt=24,
)

qa = fk.save(fig, "output", "demo", width_mm=89)
print(qa["collisions"])
```

## Showcase

The four panels below are generated from synthetic data with a fixed seed:
scatter with leader lines, curves with confidence intervals and a threshold,
bars with individual points and values, and an annotated correlation matrix.

```bash
python3 examples/make_showcase.py
python3 scripts/qa_figure.py docs/showcase.pdf
```

## Advanced gallery

All twelve advanced examples use synthetic data with the fixed seed `20261212`.
They demonstrate layout and encoding choices, not scientific results. Each
figure is exported at a journal width through `figkit.save`, which checks text
against data marks, lines and other text before writing PDF, 600 dpi PNG and
SVG files.

### Chord diagram

![Chord diagram](docs/advanced/chord.png)

Use a chord diagram when the message is a network of directed flows, co-use,
co-occurrence or transitions among categories. The outer arcs encode category
totals; ribbon width encodes the amount flowing from one category to another.
Labels sit outside the circle so the dense interior remains readable. This is
useful for pathway summaries, category-transfer tables, interactions and
multi-part compositions.

```bash
python3 examples/make_advanced_gallery.py
python3 scripts/qa_figure.py docs/advanced/chord.pdf
```

### Split violin

![Split violin](docs/advanced/split_violin.png)

Use a split violin when two groups must be compared across several conditions
without losing the shape of the distribution. The left and right halves share
the same vertical scale; individual observations remain visible as jittered
marks, and the short horizontal bars mark medians. The example deliberately
does not draw stars or p-values because no hypothesis test was performed.

```bash
python3 scripts/qa_figure.py docs/advanced/split_violin.pdf
```

### Bubble matrix

![Bubble matrix](docs/advanced/bubble_matrix.png)

Use a bubble matrix when every row-by-column cell carries two quantities.
Bubble area encodes effect magnitude, while fill colour encodes a signed score.
The size and colour channels provide redundant encoding, so the matrix remains
readable when printed in grayscale. Put numbers in a table or source-data file,
not inside every bubble, when the grid is dense.

```bash
python3 scripts/qa_figure.py docs/advanced/bubble_matrix.pdf
```

### Streamgraph

![Streamgraph](docs/advanced/streamgraph.png)

Use a streamgraph to show how a normalized composition changes through time or
across ordered conditions. Vertical thickness encodes the composition at each
point, while the centred baseline makes broad shifts easier to follow than a
sequence of pie charts. End labels identify components directly; the curves
remain uncluttered.

```bash
python3 scripts/qa_figure.py docs/advanced/streamgraph.pdf
```

### Sankey diagram

![Sankey diagram](docs/advanced/sankey.png)

Use a Sankey diagram when units pass through ordered stages and the researcher
must see where they split or merge. Ribbon width encodes flow, and each stage
shows node totals with direct labels. Typical uses include cohort flow,
reaction or processing pathways, budget allocation, material streams and
multi-stage screening.

```bash
python3 scripts/qa_figure.py docs/advanced/sankey.pdf
```

### 3D bar chart

![3D bar chart](docs/advanced/bar3d.png)

Use a 3D bar chart only when the grid structure itself is part of the message
and the number of cells is small. Here the two horizontal axes encode condition
and metric, while height encodes the response score. Keep the viewing angle
stable across related panels, and provide a conventional 2D matrix as source
data or supplementary evidence when precise comparisons matter.

```bash
python3 scripts/qa_figure.py docs/advanced/bar3d.pdf
```

### Ridgeline plot

![Ridgeline plot](docs/advanced/ridgeline.png)

Use a ridgeline when many distributions share one x-axis and the reader needs
to compare location, spread and overlap at once. Each ridge is vertically
offset but retains the same scale; labels sit in a reserved left margin rather
than covering the curves. This is a stronger alternative to dozens of tiny
boxplots when distribution shape is the main evidence.

```bash
python3 scripts/qa_figure.py docs/advanced/ridgeline.pdf
```

### Network analysis graph

![Network analysis graph](docs/advanced/network.png)

Use a network graph for relationships, communities, hubs and bridging links.
The advanced example contains four communities, sixteen nodes, curved weighted
within-community edges, ten orange bridging links and a light community halo.
Node colour encodes the module, node area tracks degree, and edge width encodes
link strength. Only representative hubs are labelled; every label is placed
through `place_labels` so it cannot sit on a node or an edge. Dense networks
become unreadable when every node receives a text box, so the legend carries
the global encoding and the labels identify the anchors a reader must follow.

```bash
python3 scripts/qa_figure.py docs/advanced/network.pdf
```

### GO enrichment treemap

![GO enrichment treemap](docs/advanced/treemap_go.png)

Use a treemap when a ranked enrichment table must remain readable without
turning into a fifty-row bar chart. The layout groups terms by ontology branch,
rectangle area encodes gene count, and colour encodes enrichment significance.
Labels are placed only where the tile has enough physical space. For formal GO
analysis, report the enrichment method, background universe and multiple-test
correction in the caption or source data.

```bash
python3 scripts/qa_figure.py docs/advanced/treemap_go.pdf
```

### Hierarchically clustered bubble heatmap

![Hierarchically clustered bubble heatmap](docs/advanced/cluster_bubbles.png)

Use a clustered bubble heatmap when both the cluster order and the magnitude
and sign of every cell matter. Rows and columns are reordered by hierarchical
linkage, a dendrogram shows the column structure, bubble area encodes absolute
z-score, and fill colour encodes the signed value. The source data should still
contain the linkage method, distance metric and exact matrix.

```bash
python3 scripts/qa_figure.py docs/advanced/cluster_bubbles.pdf
```

### China province heatmap

![China province heatmap](docs/advanced/china_map.png)

Use a province map when the geographic pattern is itself part of the evidence.
The demonstration shades 34 administrative regions with synthetic values and
places the South China Sea geometry in a separate inset. Boundary geometry is
provided in `examples/data/china_provinces.geojson` and is reproduced from the
DataV administrative boundary service. It is a demonstration asset, not a
jurisdictional statement; replace it with the map version required by the
target venue before publication.

```bash
python3 scripts/qa_figure.py docs/advanced/china_map.pdf
```

### Radial bar chart

![Radial bar chart](docs/advanced/radial_bars.png)

Use radial bars for a compact comparison of a fixed number of groups when the
circular arrangement itself helps the reader scan categories. Radius encodes
the score and colour separates two predefined groups. Radial labels are omitted
when they would sit on top of the bars; keep a conventional Cartesian version
in the source data when exact ranking matters.

```bash
python3 scripts/qa_figure.py docs/advanced/radial_bars.pdf
```

## Palette gallery

![FigureCraft palette gallery](docs/palettes.png)

Four six-colour palettes are available through `figkit.PALETTES`:

| Palette | Suggested use |
| --- | --- |
| Ocean Coral | General-purpose science figures, comparisons and dashboards |
| Forest Gold | Environmental, biological and sustainability topics |
| Plum Mint | Biomedical, distribution and categorical figures |
| Slate Sunrise | Engineering, computation and multi-panel summaries |

The palettes avoid rainbow ramps and are built to keep dark accents, mid-tones
and light supporting colours in the same family. They are not a substitute for
accessibility testing. Pair colour with marker shape, line style or a direct
label; never make hue the only carrier of meaning.

```python
import figkit as fk

colors = fk.PALETTES["Ocean Coral"]
```

Regenerate all advanced examples and their QA reports with:

```bash
python3 examples/make_advanced_gallery.py
```

## Built for real paper work

FigureCraft is deliberately field-agnostic. The same rules apply when the
evidence is a chemical energy benchmark, a biological response distribution, a
materials screening matrix, a device-efficiency comparison or a computational
cost analysis.

| Research setting | Typical figure |
| --- | --- |
| Computational chemistry and physics | Budget–error curves, parity plots, correlation panels |
| Materials and devices | Multi-condition bubble matrices, stacked trends, benchmark summaries |
| Biology and medicine | Split violins, ridgelines, GO treemaps, clustered heatmaps |
| Engineering and optimisation | Network diagrams, 3D response grids, radial bars |
| Geoscience and regional analysis | Province heatmaps, spatial response panels |
| Reviews and graphical summaries | Chord diagrams, Sankeys, palettes, concise multi-panel layouts |

The examples are synthetic on purpose: they show the visual grammar without
pretending to be scientific evidence. Replace the data, keep the layout rules.

## The hard QA gate

`figkit.save()` is the difference between a plot and a delivery-ready figure.
Before writing any output it:

1. measures every text block on the final canvas;
2. checks text against scatter marks, connector lines, error bars, bars,
   reserved legends and other text;
3. rejects labels that escape the page;
4. writes PDF, 600 dpi PNG, SVG, `_qa.json` and `_qa.md` only after the audit
   passes.

The examples in this repository all report **zero collisions** and keep every
visible label at **5.8 pt or larger**. The advanced gallery is exported at
120 mm article width; the palette sheet and main showcase are exported at
183 mm double-column width.

## Contributing

Contributions are welcome, especially chart types that are common in
peer-reviewed papers but annoying to make collision-safe:

- add a synthetic, fully seeded example;
- keep the plotting script in `examples/`;
- run the hard QA gate and include the generated QA report;
- document the chart's reading logic and failure modes in this README;
- avoid decorative effects that do not carry information.

Open an issue with a screenshot, target journal width and the encoded quantities
if you want a new example prioritised.

## Support the project

The goal is not a gallery of exotic charts. The goal is to make
collision-safe, submission-ready figure QA the default for **5,000 research
groups**.

If this repository saves time in your next manuscript:

- [star the repository](https://github.com/HUC-he/figurecraft);
- share the gallery with a lab group or methods course;
- open an issue with the chart type you want next;
- contribute a tested example instead of a screenshot-only request.

A focused, reproducible example is more useful than a hundred settings nobody
can rerun.

## Layout

```text
figurecraft/
├── SKILL.md
├── agents/openai.yaml
├── scripts/figkit.py
├── scripts/qa_figure.py
├── requirements.txt
├── references/figure-contract.md
├── examples/make_showcase.py
├── examples/make_advanced_gallery.py
├── examples/data/china_provinces.geojson
├── docs/showcase.png
├── docs/palettes.png
└── docs/advanced/
    ├── chord.png
    ├── split_violin.png
    ├── bubble_matrix.png
    ├── streamgraph.png
    ├── sankey.png
    ├── bar3d.png
    ├── ridgeline.png
    ├── network.png
    ├── treemap_go.png
    ├── cluster_bubbles.png
    ├── china_map.png
    └── radial_bars.png
```

## Credits

FigureCraft was developed after comparing
[Nature Plot Studio](https://github.com/mumdark/nature-plot-studio) and
[academic-figure-skill](https://github.com/TingxiYu/academic-figure-skill).
The journal-width/export discipline and the figure-contract/statistical-risk
review are inspired by those projects. No source code from Nature Plot Studio
was copied; the plotting engine here is an independent implementation.

## License

Apache-2.0. See [LICENSE](LICENSE) and [NOTICE](NOTICE).
