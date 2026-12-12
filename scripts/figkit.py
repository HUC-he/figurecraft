"""Journal-width Matplotlib styling with collision-safe data labels.

The distinctive part of this module is ``place_labels``: candidate label
positions are scored against data marks, connector lines, error bars and
other text, so a direct label can never sit on top of the data it explains.
``save`` is a hard gate: it refuses to publish a figure whose text collides
with marks or lines.

Typical use::

    import figkit
    figkit.setup()
    fig, axs = figkit.figure("single", 95, 1, 1)
    ax = axs[0, 0]
    ...
    figkit.place_labels(ax, [
        {"label": "Benzene", "points": [(0.745, 1.40), (0.745, 1.52)]},
    ])
    figkit.save(fig, "output", "Fig2b", width_mm=89)
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
import json
from math import hypot
from pathlib import Path

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.collections import LineCollection, PathCollection  # noqa: E402
from matplotlib.legend import Legend  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402
from matplotlib.text import Annotation, Text  # noqa: E402
from matplotlib.transforms import IdentityTransform  # noqa: E402

MM = 1 / 25.4

# Reading widths used by Nature-family and most ACS/Elsevier two-column
# layouts.  "1.5" covers the common 120 mm intermediate column.
WIDTH_MM = {"single": 89.0, "1.5": 120.0, "double": 183.0}

# Two-tone core with redundant marker shapes.  Gray is reserved for
# references and thresholds; it never carries a primary condition alone.
INK = "#1A1A1A"
BLUE = "#2166AC"
RED = "#B2182B"
TEAL = "#1B7837"
ORANGE = "#D95F02"
GRAY = "#6E6E6E"
LIGHT_GRAY = "#BDBDBD"

# Ready-to-use paper palettes.  They are deliberately restrained and avoid
# relying on red/green alone; pair colour with shape, line style or a direct
# label in the actual figure.
PALETTES = {
    "Ocean Coral": ["#12355B", "#1F6F8B", "#4FA3A5", "#A8C686", "#E4B363", "#D96C5F"],
    "Forest Gold": ["#183A2A", "#3F6C51", "#7A9A65", "#B7C68B", "#C89B3C", "#E7D8B1"],
    "Plum Mint": ["#3B1F4E", "#713B6B", "#A45B7A", "#D29AA7", "#8CC9B8", "#E8E1D9"],
    "Slate Sunrise": ["#263238", "#4A6572", "#7F9AA8", "#B7C9D3", "#E5A46B", "#F0D8A8"],
}


def setup(base_size: float = 7.0, font: str = "Arial") -> None:
    """Apply the house style.  Call once before creating figures."""
    plt.rcParams.update(
        {
            "font.family": "sans-serif",
            "font.sans-serif": [font, "Helvetica Neue", "Helvetica", "DejaVu Sans"],
            "mathtext.fontset": "custom",
            "mathtext.rm": font,
            "mathtext.it": f"{font}:italic",
            "mathtext.bf": f"{font}:bold",
            "mathtext.sf": font,
            "mathtext.tt": font,
            "mathtext.cal": font,
            "font.size": base_size,
            "axes.titlesize": base_size + 1.0,
            "axes.labelsize": base_size + 1.0,
            "xtick.labelsize": base_size,
            "ytick.labelsize": base_size,
            "legend.fontsize": base_size,
            "axes.linewidth": 0.6,
            "axes.edgecolor": INK,
            "axes.labelcolor": INK,
            "xtick.color": INK,
            "ytick.color": INK,
            "xtick.major.width": 0.6,
            "ytick.major.width": 0.6,
            "xtick.major.size": 2.4,
            "ytick.major.size": 2.4,
            "xtick.minor.width": 0.5,
            "ytick.minor.width": 0.5,
            "xtick.minor.size": 1.2,
            "ytick.minor.size": 1.2,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.grid": False,
            "legend.frameon": False,
            "legend.handletextpad": 0.5,
            "legend.columnspacing": 1.2,
            "legend.borderaxespad": 0.2,
            "lines.linewidth": 1.0,
            "lines.markersize": 3.4,
            "errorbar.capsize": 1.8,
            "savefig.facecolor": "white",
            "figure.facecolor": "white",
            "pdf.fonttype": 42,
            "ps.fonttype": 42,
            "svg.fonttype": "none",
        }
    )


def figure(width="single", height_mm: float = 70.0, nrows: int = 1, ncols: int = 1, **kwargs):
    """Create a figure at its final physical size.

    ``width`` is a key of ``WIDTH_MM`` or an explicit width in millimetres.
    """
    width_mm = WIDTH_MM.get(width, width) if isinstance(width, str) else float(width)
    fig, axs = plt.subplots(
        nrows,
        ncols,
        figsize=(width_mm * MM, height_mm * MM),
        squeeze=False,
        **kwargs,
    )
    for ax in np.ravel(axs):
        ax.tick_params(direction="out", pad=1.5)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
    return fig, axs


def panel_tag(ax, tag: str, *, x: float = -0.10, y: float = 1.04, size: float = 8.0) -> Text:
    """Place a bold (a)/(b) tag just outside the axes, not inside the data."""
    return ax.text(
        x,
        y,
        tag,
        transform=ax.transAxes,
        ha="left",
        va="bottom",
        fontsize=size,
        fontweight="bold",
        color=INK,
        clip_on=False,
    )


def _renderer(fig):
    fig.canvas.draw()
    return fig.canvas.get_renderer()


def _bbox(text: Text, renderer):
    # Annotation.get_window_extent includes the leader arrow; measure only
    # the text part so a leader line is not mistaken for text overlap.
    if isinstance(text, Annotation):
        box = Text.get_window_extent(text, renderer=renderer)
    else:
        box = text.get_window_extent(renderer=renderer)
    if not np.all(np.isfinite([box.x0, box.y0, box.x1, box.y1])):
        return None
    if box.x1 <= box.x0 or box.y1 <= box.y0:
        return None
    return (box.x0, box.y0, box.x1, box.y1)


def _active_text(text: Text) -> bool:
    """Ignore stale tick labels that Matplotlib keeps outside the view."""
    fig = text.get_figure()
    if fig is None:
        return True
    for ax in fig.axes:
        for axis, limits in ((ax.yaxis, ax.get_ylim()), (ax.xaxis, ax.get_xlim())):
            lo, hi = sorted(limits)
            ticks = list(axis.get_major_ticks()) + list(axis.get_minor_ticks())
            for tick in ticks:
                if text is tick.label1 or text is tick.label2:
                    loc = tick.get_loc()
                    return lo - 1e-9 <= loc <= hi + 1e-9
    return True


def _area(a, b) -> float:
    dx = min(a[2], b[2]) - max(a[0], b[0])
    dy = min(a[3], b[3]) - max(a[1], b[1])
    return dx * dy if dx > 0 and dy > 0 else 0.0


def _closest_on_rect(point, rect):
    x, y = point
    return (min(max(x, rect[0]), rect[2]), min(max(y, rect[1]), rect[3]))


@dataclass
class Obstacles:
    markers: list = field(default_factory=list)  # (x0, y0, x1, y1, label)
    segs: list = field(default_factory=list)  # (N, 2) display arrays
    boxes: list = field(default_factory=list)  # (x0, y0, x1, y1, label)


def _collect(ax, renderer) -> Obstacles:
    obst = Obstacles()
    dpi = ax.figure.dpi

    for line in ax.lines:
        x, y = line.get_data()
        x = np.asarray(x, dtype=float)
        y = np.asarray(y, dtype=float)
        good = np.isfinite(x) & np.isfinite(y)
        if not np.any(good):
            continue
        pts = line.get_transform().transform(np.column_stack([x[good], y[good]]))
        marker = line.get_marker()
        if marker not in (None, "None", " ", ""):
            size = line.get_markersize() or 4.0
            edge = line.get_markeredgewidth() or 0.0
            radius = 0.5 * (size + max(edge, 0.0)) * dpi / 72.0
            for px, py in pts:
                obst.markers.append(
                    (px - radius, py - radius, px + radius, py + radius, "marker")
                )
        style = line.get_linestyle()
        if style not in ("None", " ", "") and len(pts) > 1:
            obst.segs.append(pts)

    for coll in ax.collections:
        if isinstance(coll, LineCollection):
            for seg in coll.get_segments():
                pts = coll.get_transform().transform(np.asarray(seg))
                if len(pts) > 1:
                    obst.segs.append(pts)
            continue
        if not isinstance(coll, PathCollection):
            continue
        offsets = coll.get_offsets()
        if offsets is None or len(offsets) == 0:
            continue
        pts = coll.get_offset_transform().transform(np.asarray(offsets))
        sizes = np.atleast_1d(coll.get_sizes())
        if sizes.size == 0:
            sizes = np.array([36.0])
        for i, (px, py) in enumerate(pts):
            radius = 0.5 * np.sqrt(sizes[i % sizes.size]) * dpi / 72.0
            obst.markers.append(
                (px - radius, py - radius, px + radius, py + radius, "scatter")
            )

    for patch in ax.patches:
        if isinstance(patch, Rectangle):
            box = patch.get_window_extent(renderer)
            obst.boxes.append((box.x0, box.y0, box.x1, box.y1, "bar"))

    for artist in ax.get_children():
        if isinstance(artist, Legend) and artist.get_visible():
            box = artist.get_window_extent(renderer)
            obst.boxes.append((box.x0, box.y0, box.x1, box.y1, "legend"))

    for text in ax.figure.findobj(Text):
        if not text.get_visible() or not _active_text(text):
            continue
        if not text.get_text().strip():
            continue
        box = _bbox(text, renderer)
        if box is not None:
            obst.boxes.append((*box, "text"))

    return obst


def _hits_marker(box, markers, ppp, exclude=(), threshold_pt2=0.2, pad_pt=0.0):
    limit = threshold_pt2 * ppp * ppp
    pad = pad_pt * ppp
    for i, (x0, y0, x1, y1, kind) in enumerate(markers):
        if i in exclude:
            continue
        if _area(box, (x0 - pad, y0 - pad, x1 + pad, y1 + pad)) > limit:
            return True
    return False


def _hits_box(box, boxes, ppp, threshold_pt2=0.5):
    limit = threshold_pt2 * ppp * ppp
    for x0, y0, x1, y1, kind in boxes:
        if kind == "text" and x1 - x0 < 1:
            continue
        if _area(box, (x0, y0, x1, y1)) > limit:
            return True
    return False


def _hits_line(box, segs, ppp, margin_pt=0.35):
    shrink = margin_pt * ppp
    inner = (box[0] + shrink, box[1] + shrink, box[2] - shrink, box[3] - shrink)
    if inner[2] <= inner[0] or inner[3] <= inner[1]:
        return False
    for pts in segs:
        for a, b in zip(pts[:-1], pts[1:]):
            dx = b[0] - a[0]
            dy = b[1] - a[1]
            steps = max(2, int(hypot(dx, dy) / 1.5))
            ts = np.linspace(0, 1, steps)
            xs = a[0] + ts * dx
            ys = a[1] + ts * dy
            inside = (
                (xs > inner[0])
                & (xs < inner[2])
                & (ys > inner[1])
                & (ys < inner[3])
            )
            if np.any(inside):
                return True
    return False


def _segment_hits_boxes(p0, p1, boxes, ppp, margin_pt=0.5, exclude=()):
    margin = margin_pt * ppp
    dx = p1[0] - p0[0]
    dy = p1[1] - p0[1]
    steps = max(4, int(hypot(dx, dy) / 1.5))
    ts = np.linspace(0, 1, steps)
    xs = p0[0] + ts * dx
    ys = p0[1] + ts * dy
    for i, (x0, y0, x1, y1, kind) in enumerate(boxes):
        if i in exclude:
            continue
        if kind == "text":
            continue
        inside = (
            (xs > x0 - margin)
            & (xs < x1 + margin)
            & (ys > y0 - margin)
            & (ys < y1 + margin)
        )
        if np.any(inside):
            return True
    return False


def place_labels(
    ax,
    labels,
    *,
    fontsize: float = 7.3,
    color: str = INK,
    leader: bool = True,
    leader_color: str = "#8A8A8A",
    inside: bool = True,
    reserved=(),
    avoid_lines: bool = True,
    min_gap_pt: float = 0.0,
):
    """Place direct labels without covering marks, lines or other text.

    ``labels`` is a list of dicts with ``label`` and ``points``.  ``points``
    may be one (x, y) pair or several pairs describing a group; the group
    centroid is used as the anchor.  Candidates are ring positions around
    the anchor, then a grid over the axes.  A candidate is rejected on any
    overlap with a marker, line, bar, legend or existing text.  If nothing
    inside the axes passes, the best free candidate is placed in the
    reserved margin with a leader line.
    """
    fig = ax.figure
    renderer = _renderer(fig)
    ppp = renderer.points_to_pixels(1.0)
    obst = _collect(ax, renderer)

    reserved_boxes = []
    for artist in reserved:
        try:
            box = artist.get_window_extent(renderer)
        except Exception:
            continue
        if box.width > 0 and box.height > 0:
            reserved_boxes.append((box.x0, box.y0, box.x1, box.y1, "reserved"))
    obst.boxes.extend(reserved_boxes)

    axbb = ax.get_window_extent(renderer)
    pads = 0.8 * ppp

    anchors = []
    for item in labels:
        pts = np.asarray(item["points"], dtype=float)
        if pts.ndim == 1:
            pts = pts[None, :]
        anchor = pts.mean(axis=0)
        anchors.append(ax.transData.transform(anchor))

    placed_boxes = []
    texts = []

    for index, (item, anchor) in enumerate(zip(labels, anchors)):
        candidates = []
        for radius in (7, 11, 16, 22, 30, 40):
            for angle in range(0, 360, 30):
                rad = np.deg2rad(angle)
                candidates.append(
                    (anchor[0] + radius * np.cos(rad), anchor[1] + radius * np.sin(rad))
                )
        for fx in np.linspace(0.03, 0.97, 16):
            for fy in np.linspace(0.04, 0.96, 14):
                candidates.append((axbb.x0 + fx * axbb.width, axbb.y0 + fy * axbb.height))

        best = None
        best_score = float("inf")
        for cx, cy in candidates:
            probe = ax.text(
                cx,
                cy,
                item["label"],
                transform=IdentityTransform(),
                ha="center",
                va="center",
                fontsize=fontsize,
                color=color,
                zorder=20,
            )
            box = _bbox(probe, renderer)
            probe.remove()
            if box is None:
                continue

            if min_gap_pt:
                center = ((box[0] + box[2]) / 2, (box[1] + box[3]) / 2)
                if hypot(center[0] - anchor[0], center[1] - anchor[1]) < min_gap_pt * ppp:
                    continue

            if inside:
                if (
                    box[0] < axbb.x0 + pads
                    or box[1] < axbb.y0 + pads
                    or box[2] > axbb.x1 - pads
                    or box[3] > axbb.y1 - pads
                ):
                    continue

            if _hits_marker(box, obst.markers, ppp, pad_pt=2.0):
                continue
            if _hits_box(box, obst.boxes, ppp):
                continue
            if avoid_lines and _hits_line(box, obst.segs, ppp):
                continue
            if any(_area(box, other) > 0.5 * ppp * ppp for other in placed_boxes):
                continue

            attach = _closest_on_rect(anchor, box)
            leader_len = hypot(attach[0] - anchor[0], attach[1] - anchor[1])
            crossing = 0
            if leader and leader_len > 4 * ppp:
                near_anchor = [
                    i
                    for i, m in enumerate(obst.markers)
                    if hypot(
                        (m[0] + m[2]) / 2 - anchor[0], (m[1] + m[3]) / 2 - anchor[1]
                    )
                    < 9 * ppp
                ]
                if _segment_hits_boxes(
                    anchor, attach, obst.markers, ppp, margin_pt=0.8, exclude=set(near_anchor)
                ):
                    continue
                crossing = 0
                dx = attach[0] - anchor[0]
                dy = attach[1] - anchor[1]
                steps = max(4, int(hypot(dx, dy) / 1.5))
                ts = np.linspace(0.1, 1, steps)
                for pts in obst.segs:
                    for a, b in zip(pts[:-1], pts[1:]):
                        # sample line and leader; cheap proximity test
                        sdx, sdy = b[0] - a[0], b[1] - a[1]
                        ss = max(2, int(hypot(sdx, sdy) / 2))
                        st = np.linspace(0, 1, ss)
                        lx = anchor[0] + ts * dx
                        ly = anchor[1] + ts * dy
                        sx = a[0] + st * sdx
                        sy = a[1] + st * sdy
                        if len(lx) * len(sx) < 40000:
                            dist2 = (lx[:, None] - sx[None, :]) ** 2 + (
                                ly[:, None] - sy[None, :]
                            ) ** 2
                            if np.min(dist2) < (1.2 * ppp) ** 2:
                                crossing += 1
                                break
                    if crossing > 1:
                        break
                if crossing > 1:
                    continue

            dist = hypot(cx - anchor[0], cy - anchor[1])
            # Prefer labels beside the anchor over labels far above/below,
            # and keep leader lines short.
            vertical = abs(cy - anchor[1])
            score = dist + 0.35 * vertical + 0.6 * leader_len + 12 * crossing
            if score < best_score:
                best_score = score
                best = (cx, cy, box, attach, leader_len, crossing)

        if best is None:
            # Last resort: to the right of the data area, no inside test.
            cx = axbb.x1 - 6 * ppp
            cy = anchor[1]
            probe = ax.text(
                cx,
                cy,
                item["label"],
                transform=IdentityTransform(),
                ha="right",
                va="center",
                fontsize=fontsize,
                color=color,
                zorder=20,
            )
            box = _bbox(probe, renderer)
            probe.remove()
            if box is None:
                raise RuntimeError(f"Could not measure label {item['label']!r}")
            best = (cx, cy, box, _closest_on_rect(anchor, box), 0.0, 0)

        cx, cy, box, attach, leader_len, crossing = best
        placed_boxes.append(box)

        xy_data = ax.transData.inverted().transform(anchor)
        # Store the final position in axes fraction so it scales with the
        # render DPI (display-pixel text would drift when exporting at 600 dpi).
        fx = (cx - axbb.x0) / axbb.width
        fy = (cy - axbb.y0) / axbb.height
        if leader and leader_len > 4 * ppp:
            ann = ax.annotate(
                item["label"],
                xy=xy_data,
                xycoords="data",
                xytext=(fx, fy),
                textcoords="axes fraction",
                ha="center",
                va="center",
                fontsize=fontsize,
                color=color,
                zorder=20,
                annotation_clip=False,
                arrowprops=dict(
                    arrowstyle="-",
                    color=leader_color,
                    linewidth=0.55,
                    shrinkA=2.5,
                    shrinkB=2.5,
                ),
            )
        else:
            ann = ax.annotate(
                item["label"],
                xy=xy_data,
                xycoords="data",
                xytext=(fx, fy),
                textcoords="axes fraction",
                ha="center",
                va="center",
                fontsize=fontsize,
                color=color,
                zorder=20,
                annotation_clip=False,
            )
        texts.append(ann)

    return texts


def audit(fig) -> list[str]:
    """Return human-readable collisions and out-of-canvas text problems."""
    renderer = _renderer(fig)
    ppp = renderer.points_to_pixels(1.0)
    problems = []
    page = fig.bbox

    for ax in fig.axes:
        obst = _collect(ax, renderer)
        own_texts = []
        for text in ax.figure.findobj(Text):
            if (
                not text.get_visible()
                or not _active_text(text)
                or not text.get_text().strip()
            ):
                continue
            box = _bbox(text, renderer)
            if box is None:
                continue
            if box[0] < page.x0 - 0.2 or box[1] < page.y0 - 0.2:
                problems.append(f"{text.get_text()!r} extends left/below the canvas")
            if box[2] > page.x1 + 0.2 or box[3] > page.y1 + 0.2:
                problems.append(f"{text.get_text()!r} extends right/above the canvas")
            if _hits_marker(box, obst.markers, ppp, threshold_pt2=0.3):
                problems.append(f"{text.get_text()!r} overlaps a data mark")
            if _hits_line(box, obst.segs, ppp, margin_pt=0.3):
                problems.append(f"{text.get_text()!r} overlaps a data line")
            own_texts.append((text.get_text(), box))

        for i, (label_a, box_a) in enumerate(own_texts):
            for label_b, box_b in own_texts[i + 1 :]:
                if _area(box_a, box_b) > 0.5 * ppp * ppp:
                    problems.append(f"{label_a!r} overlaps text {label_b!r}")

    # De-duplicate while preserving order.
    seen = set()
    unique = []
    for problem in problems:
        if problem not in seen:
            seen.add(problem)
            unique.append(problem)
    return unique


def _min_font(fig) -> float:
    sizes = []
    for text in fig.findobj(Text):
        if text.get_visible() and _active_text(text) and text.get_text().strip():
            try:
                sizes.append(float(text.get_fontsize()))
            except Exception:
                pass
    return min(sizes) if sizes else float("nan")


def save(
    fig,
    outdir,
    stem: str,
    *,
    width_mm: float | None = None,
    strict: bool = True,
    dpi: int = 600,
    metadata: dict | None = None,
):
    """Audit once, then export PDF + 600 dpi PNG + SVG + QA report."""
    outdir = Path(outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    problems = audit(fig)
    if problems and strict:
        raise RuntimeError("Figure audit failed:\n- " + "\n- ".join(problems))

    pdf = outdir / f"{stem}.pdf"
    png = outdir / f"{stem}_{dpi}dpi.png"
    svg = outdir / f"{stem}.svg"
    fig.savefig(pdf, format="pdf")
    fig.savefig(png, dpi=dpi)
    fig.savefig(svg, format="svg")

    width_mm = width_mm or fig.get_figwidth() / MM
    min_pt = _min_font(fig)
    effective = min_pt * (width_mm / (fig.get_figwidth() / MM))
    qa = {
        "date": str(date.today()),
        "stem": stem,
        "canvas_mm": [round(fig.get_figwidth() / MM, 2), round(fig.get_figheight() / MM, 2)],
        "reading_width_mm": round(width_mm, 2),
        "min_font_pt": round(min_pt, 2),
        "effective_min_font_pt": round(effective, 2),
        "collisions": problems,
        "outputs": [str(pdf), str(png), str(svg)],
    }
    if metadata:
        qa["metadata"] = metadata
    (outdir / f"{stem}_qa.json").write_text(
        json.dumps(qa, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    lines = [
        f"# QA — {stem}",
        "",
        f"- Canvas: {qa['canvas_mm'][0]} × {qa['canvas_mm'][1]} mm",
        f"- Reading width: {qa['reading_width_mm']} mm",
        f"- Minimum font: {qa['min_font_pt']} pt (effective {qa['effective_min_font_pt']} pt)",
        f"- Collisions: {len(problems)}",
        "",
    ]
    lines += [f"- {p}" for p in problems] or ["- None"]
    if metadata:
        lines += ["", "## Metadata", ""]
        lines += [f"- {k}: {v}" for k, v in metadata.items()]
    (outdir / f"{stem}_qa.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return qa


def inspect_pdf(path, min_pt: float = 5.0) -> dict:
    """Check page size, embedded fonts and extractable text of a PDF."""
    import pymupdf as fitz  # PyMuPDF

    doc = fitz.open(path)
    page = doc[0]
    width_mm = page.rect.width * 25.4 / 72
    height_mm = page.rect.height * 25.4 / 72
    fonts = {}
    for font in page.get_fonts(full=True):
        name = font[4]
        fonts[name] = fonts.get(name, 0) + 1
    sizes = []
    for block in page.get_text("dict").get("blocks", []):
        for line in block.get("lines", []):
            for span in line.get("spans", []):
                if span["text"].strip():
                    sizes.append(round(span["size"], 2))
    report = {
        "page_mm": [round(width_mm, 2), round(height_mm, 2)],
        "fonts": fonts,
        "text_sizes_pt": sorted(set(sizes)),
        "min_text_pt": min(sizes) if sizes else None,
        "below_minimum": bool(sizes and min(sizes) < min_pt),
    }
    doc.close()
    return report
