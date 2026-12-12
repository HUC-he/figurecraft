"""FigureCraft advanced gallery.

Four chart types that are common in high-impact papers but easy to make
illegible: a chord diagram, split violins, a bubble matrix and a streamgraph.
All values are synthetic and use a fixed seed.  The figures demonstrate
layout and encoding choices, not scientific results.
"""

from __future__ import annotations

import json
from pathlib import Path
import shutil
import sys
import textwrap

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, Normalize, to_rgb
from matplotlib.collections import LineCollection, PatchCollection
from matplotlib.lines import Line2D
from matplotlib.patches import Circle, PathPatch, Polygon, Rectangle, Wedge
from matplotlib.path import Path as MplPath
from scipy.cluster.hierarchy import dendrogram, linkage

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import figkit as fk  # noqa: E402

RNG = np.random.default_rng(20261212)
OUT = ROOT / "docs" / "advanced"
SYNTHETIC = "Synthetic demonstration data (fixed seed 20261212); not a scientific result."


def _save(fig, stem: str, width_mm: float, title: str, description: str) -> None:
    qa = fk.save(
        fig,
        OUT,
        stem,
        width_mm=width_mm,
        metadata={
            "data": "synthetic",
            "seed": 20261212,
            "title": title,
            "description": description,
        },
    )
    shutil.copy2(OUT / f"{stem}_600dpi.png", OUT / f"{stem}.png")
    print(f"{stem}: collisions={len(qa['collisions'])}, min_font={qa['min_font_pt']}")


def _arc_points(a0: float, a1: float, radius: float, n: int = 50):
    theta = np.linspace(a0, a1, n)
    return radius * np.cos(theta), radius * np.sin(theta)


def _ribbon_path(a0, a1, b0, b1, radius=0.93):
    """Build a filled cubic ribbon between two arcs."""
    n = 28
    ta = np.linspace(a0, a1, n)
    tb = np.linspace(b0, b1, n)
    p0 = np.array([radius * np.cos(a0), radius * np.sin(a0)])
    p1 = np.array([radius * np.cos(a1), radius * np.sin(a1)])
    q0 = np.array([radius * np.cos(b0), radius * np.sin(b0)])
    q1 = np.array([radius * np.cos(b1), radius * np.sin(b1)])

    # Slightly bowed controls keep ribbons from collapsing onto one another.
    c1 = p1 * 0.34
    c2 = q1 * 0.34
    c3 = q0 * 0.34
    c4 = p0 * 0.34
    vertices = [p0, p1]
    codes = [MplPath.MOVETO, MplPath.LINETO]
    # Arc endpoint p1 to q1.
    vertices += [c1, c2, q1]
    codes += [MplPath.CURVE4] * 3
    # Target arc q1 to q0.
    for t in tb[::-1][1:]:
        vertices.append([radius * np.cos(t), radius * np.sin(t)])
        codes.append(MplPath.LINETO)
    # Target q0 back to source p0.
    vertices += [c3, c4, p0]
    codes += [MplPath.CURVE4] * 3
    # Source arc p0 back to p1.
    for t in ta[1:]:
        vertices.append([radius * np.cos(t), radius * np.sin(t)])
        codes.append(MplPath.LINETO)
    vertices.append(p0)
    codes.append(MplPath.CLOSEPOLY)
    return MplPath(np.asarray(vertices), codes)


def draw_chord() -> None:
    labels = ["Immune", "Neural", "Metabolic", "Vascular", "Stromal", "Other"]
    flows = np.array(
        [
            [0, 22, 10, 6, 4, 3],
            [7, 0, 15, 7, 4, 2],
            [5, 9, 0, 18, 7, 3],
            [4, 5, 14, 0, 11, 4],
            [2, 3, 8, 10, 0, 16],
            [4, 2, 4, 6, 14, 0],
        ],
        dtype=float,
    )
    colors = fk.PALETTES["Ocean Coral"]
    totals = flows.sum(axis=0) + flows.sum(axis=1)
    gap = np.deg2rad(5.0)
    span = 2 * np.pi - gap * len(labels)
    wedges = span * totals / totals.sum()
    starts, stops, mids = [], [], []
    cursor = np.pi / 2
    for width in wedges:
        starts.append(cursor)
        stops.append(cursor - width)
        mids.append(cursor - width / 2)
        cursor -= width + gap

    fk.setup(base_size=7.0)
    fig, axs = fk.figure("1.5", 116, 1, 1)
    ax = axs[0, 0]
    fig.subplots_adjust(left=0.01, right=0.99, bottom=0.08, top=0.86)
    ax.set_aspect("equal")
    ax.set_xlim(-1.44, 1.44)
    ax.set_ylim(-1.35, 1.38)
    ax.axis("off")

    # One chord per directed flow.  The flow order is deterministic.
    src_cursor = starts.copy()
    dst_cursor = starts.copy()
    for i in range(len(labels)):
        for j in range(len(labels)):
            value = flows[i, j]
            if value <= 0:
                continue
            src_w = wedges[i] * value / flows[i].sum()
            dst_w = wedges[j] * value / flows[:, j].sum()
            a0, a1 = src_cursor[i], src_cursor[i] - src_w
            b0, b1 = dst_cursor[j], dst_cursor[j] - dst_w
            src_cursor[i] = a1
            dst_cursor[j] = b1
            path = _ribbon_path(a0, a1, b0, b1)
            ax.add_patch(
                PathPatch(
                    path,
                    facecolor=colors[i],
                    edgecolor="none",
                    alpha=0.34 + 0.22 * value / flows.max(),
                    zorder=1,
                )
            )

    for i, (label, c, s, e, a) in enumerate(zip(labels, colors, starts, stops, mids)):
        ax.add_patch(
            Wedge(
                (0, 0),
                1.0,
                np.rad2deg(e),
                np.rad2deg(s),
                width=0.12,
                facecolor=c,
                edgecolor="white",
                linewidth=0.8,
                zorder=4,
            )
        )
        lx, ly = 1.23 * np.cos(a), 1.23 * np.sin(a)
        ha = "left" if np.cos(a) >= 0 else "right"
        ax.text(
            lx,
            ly,
            f"{label}\n{totals[i]:.0f}",
            ha=ha,
            va="center",
            fontsize=7.2,
            color=fk.INK,
            linespacing=1.18,
        )

    ax.set_title("Directed flow between categories", pad=4, fontsize=8.4)
    fig.text(
        0.5,
        0.035,
        SYNTHETIC,
        ha="center",
        va="center",
        fontsize=6.4,
        color=fk.GRAY,
    )
    _save(
        fig,
        "chord",
        120,
        "Chord diagram",
        "Node arcs encode category totals; ribbon width encodes directed flow.",
    )
    plt.close(fig)


def draw_split_violin() -> None:
    fk.setup(base_size=7.0)
    fig, axs = fk.figure("1.5", 82, 1, 1)
    ax = axs[0, 0]
    fig.subplots_adjust(left=0.14, right=0.98, bottom=0.19, top=0.76)
    conditions = ["Baseline", "Treatment", "Combined", "Washout"]
    x = np.arange(len(conditions))
    colors = (fk.PALETTES["Plum Mint"][1], fk.PALETTES["Forest Gold"][4])

    y_grid = np.linspace(0.0, 8.0, 240)
    for idx, xpos in enumerate(x):
        shift = [0.0, 0.8, 1.7, -0.5][idx]
        a = np.clip(RNG.normal(3.6 + shift, 1.05, 72), 0.1, 7.6)
        b = np.clip(RNG.normal(4.5 + 0.7 * shift, 1.25, 72), 0.1, 7.8)
        dens_a = _kde(y_grid, a)
        dens_b = _kde(y_grid, b)
        dens_a = 0.34 * dens_a / dens_a.max()
        dens_b = 0.34 * dens_b / dens_b.max()
        ax.fill_betweenx(
            y_grid,
            xpos,
            xpos - dens_a,
            facecolor=colors[0],
            edgecolor="none",
            alpha=0.72,
            zorder=2,
        )
        ax.fill_betweenx(
            y_grid,
            xpos,
            xpos + dens_b,
            facecolor=colors[1],
            edgecolor="none",
            alpha=0.72,
            zorder=2,
        )
        ax.plot(
            xpos - 0.04 - RNG.uniform(0, 0.10, len(a)),
            a,
            "o",
            ms=1.45,
            mfc="white",
            mec=colors[0],
            mew=0.35,
            alpha=0.70,
            zorder=3,
        )
        ax.plot(
            xpos + 0.04 + RNG.uniform(0, 0.10, len(b)),
            b,
            "s",
            ms=1.35,
            mfc="white",
            mec=colors[1],
            mew=0.35,
            alpha=0.70,
            zorder=3,
        )
        ax.plot([xpos - 0.30, xpos], [np.median(a)] * 2, color=colors[0], lw=1.5, zorder=4)
        ax.plot([xpos, xpos + 0.30], [np.median(b)] * 2, color=colors[1], lw=1.5, zorder=4)

    ax.set_xlim(-0.55, len(conditions) - 0.45)
    ax.set_ylim(0, 8)
    ax.set_xticks(x)
    ax.set_xticklabels(conditions)
    ax.set_ylabel("Response (a.u.)")
    ax.set_title("Distribution shift across conditions", pad=22, fontsize=8.4)
    handles = [
        Rectangle((0, 0), 1, 1, facecolor=colors[0], edgecolor="none", alpha=0.75, label="Group A"),
        Rectangle((0, 0), 1, 1, facecolor=colors[1], edgecolor="none", alpha=0.75, label="Group B"),
    ]
    ax.legend(
        handles=handles,
        loc="lower center",
        bbox_to_anchor=(0.5, 1.02),
        ncol=2,
        frameon=False,
        handlelength=1.2,
        columnspacing=1.5,
    )
    fig.text(
        0.5,
        0.045,
        SYNTHETIC,
        ha="center",
        va="center",
        fontsize=6.4,
        color=fk.GRAY,
    )
    _save(
        fig,
        "split_violin",
        120,
        "Split violin",
        "Left and right halves show two groups; dots preserve individual observations; bars mark medians.",
    )
    plt.close(fig)


def _kde(y, values, bandwidth=None):
    values = np.asarray(values, dtype=float)
    if bandwidth is None:
        std = values.std(ddof=1)
        iqr = np.subtract(*np.percentile(values, [75, 25]))
        bandwidth = 0.9 * min(std, iqr / 1.34) * len(values) ** (-1 / 5)
        bandwidth = max(bandwidth, 0.12)
    z = (y[:, None] - values[None, :]) / bandwidth
    return np.exp(-0.5 * z**2).sum(axis=1) / (len(values) * bandwidth * np.sqrt(2 * np.pi))


def draw_bubble_matrix() -> None:
    fk.setup(base_size=7.0)
    fig, axs = fk.figure("1.5", 87, 1, 1)
    ax = axs[0, 0]
    fig.subplots_adjust(left=0.17, right=0.82, bottom=0.27, top=0.78)
    columns = ["C1", "C2", "C3", "C4", "C5"]
    rows = ["Yield", "Selectivity", "Stability", "Recovery", "Cost"]
    effect = np.array(
        [
            [0.29, 0.72, 0.48, 0.91, 0.67],
            [0.63, 0.36, 0.82, 0.55, 0.27],
            [0.41, 0.58, 0.33, 0.74, 0.86],
            [0.76, 0.43, 0.61, 0.39, 0.52],
            [0.34, 0.67, 0.78, 0.46, 0.61],
        ]
    )
    score = np.array(
        [
            [-0.55, 0.48, 0.08, 0.91, 0.62],
            [0.66, -0.18, 0.77, 0.24, -0.52],
            [0.20, 0.42, -0.39, 0.69, 0.83],
            [0.73, 0.12, 0.51, -0.27, 0.28],
            [-0.64, 0.58, 0.71, 0.05, 0.44],
        ]
    )
    cmap = LinearSegmentedColormap.from_list(
        "figurecraft_div",
        [fk.PALETTES["Plum Mint"][2], "#F7F4EC", fk.PALETTES["Ocean Coral"][1]],
    )
    xg, yg = np.meshgrid(np.arange(len(columns)), np.arange(len(rows)))
    xs = xg.ravel()
    ys = yg.ravel()
    sizes = 24 + 360 * effect.ravel() ** 1.25
    sc = ax.scatter(
        xs,
        ys,
        s=sizes,
        c=score.ravel(),
        cmap=cmap,
        norm=Normalize(-1, 1),
        edgecolor="white",
        linewidth=0.55,
        zorder=3,
    )
    for ypos in range(len(rows)):
        ax.axhline(ypos, color="#E7E7E7", lw=0.45, zorder=0)
    for xpos in range(len(columns)):
        ax.axvline(xpos, color="#E7E7E7", lw=0.45, zorder=0)
    ax.set_xticks(range(len(columns)))
    ax.set_yticks(range(len(rows)))
    ax.set_xticklabels(columns)
    ax.set_yticklabels(rows)
    ax.set_xlim(-0.55, len(columns) - 0.45)
    ax.set_ylim(len(rows) - 0.45, -0.55)
    ax.tick_params(length=0)
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.set_xlabel("Condition")
    ax.set_title("Multi-metric response matrix", pad=8, fontsize=8.4)
    fig.text(
        0.50,
        0.895,
        "Bubble area: low  →  high",
        ha="center",
        va="center",
        fontsize=6.8,
        color=fk.GRAY,
    )

    cbar = fig.colorbar(sc, ax=ax, fraction=0.055, pad=0.045)
    cbar.set_label("Signed score", fontsize=7.2)
    cbar.ax.tick_params(labelsize=6.5, length=2)
    cbar.outline.set_linewidth(0.5)

    fig.text(
        0.5,
        0.035,
        SYNTHETIC,
        ha="center",
        va="center",
        fontsize=6.2,
        color=fk.GRAY,
    )
    _save(
        fig,
        "bubble_matrix",
        120,
        "Bubble matrix",
        "Bubble size encodes effect magnitude; fill colour encodes signed direction.",
    )
    plt.close(fig)


def _smooth(values, window=5):
    padded = np.pad(values, (window // 2, window // 2), mode="edge")
    kernel = np.ones(window) / window
    return np.convolve(padded, kernel, mode="valid")


def draw_streamgraph() -> None:
    fk.setup(base_size=7.0)
    fig, axs = fk.figure("1.5", 82, 1, 1)
    ax = axs[0, 0]
    fig.subplots_adjust(left=0.13, right=0.81, bottom=0.20, top=0.82)
    x = np.arange(12, dtype=float)
    x_dense = np.linspace(x.min(), x.max(), 400)
    components = ["A", "B", "C", "D", "E"]
    base = np.array(
        [
            [1.0, 1.1, 1.2, 1.1, 1.0, 1.2, 1.4, 1.6, 1.7, 1.9, 2.0, 2.1],
            [0.8, 0.9, 1.1, 1.4, 1.8, 2.1, 2.3, 2.2, 1.9, 1.6, 1.4, 1.2],
            [1.4, 1.5, 1.4, 1.2, 1.0, 0.9, 0.8, 0.9, 1.1, 1.4, 1.6, 1.7],
            [0.6, 0.8, 1.0, 1.1, 1.3, 1.4, 1.5, 1.7, 1.9, 1.8, 1.7, 1.6],
            [1.1, 1.0, 0.9, 0.9, 1.0, 1.2, 1.1, 1.0, 1.1, 1.2, 1.3, 1.5],
        ]
    )
    noisy = base + RNG.normal(0, 0.035, base.shape)
    smooth = np.vstack([_smooth(row) for row in noisy])
    dense = np.vstack([np.interp(x_dense, x, row) for row in smooth])
    dense = np.vstack([_smooth(row, window=25) for row in dense])
    dense = np.clip(dense, 0.1, None)
    dense /= dense.sum(axis=0, keepdims=True)
    baseline = -0.5
    cumulative = np.cumsum(dense, axis=0)
    colors = fk.PALETTES["Slate Sunrise"]
    for idx, name in enumerate(components):
        lower = baseline if idx == 0 else baseline + cumulative[idx - 1]
        upper = baseline + cumulative[idx]
        ax.fill_between(x_dense, lower, upper, facecolor=colors[idx], edgecolor="white", linewidth=0.35, alpha=0.92)

    final = baseline + cumulative[:, -1]
    label_y = final - dense[:, -1] / 2
    for name, color, ypos in zip(components, colors, label_y):
        rgb = np.asarray(to_rgb(color))
        label_color = fk.INK if np.dot(rgb, [0.2126, 0.7152, 0.0722]) > 0.62 else color
        ax.text(
            12.20,
            ypos,
            name,
            color=label_color,
            fontsize=7.1,
            fontweight="bold",
            ha="left",
            va="center",
            clip_on=False,
        )
    ax.set_xlim(-0.3, 13.9)
    ax.set_ylim(-0.56, 0.56)
    ax.set_xticks([0, 2, 4, 6, 8, 10, 11])
    ax.set_xticklabels(["0", "2", "4", "6", "8", "10", "11"])
    ax.set_yticks([])
    ax.set_xlabel("Time / condition")
    ax.set_ylabel("Centered composition")
    ax.set_title("Composition changes over time", pad=7, fontsize=8.4)
    fig.text(
        0.47,
        0.045,
        SYNTHETIC,
        ha="center",
        va="center",
        fontsize=6.4,
        color=fk.GRAY,
    )
    _save(
        fig,
        "streamgraph",
        120,
        "Streamgraph",
        "Vertical thickness encodes normalized composition at each time point.",
    )
    plt.close(fig)


def _sankey_ribbon(x0, x1, y00, y01, y10, y11, color):
    """Cubic ribbon between two vertical node segments."""
    bend = (x1 - x0) * 0.48
    vertices = [
        (x0, y00),
        (x0 + bend, y00),
        (x1 - bend, y10),
        (x1, y10),
        (x1, y11),
        (x1 - bend, y11),
        (x0 + bend, y01),
        (x0, y01),
        (x0, y00),
    ]
    codes = [
        MplPath.MOVETO,
        MplPath.CURVE4,
        MplPath.CURVE4,
        MplPath.CURVE4,
        MplPath.LINETO,
        MplPath.CURVE4,
        MplPath.CURVE4,
        MplPath.CURVE4,
        MplPath.CLOSEPOLY,
    ]
    return PathPatch(
        MplPath(np.asarray(vertices), codes),
        facecolor=color,
        edgecolor="none",
        alpha=0.48,
        zorder=1,
    )


def draw_sankey() -> None:
    fk.setup(base_size=7.0)
    fig, axs = fk.figure("1.5", 91, 1, 1)
    ax = axs[0, 0]
    fig.subplots_adjust(left=0.08, right=0.92, bottom=0.20, top=0.80)

    stages = [
        {"names": ["Control", "Treated"], "totals": [44, 56], "x": 0.07},
        {"names": ["Low", "Mid", "High"], "totals": [31, 39, 30], "x": 0.50},
        {"names": ["Responder", "Non-response"], "totals": [63, 37], "x": 0.93},
    ]
    stage_colors = [
        [fk.PALETTES["Plum Mint"][1], fk.PALETTES["Plum Mint"][2]],
        [
            fk.PALETTES["Forest Gold"][2],
            fk.PALETTES["Forest Gold"][3],
            fk.PALETTES["Forest Gold"][4],
        ],
        [fk.PALETTES["Ocean Coral"][2], fk.PALETTES["Ocean Coral"][5]],
    ]
    node_w = 0.026
    usable = 0.87
    coords = []
    for stage, colors in zip(stages, stage_colors):
        totals = np.asarray(stage["totals"], dtype=float)
        heights = usable * totals / totals.sum()
        gap = (1 - usable) / max(1, len(totals) - 1)
        group_height = heights.sum() + gap * (len(totals) - 1)
        y = 0.5 - group_height / 2
        rows = []
        for height, color in zip(heights, colors):
            rows.append({"y0": y, "y1": y + height, "color": color})
            y += height + gap
        coords.append(rows)

    flow_a = np.array([[22, 15, 7], [9, 24, 23]], dtype=float)
    flow_b = np.array([[21, 10], [24, 15], [18, 12]], dtype=float)

    source_cursor = [row["y0"] for row in coords[0]]
    middle_target_cursor = [row["y0"] for row in coords[1]]
    for i, row in enumerate(coords[0]):
        for j, value in enumerate(flow_a[i]):
            h = usable * value / 100
            y00 = source_cursor[i]
            y01 = y00 + h
            y10 = middle_target_cursor[j]
            y11 = y10 + h
            ax.add_patch(
                _sankey_ribbon(
                    stages[0]["x"] + node_w / 2,
                    stages[1]["x"] - node_w / 2,
                    y00,
                    y01,
                    y10,
                    y11,
                    row["color"],
                )
            )
            source_cursor[i] = y01
            middle_target_cursor[j] = y11

    middle_cursor = [row["y0"] for row in coords[1]]
    outcome_target_cursor = [row["y0"] for row in coords[2]]
    for i, row in enumerate(coords[1]):
        for j, value in enumerate(flow_b[i]):
            h = usable * value / 100
            y00 = middle_cursor[i]
            y01 = y00 + h
            y10 = outcome_target_cursor[j]
            y11 = y10 + h
            ax.add_patch(
                _sankey_ribbon(
                    stages[1]["x"] + node_w / 2,
                    stages[2]["x"] - node_w / 2,
                    y00,
                    y01,
                    y10,
                    y11,
                    row["color"],
                )
            )
            middle_cursor[i] = y01
            outcome_target_cursor[j] = y11

    for sidx, (stage, rows) in enumerate(zip(stages, coords)):
        for nidx, (name, total, row) in enumerate(
            zip(stage["names"], stage["totals"], rows)
        ):
            ax.add_patch(
                Rectangle(
                    (stage["x"] - node_w / 2, row["y0"]),
                    node_w,
                    row["y1"] - row["y0"],
                    facecolor=row["color"],
                    edgecolor="white",
                    linewidth=0.8,
                    zorder=3,
                )
            )
            ymid = (row["y0"] + row["y1"]) / 2
            if sidx == 0:
                ax.text(
                    stage["x"] - node_w / 2 - 0.012,
                    ymid,
                    f"{name}  {total}",
                    ha="right",
                    va="center",
                    fontsize=6.8,
                    color=fk.INK,
                )
            elif sidx == 1:
                ax.text(
                    stage["x"],
                    row["y1"] + 0.014,
                    f"{name}  {total}",
                    ha="center",
                    va="bottom",
                    fontsize=6.6,
                    color=fk.INK,
                )
            else:
                ax.text(
                    stage["x"] + node_w / 2 + 0.012,
                    ymid,
                    f"{name}  {total}",
                    ha="left",
                    va="center",
                    fontsize=6.8,
                    color=fk.INK,
                )

    for entry, stage_label in zip(stages, ["Source", "Intermediate", "Outcome"]):
        ax.text(
            entry["x"],
            1.075,
            stage_label,
            ha="center",
            va="bottom",
            fontsize=7.2,
            fontweight="bold",
            color=fk.GRAY,
        )
    ax.set_xlim(-0.17, 1.17)
    ax.set_ylim(-0.03, 1.12)
    ax.axis("off")
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_title("Cohort flow through intermediate states", pad=25, fontsize=8.4)
    fig.text(
        0.5,
        0.035,
        SYNTHETIC,
        ha="center",
        va="center",
        fontsize=6.4,
        color=fk.GRAY,
    )
    _save(
        fig,
        "sankey",
        120,
        "Sankey diagram",
        "Ribbon width encodes flow; staged nodes reveal how initial groups pass through intermediate states.",
    )
    plt.close(fig)


def draw_3d_bars() -> None:
    fk.setup(base_size=7.0)
    fig, ax = plt.subplots(
        figsize=(120 * fk.MM, 96 * fk.MM),
        subplot_kw={"projection": "3d"},
    )
    fig.subplots_adjust(left=0.01, right=0.99, bottom=0.12, top=0.86)
    conditions = ["C1", "C2", "C3", "C4"]
    metrics = ["Yield", "Select.", "Stab.", "Cost"]
    scores = np.array(
        [
            [4.8, 6.1, 5.4, 7.0],
            [5.6, 4.9, 6.8, 5.9],
            [6.4, 5.8, 4.6, 7.4],
            [3.8, 4.4, 3.2, 4.1],
        ]
    )
    colors = [
        fk.PALETTES["Ocean Coral"][1],
        fk.PALETTES["Ocean Coral"][2],
        fk.PALETTES["Ocean Coral"][3],
        fk.PALETTES["Ocean Coral"][4],
    ]
    dx = 0.62
    dy = 0.62
    xpos, ypos = np.meshgrid(np.arange(len(conditions)), np.arange(len(metrics)))
    xpos = xpos.ravel().astype(float)
    ypos = ypos.ravel().astype(float)
    zpos = np.zeros_like(xpos)
    values = scores.ravel()
    for x, y, z, height in zip(xpos, ypos, zpos, values):
        ax.bar3d(
            x - dx / 2,
            y - dy / 2,
            z,
            dx,
            dy,
            height,
            color=colors[int(y)],
            edgecolor="white",
            linewidth=0.45,
            alpha=0.88,
            shade=True,
        )
    ax.set_xticks(np.arange(len(conditions)) + 0.0)
    ax.set_xticklabels(conditions)
    ax.set_yticks(np.arange(len(metrics)) + 0.0)
    ax.set_yticklabels(metrics)
    ax.set_zlim(0, 8.5)
    ax.set_zticks([0, 2, 4, 6, 8])
    ax.set_xlim(-0.55, len(conditions) - 0.45)
    ax.set_ylim(-0.55, len(metrics) - 0.45)
    ax.set_xlabel("Condition", labelpad=1)
    ax.set_ylabel("Metric", labelpad=1)
    ax.set_zlabel("Score", labelpad=1)
    ax.view_init(elev=27, azim=-54)
    ax.set_box_aspect((1.45, 1.05, 0.78))
    ax.tick_params(pad=0.5, labelsize=6.5)
    ax.grid(True, color="#DDDDDD", linewidth=0.35)
    ax.xaxis.pane.set_facecolor((0.98, 0.98, 0.98, 1.0))
    ax.yaxis.pane.set_facecolor((0.98, 0.98, 0.98, 1.0))
    ax.zaxis.pane.set_facecolor((1.0, 1.0, 1.0, 0.0))
    ax.xaxis.pane.set_edgecolor("white")
    ax.yaxis.pane.set_edgecolor("white")
    ax.zaxis.pane.set_edgecolor("white")
    ax.set_title("Three-dimensional response surface", pad=2, fontsize=8.4)
    fig.text(
        0.5,
        0.035,
        SYNTHETIC,
        ha="center",
        va="center",
        fontsize=6.4,
        color=fk.GRAY,
    )
    _save(
        fig,
        "bar3d",
        120,
        "3D bar chart",
        "Two categorical axes define cells; bar height encodes the response score.",
    )
    plt.close(fig)


def draw_ridgeline() -> None:
    fk.setup(base_size=7.0)
    fig, axs = fk.figure("1.5", 92, 1, 1)
    ax = axs[0, 0]
    fig.subplots_adjust(left=0.19, right=0.98, bottom=0.20, top=0.83)
    x = np.linspace(0, 10, 320)
    groups = ["Cluster A", "Cluster B", "Cluster C", "Cluster D", "Cluster E"]
    means = [4.0, 4.7, 5.4, 6.2, 5.0]
    widths = [0.72, 0.90, 0.66, 1.02, 0.82]
    colors = fk.PALETTES["Slate Sunrise"]
    for idx, (name, mean, width, color) in enumerate(zip(groups, means, widths, colors)):
        density = np.exp(-0.5 * ((x - mean) / width) ** 2)
        density /= density.max()
        offset = idx * 0.92
        ax.fill_between(
            x,
            offset,
            offset + 0.92 * density,
            facecolor=color,
            edgecolor="none",
            alpha=0.72,
            zorder=2 + idx,
        )
        ax.plot(x, offset + 0.92 * density, color=color, lw=0.9, zorder=2 + idx)
        ax.plot(
            [mean, mean],
            [offset, offset + 0.92],
            color=fk.INK,
            lw=0.7,
            ls=(0, (2, 2)),
            zorder=12 + idx,
        )
        ax.text(
            -0.25,
            offset + 0.18,
            name,
            ha="right",
            va="center",
            fontsize=7.0,
            color=fk.INK,
        )
    ax.set_xlim(-2.15, 10.2)
    ax.set_ylim(-0.05, 5.05)
    ax.set_xticks([0, 2, 4, 6, 8, 10])
    ax.set_yticks([])
    ax.set_xlabel("Response (a.u.)")
    ax.set_ylabel("Distribution by cluster")
    ax.set_title("Distribution ridges across clusters", pad=7, fontsize=8.4)
    fig.text(
        0.48,
        0.042,
        SYNTHETIC,
        ha="center",
        va="center",
        fontsize=6.4,
        color=fk.GRAY,
    )
    _save(
        fig,
        "ridgeline",
        120,
        "Ridgeline plot",
        "Each ridge is a marginal distribution; vertical offsets separate groups while retaining a shared x-axis.",
    )
    plt.close(fig)


def draw_network() -> None:
    fk.setup(base_size=7.0)
    fig, axs = fk.figure("1.5", 108, 1, 1)
    ax = axs[0, 0]
    fig.subplots_adjust(left=0.04, right=0.96, bottom=0.16, top=0.75)
    communities = ["Discovery", "Validation", "Translation", "Application"]
    colors = [
        fk.PALETTES["Ocean Coral"][1],
        fk.PALETTES["Forest Gold"][1],
        fk.PALETTES["Plum Mint"][2],
        fk.PALETTES["Slate Sunrise"][1],
    ]
    centers = np.array([[-0.82, 0.58], [0.82, 0.58], [-0.82, -0.62], [0.82, -0.62]])
    rel = np.array([[0.0, 0.0], [-0.12, 0.40], [-0.44, -0.20], [0.38, -0.18]])
    pos = np.vstack([center + rel for center in centers])
    community_of = np.repeat(np.arange(4), 4)
    names = [f"{prefix}{i}" for prefix in ("D", "V", "T", "A") for i in range(1, 5)]

    edges = []
    # Dense intra-community structure.
    for community in range(4):
        members = np.where(community_of == community)[0]
        for ai, i in enumerate(members):
            for j in members[ai + 1 :]:
                weight = 0.55 + 0.25 * ((int(i) + int(j) + community) % 4)
                edges.append((int(i), int(j), float(weight), "intra"))
    # Deliberate cross-community bridges.  These are the links analysts usually
    # care about because they connect otherwise separated modules.
    bridges = [
        (3, 4, 0.45),
        (2, 8, 0.60),
        (1, 9, 0.35),
        (11, 12, 0.55),
        (6, 14, 0.50),
        (7, 15, 0.42),
        (3, 12, 0.65),
        (4, 8, 0.48),
        (0, 4, 0.70),
        (8, 12, 0.58),
    ]
    edges.extend((i, j, w, "bridge") for i, j, w in bridges)
    degree = np.zeros(len(names), dtype=int)
    for i, j, _, _ in edges:
        degree[i] += 1
        degree[j] += 1

    for center, color in zip(centers, colors):
        ax.add_patch(
            Circle(
                center,
                0.52,
                facecolor=color,
                edgecolor="none",
                alpha=0.075,
                zorder=0,
            )
        )

    segments = []
    edge_colors = []
    widths = []
    for i, j, weight, kind in edges:
        p0, p1 = pos[i], pos[j]
        direction = p1 - p0
        norm = np.hypot(*direction)
        normal = np.array([-direction[1], direction[0]]) / norm
        bend = 0.11 if kind == "bridge" else 0.025
        control = (p0 + p1) / 2 + normal * bend * (1 if i % 2 else -1)
        t = np.linspace(0, 1, 26)
        curve = (
            (1 - t)[:, None] ** 2 * p0
            + 2 * (1 - t)[:, None] * t[:, None] * control
            + t[:, None] ** 2 * p1
        )
        segments.extend([[curve[k], curve[k + 1]] for k in range(len(curve) - 1)])
        if kind == "bridge":
            edge_colors.extend([fk.ORANGE] * (len(curve) - 1))
            widths.extend([0.50 + 1.30 * weight] * (len(curve) - 1))
        else:
            edge_colors.extend([colors[community_of[i]]] * (len(curve) - 1))
            widths.extend([0.28 + 0.85 * weight] * (len(curve) - 1))
    edge_collection = LineCollection(
        segments,
        colors=edge_colors,
        linewidths=widths,
        alpha=0.52,
        zorder=1,
    )
    ax.add_collection(edge_collection)
    node_colors = [colors[k] for k in community_of]
    ax.scatter(
        pos[:, 0],
        pos[:, 1],
        s=52 + 15 * degree,
        c=node_colors,
        edgecolor="white",
        linewidth=0.9,
        zorder=4,
    )
    handles = [
        Line2D([], [], marker="o", ls="none", color=c, ms=6.5, label=group)
        for group, c in zip(communities, colors)
    ]
    handles += [
        Line2D([], [], color=fk.GRAY, lw=1.1, alpha=0.65, label="Within community"),
        Line2D([], [], color=fk.ORANGE, lw=1.2, label="Bridging link"),
    ]
    leg = fig.legend(
        handles=handles,
        loc="upper center",
        bbox_to_anchor=(0.5, 0.855),
        ncol=3,
        frameon=False,
        handletextpad=0.35,
        columnspacing=1.2,
    )
    # Label the four module hubs and two strongest bridge nodes only.  Dense
    # network figures become unreadable when every node receives a label.
    label_ids = [1, 5, 9, 13]
    label_ids = sorted(set(label_ids))
    labels = [{"label": names[i], "points": tuple(pos[i])} for i in label_ids]
    fk.place_labels(
        ax,
        labels,
        fontsize=6.8,
        min_gap_pt=18,
        leader_color="#8A8A8A",
        reserved=[leg],
    )
    ax.set_xlim(-1.58, 1.58)
    ax.set_ylim(-1.28, 1.28)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_xticks([])
    ax.set_yticks([])
    fig.text(
        0.5,
        0.95,
        "Network communities and bridging links",
        ha="center",
        va="center",
        fontsize=9.0,
        color=fk.INK,
    )
    fig.text(
        0.5,
        0.907,
        "Hub labels shown · node area = degree · edge width = link strength",
        ha="center",
        va="center",
        fontsize=6.5,
        color=fk.GRAY,
    )
    fig.text(
        0.5,
        0.035,
        SYNTHETIC,
        ha="center",
        va="center",
        fontsize=6.4,
        color=fk.GRAY,
    )
    _save(
        fig,
        "network",
        120,
        "Complex network graph",
        "Four communities, sixteen nodes, curved weighted edges, bridging links and collision-safe hub labels.",
    )
    plt.close(fig)


def draw_treemap() -> None:
    fk.setup(base_size=7.0)
    fig, axs = fk.figure("1.5", 100, 1, 1)
    ax = axs[0, 0]
    fig.subplots_adjust(left=0.04, right=0.84, bottom=0.18, top=0.80)
    groups = [
        {
            "name": "Biological process",
            "terms": [
                ("Synaptic signaling", 146, 9.4),
                ("Immune response", 124, 8.3),
                ("Vesicle transport", 96, 6.8),
                ("Cell adhesion", 78, 5.9),
            ],
        },
        {
            "name": "Cellular component",
            "terms": [
                ("Extracellular matrix", 88, 7.5),
                ("Membrane organization", 72, 6.2),
                ("Cytoskeleton", 54, 4.8),
                ("Vesicle membrane", 41, 3.9),
            ],
        },
        {
            "name": "Molecular function",
            "terms": [
                ("Kinase activity", 63, 6.6),
                ("Ion channel activity", 51, 5.4),
                ("Receptor binding", 45, 4.7),
                ("DNA repair", 32, 3.5),
            ],
        },
    ]
    cmap = LinearSegmentedColormap.from_list(
        "go_enrichment",
        ["#F4E8C7", fk.PALETTES["Forest Gold"][4], fk.PALETTES["Plum Mint"][2], "#53264F"],
    )
    norm = Normalize(3.0, 10.0)
    group_totals = [sum(v for _, v, _ in group["terms"]) for group in groups]
    gap = 0.008
    x = 0.0
    total_gap = gap * (len(groups) - 1)
    for group, group_total in zip(groups, group_totals):
        width = (1 - total_gap) * group_total / sum(group_totals)
        header = 0.075
        tile_gap = 0.004 * (len(group["terms"]) - 1)
        available = 0.98 - header - tile_gap
        ax.add_patch(
            Rectangle(
                (x, 0.01),
                width,
                0.98,
                facecolor="white",
                edgecolor="#D6D6D6",
                linewidth=0.7,
            )
        )
        ax.text(
            x + width / 2,
            0.958,
            group["name"].replace(" ", "\n", 1),
            ha="center",
            va="center",
            fontsize=6.4,
            fontweight="bold",
            color=fk.INK,
            linespacing=1.05,
        )
        y = 0.035
        term_total = sum(v for _, v, _ in group["terms"])
        for term, value, score in group["terms"]:
            height = available * value / term_total
            ax.add_patch(
                Rectangle(
                    (x + 0.004, y),
                    width - 0.008,
                    height,
                    facecolor=cmap(norm(score)),
                    edgecolor="white",
                    linewidth=1.1,
                )
            )
            label = textwrap.fill(term, width=16)
            text_color = "white" if score > 6.7 else fk.INK
            ax.text(
                x + width / 2,
                y + height / 2,
                f"{label}\nn={value} · −log q={score:.1f}",
                ha="center",
                va="center",
                fontsize=6.2,
                color=text_color,
                linespacing=1.08,
            )
            y += height + 0.004
        x += width + gap

    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    ax.set_xticks([])
    ax.set_yticks([])
    sm = plt.cm.ScalarMappable(norm=norm, cmap=cmap)
    sm.set_array([])
    cbar = fig.colorbar(sm, ax=ax, fraction=0.045, pad=0.035)
    cbar.set_label("−log10 FDR", fontsize=7.2)
    cbar.ax.tick_params(labelsize=6.2, length=2)
    cbar.outline.set_linewidth(0.5)
    ax.set_title("GO enrichment treemap", pad=8, fontsize=8.8)
    fig.text(
        0.50,
        0.045,
        SYNTHETIC,
        ha="center",
        va="center",
        fontsize=6.3,
        color=fk.GRAY,
    )
    _save(
        fig,
        "treemap_go",
        120,
        "GO enrichment treemap",
        "Grouped rectangles encode gene count; colour encodes enrichment significance.",
    )
    plt.close(fig)


def draw_cluster_bubbles() -> None:
    fk.setup(base_size=7.0)
    fig = plt.figure(figsize=(120 * fk.MM, 112 * fk.MM))
    gs = fig.add_gridspec(
        2,
        2,
        width_ratios=[5.0, 0.28],
        height_ratios=[0.75, 5.0],
        left=0.14,
        right=0.86,
        bottom=0.16,
        top=0.82,
        wspace=0.03,
        hspace=0.03,
    )
    ax_col = fig.add_subplot(gs[0, 0])
    ax_mat = fig.add_subplot(gs[1, 0])

    row_groups = np.repeat(np.arange(5), 2)
    col_groups = np.repeat(np.arange(4), 3)
    matrix = (
        1.05 * np.cos(row_groups[:, None] * 0.82 - col_groups[None, :] * 0.70)
        + 0.55 * np.sin(row_groups[:, None] * 1.31 + col_groups[None, :] * 0.43)
        + RNG.normal(0, 0.42, (len(row_groups), len(col_groups)))
    )
    row_link = linkage(matrix, method="average", metric="euclidean")
    col_link = linkage(matrix.T, method="average", metric="euclidean")
    row_d = dendrogram(
        row_link,
        no_plot=True,
        no_labels=True,
    )
    col_d = dendrogram(
        col_link,
        ax=ax_col,
        orientation="top",
        no_labels=True,
        color_threshold=1.3,
        above_threshold_color=fk.GRAY,
    )
    row_order = row_d["leaves"]
    col_order = col_d["leaves"]
    ordered = matrix[np.ix_(row_order, col_order)]

    cmap = LinearSegmentedColormap.from_list(
        "cluster_bubbles",
        [fk.PALETTES["Plum Mint"][2], "#F7F4EC", fk.PALETTES["Ocean Coral"][1]],
    )
    norm = Normalize(-2.6, 2.6)
    xg, yg = np.meshgrid(np.arange(ordered.shape[1]), np.arange(ordered.shape[0]))
    sc = ax_mat.scatter(
        xg.ravel(),
        yg.ravel(),
        s=10 + 128 * np.abs(ordered).ravel() / np.abs(ordered).max(),
        c=ordered.ravel(),
        cmap=cmap,
        norm=norm,
        edgecolor="white",
        linewidth=0.45,
        zorder=3,
    )
    for xx in range(ordered.shape[1]):
        ax_mat.axvline(xx, color="#E5E5E5", lw=0.35, zorder=0)
    for yy in range(ordered.shape[0]):
        ax_mat.axhline(yy, color="#E5E5E5", lw=0.35, zorder=0)
    ax_mat.set_xlim(-0.55, ordered.shape[1] - 0.45)
    ax_mat.set_ylim(ordered.shape[0] - 0.45, -0.55)
    ax_mat.set_xticks(range(ordered.shape[1]))
    ax_mat.set_yticks(range(ordered.shape[0]))
    ax_mat.set_xticklabels([f"C{i + 1}" for i in col_order], fontsize=6.3)
    ax_mat.set_yticklabels([f"R{i + 1}" for i in row_order], fontsize=6.3)
    ax_mat.tick_params(length=0)
    for spine in ax_mat.spines.values():
        spine.set_visible(False)
    ax_col.set_axis_off()
    fig.colorbar(sc, ax=ax_mat, fraction=0.055, pad=0.04).set_label(
        "Clustered z-score",
        fontsize=7.2,
    )
    fig.text(
        0.50,
        0.895,
        "Hierarchically clustered bubble heatmap",
        ha="center",
        va="center",
        fontsize=8.8,
        color=fk.INK,
    )
    fig.text(
        0.50,
        0.865,
        "Bubble area = |z| · fill = signed z-score · rows and columns follow linkage order",
        ha="center",
        va="center",
        fontsize=6.3,
        color=fk.GRAY,
    )
    fig.text(
        0.50,
        0.035,
        SYNTHETIC,
        ha="center",
        va="center",
        fontsize=6.3,
        color=fk.GRAY,
    )
    _save(
        fig,
        "cluster_bubbles",
        120,
        "Hierarchically clustered bubble heatmap",
        "Rows and columns are reordered by hierarchical clustering; bubble size and colour encode signed z-scores.",
    )
    plt.close(fig)


def _geometry_polygons(geometry):
    if geometry["type"] == "Polygon":
        rings = [geometry["coordinates"]]
    elif geometry["type"] == "MultiPolygon":
        rings = geometry["coordinates"]
    else:
        return []
    polygons = []
    for poly in rings:
        if not poly:
            continue
        outer = np.asarray(poly[0], dtype=float)
        if len(outer) >= 3:
            polygons.append(Polygon(outer, closed=True))
    return polygons


def draw_china_map() -> None:
    fk.setup(base_size=7.0)
    data_path = ROOT / "examples" / "data" / "china_provinces.geojson"
    data = json.loads(data_path.read_text(encoding="utf-8"))
    main_polys = []
    main_scores = []
    inset_polys = []
    raw = []
    for feature in data["features"]:
        props = feature.get("properties", {})
        polys = _geometry_polygons(feature.get("geometry", {}))
        if str(props.get("adcode")) == "100000_JD":
            inset_polys.extend(
                Polygon(np.asarray(p.get_xy()), closed=True) for p in polys
            )
            continue
        center = props.get("center")
        if not center or not polys:
            continue
        lon, lat = center
        value = (
            0.52
            + 0.22 * np.sin((lon - 96) / 8)
            + 0.16 * np.cos((lat - 31) / 7)
            + 0.08 * np.sin((lon + lat) / 13)
        )
        raw.append(float(value))
        main_polys.extend(polys)
        main_scores.extend([float(value)] * len(polys))
    raw = np.asarray(raw)
    vmin, vmax = np.percentile(raw, [3, 97])
    cmap = LinearSegmentedColormap.from_list(
        "china_response",
        ["#F1E5C8", fk.PALETTES["Forest Gold"][3], fk.PALETTES["Forest Gold"][1], "#173B2A"],
    )
    norm = Normalize(vmin, vmax)

    fig, axs = fk.figure("1.5", 104, 1, 1)
    ax = axs[0, 0]
    fig.subplots_adjust(left=0.02, right=0.88, bottom=0.16, top=0.84)
    collection = PatchCollection(
        main_polys,
        cmap=cmap,
        norm=norm,
        edgecolor="white",
        linewidth=0.30,
    )
    collection.set_array(np.asarray(main_scores))
    ax.add_collection(collection)
    ax.set_xlim(73, 136)
    ax.set_ylim(17, 54)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_xticks([])
    ax.set_yticks([])

    inset = ax.inset_axes([0.745, 0.08, 0.235, 0.31])
    inset_collection = PatchCollection(
        inset_polys,
        facecolor="#4A6572",
        edgecolor="none",
        linewidth=0,
        alpha=0.90,
    )
    inset.add_collection(inset_collection)
    inset_centers = np.asarray(
        [poly.get_xy()[:-1].mean(axis=0) for poly in inset_polys if len(poly.get_xy()) > 1]
    )
    if len(inset_centers):
        inset.scatter(
            inset_centers[:, 0],
            inset_centers[:, 1],
            s=8,
            color="#4A6572",
            edgecolor="white",
            linewidth=0.25,
            zorder=3,
        )
    inset.set_xlim(108, 123)
    inset.set_ylim(3, 25)
    inset.set_aspect("equal")
    inset.set_xticks([])
    inset.set_yticks([])
    inset.set_facecolor("#F8F8F8")
    inset.text(
        108.3,
        24.1,
        "SCS",
        ha="left",
        va="top",
        fontsize=6.0,
        color=fk.GRAY,
    )
    for spine in inset.spines.values():
        spine.set_visible(True)
        spine.set_linewidth(0.45)
        spine.set_color("#A8A8A8")

    cbar = fig.colorbar(collection, ax=ax, fraction=0.055, pad=0.035)
    cbar.set_label("Response index (a.u.)", fontsize=7.2)
    cbar.ax.tick_params(labelsize=6.3, length=2)
    cbar.outline.set_linewidth(0.5)
    ax.set_title("Province-level response map", pad=8, fontsize=8.8)
    fig.text(
        0.50,
        0.052,
        SYNTHETIC
        + "\nBoundary geometry: DataV administrative boundary; use a venue-approved map for submission.",
        ha="center",
        va="center",
        fontsize=5.9,
        color=fk.GRAY,
        linespacing=1.1,
    )
    _save(
        fig,
        "china_map",
        120,
        "China province heatmap",
        "Synthetic province-level response values; DataV administrative geometry with a South China Sea inset.",
    )
    plt.close(fig)


def draw_radial_bars() -> None:
    fk.setup(base_size=7.0)
    fig = plt.figure(figsize=(120 * fk.MM, 112 * fk.MM))
    ax = fig.add_subplot(111, projection="polar")
    fig.subplots_adjust(left=0.06, right=0.94, bottom=0.14, top=0.80)
    labels = [f"G{i:02d}" for i in range(1, 13)]
    base = np.array([52, 68, 61, 86, 74, 91, 64, 78, 57, 83, 71, 94], dtype=float)
    group = np.array([0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 1])
    colors = [fk.PALETTES["Ocean Coral"][1], fk.PALETTES["Plum Mint"][2]]
    theta = np.deg2rad(np.arange(len(labels)) * 360 / len(labels))
    width = np.deg2rad(360 / len(labels) * 0.72)
    bars = ax.bar(
        theta,
        base,
        width=width,
        bottom=0,
        color=[colors[g] for g in group],
        edgecolor="white",
        linewidth=0.8,
        alpha=0.88,
        zorder=3,
    )
    ax.set_theta_offset(np.pi / 2)
    ax.set_theta_direction(-1)
    ax.set_ylim(0, 108)
    ax.set_yticks([25, 50, 75, 100])
    ax.set_yticklabels([])
    ax.set_xticks(theta)
    ax.set_xticklabels(labels, fontsize=6.3)
    ax.tick_params(axis="x", pad=4)
    ax.grid(color="#DDDDDD", linewidth=0.45)
    ax.spines["polar"].set_linewidth(0.6)
    ax.spines["polar"].set_color(fk.INK)
    handles = [
        Rectangle((0, 0), 1, 1, facecolor=colors[0], edgecolor="none", label="Group A"),
        Rectangle((0, 0), 1, 1, facecolor=colors[1], edgecolor="none", label="Group B"),
    ]
    ax.legend(
        handles=handles,
        loc="lower center",
        bbox_to_anchor=(0.5, 1.07),
        ncol=2,
        frameon=False,
        handlelength=1.2,
        columnspacing=1.5,
    )
    fig.text(
        0.50,
        0.90,
        "Radial bars across twelve groups",
        ha="center",
        va="center",
        fontsize=8.8,
        color=fk.INK,
    )
    fig.text(
        0.50,
        0.045,
        SYNTHETIC,
        ha="center",
        va="center",
        fontsize=6.3,
        color=fk.GRAY,
    )
    _save(
        fig,
        "radial_bars",
        120,
        "Radial bar chart",
        "Bar radius encodes the response; colour separates two predefined groups.",
    )
    plt.close(fig)


def draw_palettes() -> None:
    fk.setup(base_size=7.0)
    fig, axs = fk.figure("double", 106, 1, 1)
    ax = axs[0, 0]
    fig.subplots_adjust(left=0.02, right=0.99, bottom=0.12, top=0.86)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    ax.set_xticks([])
    ax.set_yticks([])
    names = list(fk.PALETTES)
    y0 = 0.82
    row_step = 0.195
    swatch_x = 0.20
    swatch_w = 0.122
    swatch_gap = 0.017
    for ridx, name in enumerate(names):
        y = y0 - ridx * row_step
        ax.text(0.02, y + 0.045, name, ha="left", va="center", fontsize=8.1, fontweight="bold")
        for cidx, color in enumerate(fk.PALETTES[name]):
            x = swatch_x + cidx * (swatch_w + swatch_gap)
            ax.add_patch(
                Rectangle(
                    (x, y - 0.025),
                    swatch_w,
                    0.085,
                    facecolor=color,
                    edgecolor="white",
                    linewidth=0.8,
                )
            )
            ax.text(
                x + swatch_w / 2,
                y - 0.050,
                color.upper(),
                ha="center",
                va="center",
                fontsize=5.9,
                color=fk.GRAY,
            )
    ax.set_title("FigureCraft paper palettes", pad=6, fontsize=9.0)
    fig.text(
        0.5,
        0.045,
        "Restrained six-colour sets for figures, slides and graphical abstracts.",
        ha="center",
        va="center",
        fontsize=6.5,
        color=fk.GRAY,
    )
    fig.text(
        0.5,
        0.022,
        "Pair colour with shape, line style or direct labels; colour alone is never the only encoding.",
        ha="center",
        va="center",
        fontsize=6.3,
        color=fk.GRAY,
    )
    qa = fk.save(
        fig,
        ROOT / "docs",
        "palettes",
        width_mm=183,
        metadata={"data": "palette preview", "palettes": ", ".join(names)},
    )
    shutil.copy2(
        ROOT / "docs" / "palettes_600dpi.png",
        ROOT / "docs" / "palettes.png",
    )
    print(f"palettes: collisions={len(qa['collisions'])}, min_font={qa['min_font_pt']}")
    plt.close(fig)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    draw_chord()
    draw_split_violin()
    draw_bubble_matrix()
    draw_streamgraph()
    draw_sankey()
    draw_3d_bars()
    draw_ridgeline()
    draw_network()
    draw_treemap()
    draw_cluster_bubbles()
    draw_china_map()
    draw_radial_bars()
    draw_palettes()


if __name__ == "__main__":
    main()
