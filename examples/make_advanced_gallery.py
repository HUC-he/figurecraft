"""FigureCraft advanced gallery.

Four chart types that are common in high-impact papers but easy to make
illegible: a chord diagram, split violins, a bubble matrix and a streamgraph.
All values are synthetic and use a fixed seed.  The figures demonstrate
layout and encoding choices, not scientific results.
"""

from __future__ import annotations

from pathlib import Path
import shutil
import sys

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, Normalize, to_rgb
from matplotlib.collections import LineCollection
from matplotlib.lines import Line2D
from matplotlib.patches import Circle, PathPatch, Rectangle, Wedge
from matplotlib.path import Path as MplPath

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
    draw_palettes()


if __name__ == "__main__":
    main()
