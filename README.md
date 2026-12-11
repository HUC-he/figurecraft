# FigureCraft（图匠）

Submission-ready figures for SCI papers across experimental, computational and
engineering fields. FigureCraft builds every figure at its final print width
and refuses to export one whose labels touch the data.

![FigureCraft showcase](docs/showcase.png)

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
- **Honest statistics.** No bands, stars or p-values that the analysis did not
  produce; error-bar quantities must be named.
- **Hard QA gate.** PDF, 600 dpi PNG, SVG and a QA report with collision count,
  minimum font size, canvas size and data metadata.

## Install

```bash
git clone https://github.com/HUC-he/figurecraft.git ~/.codex/skills/figurecraft
```

Codex discovers the skill automatically. Invoke it explicitly with
`$figurecraft` or just ask for a paper figure.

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

## Layout

```text
figurecraft/
├── SKILL.md
├── agents/openai.yaml
├── scripts/figkit.py
├── scripts/qa_figure.py
├── references/figure-contract.md
├── examples/make_showcase.py
└── docs/showcase.png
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
