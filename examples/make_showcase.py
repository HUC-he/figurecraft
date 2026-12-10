"""FigureCraft showcase: four common chart types from synthetic data.

Everything here is random data with a fixed seed.  The point is the layout
discipline: direct labels are placed by geometry, not by hand.
"""

from __future__ import annotations

from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import figkit as fk  # noqa: E402

RNG = np.random.default_rng(20261210)


def panel_scatter(ax):
    r = np.sort(RNG.uniform(0.72, 0.97, 12))
    base = 1.2 + 3.6 * (r - 0.72) / 0.25 + RNG.normal(0, 0.18, len(r))
    low = base * RNG.uniform(0.82, 0.95, len(r))
    for x, y1, y2 in zip(r, base, low):
        ax.plot([x, x], [y1, y2], color="#D8D8D8", lw=0.8, zorder=1)
    ax.plot(r, base, "o", color=fk.BLUE, ms=3.4, zorder=3)
    ax.plot(r, low, "s", color=fk.RED, ms=2.8, zorder=3)
    ax.set_xlim(0.70, 0.99)
    ax.set_ylim(0.8, 5.4)
    ax.set_xlabel("Proxy–target correlation")
    ax.set_ylabel("Calls saved (×)")
    ax.tick_params(labelsize=7)
    ax.set_title("Scatter with leader lines", pad=5)
    handles = [
        fk.Line2D([], [], marker="o", ls="none", color=fk.BLUE, ms=3.4, label="0.15σ"),
        fk.Line2D([], [], marker="s", ls="none", color=fk.RED, ms=2.8, label="0.10σ"),
    ]
    leg = ax.legend(handles=handles, loc="upper left", handletextpad=0.35, labelspacing=0.3)

    order = np.argsort(base)
    picks = {"Low edge": order[0], "Middle": order[len(order) // 2], "Top": order[-1]}
    labels = [
        {"label": name, "points": (r[i], base[i])} for name, i in picks.items()
    ]
    fk.place_labels(ax, labels, fontsize=6.8, reserved=[leg], min_gap_pt=30)


def panel_curves(ax):
    budget = np.array([8, 12, 16, 24, 40, 64, 96], dtype=float)
    slow = 0.95 / np.sqrt(budget) + 0.012
    fast = 0.55 / np.sqrt(budget) + 0.006
    err_s = np.abs(0.05 * slow + RNG.normal(0, 0.004, len(budget)))
    err_f = np.abs(0.05 * fast + RNG.normal(0, 0.002, len(budget)))
    ax.errorbar(
        budget, slow, yerr=err_s, color=fk.GRAY, ls=(0, (4, 2)), marker="o",
        mfc="white", ms=3.2, lw=1.0, elinewidth=0.55, capsize=1.4, label="SRS",
    )
    ax.errorbar(
        budget, fast, yerr=err_f, color=fk.BLUE, ls="-", marker="s", ms=2.9,
        lw=1.1, elinewidth=0.55, capsize=1.4, label="Proxy + linear",
    )
    ax.axhline(0.15, color=fk.LIGHT_GRAY, lw=0.6, ls=(0, (2, 2)), zorder=0)
    ax.text(103, 0.157, "0.15σ", ha="right", va="bottom", fontsize=6.3, color=fk.GRAY)
    ax.set_xscale("log")
    ax.set_xlim(7, 112)
    ax.set_ylim(0, 0.42)
    ax.set_xticks([8, 16, 24, 40, 64, 96])
    ax.set_xticklabels(["8", "16", "24", "40", "64", "96"])
    ax.minorticks_off()
    ax.set_xlabel("DFT calls per block")
    ax.set_ylabel("RMSE / σ$_y$")
    ax.set_title("Curves, CI and threshold", pad=5)

    fk.place_labels(
        ax,
        [
            {"label": "SRS", "points": (budget[-1], slow[-1])},
            {"label": "Proxy", "points": (budget[-1], fast[-1])},
        ],
        fontsize=6.8,
        min_gap_pt=18,
    )


def panel_bars(ax):
    categories = ["A", "B", "C", "D"]
    methods = [("Method 1", fk.BLUE), ("Method 2", fk.TEAL)]
    x = np.arange(len(categories))
    width = 0.34
    top = 0.0
    for k, (name, color) in enumerate(methods):
        height = RNG.uniform(2.2, 5.2, len(categories))
        err = RNG.uniform(0.2, 0.45, len(categories))
        pos = x + (k - 0.5) * width
        ax.bar(pos, height, width=width * 0.86, color=color, alpha=0.85, lw=0, zorder=2)
        ax.errorbar(pos, height, yerr=err, fmt="none", ecolor=fk.INK, elinewidth=0.6, capsize=1.6, zorder=4)
        for xi, hi, ei in zip(pos, height, err):
            pts = hi + RNG.normal(0, ei * 0.35, 6)
            ax.plot(
                xi + RNG.uniform(-0.05, 0.05, 6), pts, "o",
                ms=1.6, color=fk.INK, alpha=0.55, zorder=5,
            )
            top = max(top, float(np.max(pts) + ei))
            ax.text(xi, hi + ei + 0.12, f"{hi:.1f}", ha="center", va="bottom", fontsize=6.0)
    ax.set_xticks(x)
    ax.set_xticklabels(categories)
    ax.set_ylim(0, top + 0.45)
    ax.set_ylabel("Score (a.u.)")
    ax.set_title("Bars with points and values", pad=5)
    handles = [
        fk.Line2D([], [], color=c, lw=5, alpha=0.85, label=n) for n, c in methods
    ]
    ax.legend(handles=handles, loc="upper left", ncol=2, handlelength=1.2, columnspacing=0.9)


def panel_matrix(ax, fig):
    z = RNG.normal(size=(240, 6))
    corr = np.corrcoef(z, rowvar=False)
    im = ax.imshow(corr, cmap="RdBu_r", vmin=-1, vmax=1)
    names = ["E", "F", "G", "H", "I", "J"]
    ax.set_xticks(range(6))
    ax.set_yticks(range(6))
    ax.set_xticklabels(names, fontsize=6.5)
    ax.set_yticklabels(names, fontsize=6.5)
    ax.tick_params(length=0)
    for i in range(6):
        for j in range(6):
            value = corr[i, j]
            ax.text(
                j, i, f"{value:.2f}", ha="center", va="center", fontsize=5.8,
                color="white" if abs(value) > 0.6 else fk.INK,
            )
    ax.set_title("Correlation matrix", pad=5)
    cbar = fig.colorbar(im, ax=ax, fraction=0.045, pad=0.03)
    cbar.set_label("Pearson r", fontsize=7)
    cbar.ax.tick_params(labelsize=6.5, length=2)


def main():
    fk.setup(base_size=7.0)
    fig, axs = fk.figure("double", 150, 2, 2)
    fig.subplots_adjust(left=0.075, right=0.88, bottom=0.09, top=0.94, wspace=0.30, hspace=0.38)

    panel_scatter(axs[0, 0])
    panel_curves(axs[0, 1])
    panel_bars(axs[1, 0])
    panel_matrix(axs[1, 1], fig)

    for ax, tag in zip(np.ravel(axs), ["(a)", "(b)", "(c)", "(d)"]):
        fk.panel_tag(ax, tag, x=-0.14, y=1.04)

    out = ROOT / "docs"
    qa = fk.save(fig, out, "showcase", width_mm=183, metadata={"data": "synthetic, seed 20261210"})
    print(qa["collisions"])


if __name__ == "__main__":
    main()
