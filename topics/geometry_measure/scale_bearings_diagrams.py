"""Diagrams for scale drawing and bearings questions (drawn through the composite_shape hook; each function saves a PNG to `path`).
`journey` is a finished scale drawing on a 1 cm grid with a bearing ring, so a pupil can read a distance and a bearing from the screen."""
import math

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Circle  # noqa: E402

INK = "#2c3e50"


def _save(fig, path):
    fig.tight_layout(pad=0.2)
    fig.savefig(path, bbox_inches="tight", pad_inches=0.08, format="png", dpi=120)
    plt.close(fig)
    return path


def _north(ax, x, y, length=1.3):
    ax.plot([x, x], [y, y + length], color="#7f8c8d", lw=1.4, ls="--")
    ax.text(x, y + length + 0.08, "N", ha="center", va="bottom", fontsize=12, fontweight="bold", color="#7f8c8d")


def bearing_pair(bearing, from_label, to_label, path):
    """`to_label` is on the given bearing from `from_label`, with north lines at both points: the pupil gives the return bearing."""
    fig, ax = plt.subplots(figsize=(4.4, 4.4))
    r = 3.0
    th = math.radians(bearing)
    px, py = 0.0, 0.0
    qx, qy = r * math.sin(th), r * math.cos(th)
    _north(ax, px, py, 1.5)
    _north(ax, qx, qy, 1.5)
    ax.plot([px, qx], [py, qy], color=INK, lw=2)
    ax.plot([px, qx], [py, qy], "o", color=INK, ms=7)
    ax.text(px - 0.25, py - 0.25, from_label, ha="right", va="top", fontsize=13, fontweight="bold")
    ax.text(qx + 0.25, qy - 0.25, to_label, ha="left", va="top", fontsize=13, fontweight="bold")
    arc_r = 1.0
    ts = [math.radians(a) for a in range(0, int(bearing) + 1, 2)]
    ax.plot([arc_r * math.sin(t) for t in ts], [arc_r * math.cos(t) for t in ts], color="#c0392b", lw=2)
    mid = math.radians(bearing / 2)
    ax.text(1.3 * math.sin(mid) + 0.1, 1.3 * math.cos(mid), f"{bearing:03d}°", color="#c0392b", fontsize=12, fontweight="bold", va="center")
    ax.set_xlim(min(px, qx) - 1.6, max(px, qx) + 1.8)
    ax.set_ylim(min(py, qy) - 1.2, max(py, qy) + 2.3)
    ax.set_aspect("equal")
    ax.axis("off")
    return _save(fig, path)


def _ring(ax, cx, cy, radius):
    ax.add_patch(Circle((cx, cy), radius, fc="none", ec="#8e44ad", lw=1.3, zorder=3))
    for deg in range(0, 360, 5):
        t = math.radians(deg)
        long_ = deg % 10 == 0
        n = 0.16 if long_ else 0.08
        ax.plot([cx + radius * math.sin(t), cx + (radius - n) * math.sin(t)], [cy + radius * math.cos(t), cy + (radius - n) * math.cos(t)],
                color="#8e44ad", lw=0.9, zorder=3)
        if deg % 30 == 0:
            ax.text(cx + (radius + 0.3) * math.sin(t), cy + (radius + 0.3) * math.cos(t), f"{deg:03d}", ha="center", va="center",
                    fontsize=8.5, color="#8e44ad", zorder=3)


def journey(points, names, ring_at, path):
    """A scale drawing on a 1 cm grid: `points` are the corners of the journey in cm (east, north) with labels `names`; the return leg
    from the last point to the first is dashed red. A bearing ring (ticks every 5°, numbered every 30°) is drawn at points[ring_at]."""
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    ring_r = 2.2
    cx, cy = points[ring_at]
    x0 = math.floor(min(xs + [cx - ring_r - 0.7]))
    x1 = math.ceil(max(xs + [cx + ring_r + 0.7]))
    y0 = math.floor(min(ys + [cy - ring_r - 0.7]))
    y1 = math.ceil(max(ys + [cy + ring_r + 0.7]))
    fig, ax = plt.subplots(figsize=(max(4.6, (x1 - x0) * 0.5), max(3.8, (y1 - y0) * 0.5)))
    for x in range(x0, x1 + 1):
        ax.plot([x, x], [y0, y1], color="#d5dbdb", lw=0.8, zorder=0)
    for y in range(y0, y1 + 1):
        ax.plot([x0, x1], [y, y], color="#d5dbdb", lw=0.8, zorder=0)
    ax.set_xlim(x0 - 0.1, x1 + 0.1)
    ax.set_ylim(y0 - 0.1, y1 + 0.1)
    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_yticks([])
    for s in ax.spines.values():
        s.set_color("#d5dbdb")
    for a, b in zip(points, points[1:]):
        ax.plot([a[0], b[0]], [a[1], b[1]], color=INK, lw=2.2, zorder=4)
    ax.plot([points[-1][0], points[0][0]], [points[-1][1], points[0][1]], color="#c0392b", lw=2.2, ls=(0, (4, 3)), zorder=4)
    for (x, y), nm in zip(points, names):
        ax.plot([x], [y], "o", color=INK, ms=7, zorder=5)
        ax.text(x + 0.2, y + 0.2, nm, fontsize=13, fontweight="bold", zorder=6,
                bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.85))
    _ring(ax, cx, cy, ring_r)
    ax.plot([cx, cx], [cy, cy + ring_r], color="#7f8c8d", lw=1.2, ls="--", zorder=3)
    return _save(fig, path)


def ramp(base_cm, angle_deg, path):
    """A right-angled triangle drawn to scale on a 1 cm grid: base along the bottom, the angle at the left corner, the height on the right."""
    h = base_cm * math.tan(math.radians(angle_deg))
    x1 = math.ceil(base_cm) + 1
    y1 = math.ceil(h) + 1
    fig, ax = plt.subplots(figsize=(max(4.2, x1 * 0.6), max(2.4, y1 * 0.6 + 0.4)))
    for x in range(0, x1 + 1):
        ax.plot([x, x], [0, y1], color="#d5dbdb", lw=0.8, zorder=0)
    for y in range(0, y1 + 1):
        ax.plot([0, x1], [y, y], color="#d5dbdb", lw=0.8, zorder=0)
    ax.fill([0, base_cm, base_cm], [0, 0, h], color="#aed6f1", alpha=0.6, zorder=2)
    ax.plot([0, base_cm, base_cm, 0], [0, 0, h, 0], color=INK, lw=2.2, zorder=4)
    ax.text(1.0, 0.12, f"{angle_deg}°", fontsize=12, color="#c0392b", fontweight="bold", zorder=5)
    ax.set_xlim(-0.1, x1 + 0.1)
    ax.set_ylim(-0.1, y1 + 0.1)
    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_yticks([])
    for s in ax.spines.values():
        s.set_color("#d5dbdb")
    return _save(fig, path)
