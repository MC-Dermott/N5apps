"""Static diagrams for Core Skills questions, drawn via the generic composite_shape hook
(metadata {"diagram": "composite_shape", "diagram_params": {"module_path": ..., "kind": ...,
"args": [...]}}). Each function saves a PNG to `path` (a file path or BytesIO)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

SHADE = "#5b9bd5"


def _save(fig, path):
    fig.tight_layout(pad=0.2)
    fig.savefig(path, bbox_inches="tight", pad_inches=0.08, format="png")
    plt.close(fig)
    return path


def scale(lo, hi, major, minor, marker, unit, path):
    """Horizontal graduated scale. Major marks are numbered, minor marks are not; an arrow points
    at `marker`."""
    fig, ax = plt.subplots(figsize=(7.2, 1.7))
    ax.plot([lo, hi], [0, 0], color="#2c3e50", lw=2)
    n_minor = int(round((hi - lo) / minor))
    for i in range(n_minor + 1):
        v = lo + i * minor
        is_major = abs((v - lo) / major - round((v - lo) / major)) < 1e-9
        ax.plot([v, v], [0, 0.35 if is_major else 0.18], color="#2c3e50", lw=1.6 if is_major else 1)
        if is_major:
            txt = f"{v:g}"
            ax.text(v, -0.28, txt, ha="center", va="top", fontsize=11)
    ax.annotate("", xy=(marker, 0.02), xytext=(marker, 0.9),
                arrowprops=dict(arrowstyle="-|>", color="#c0392b", lw=2))
    if unit:
        ax.text(hi, -0.75, unit, ha="right", va="top", fontsize=11, style="italic")
    pad = (hi - lo) * 0.04
    ax.set_xlim(lo - pad, hi + pad)
    ax.set_ylim(-1.0, 1.0)
    ax.axis("off")
    return _save(fig, path)


def shaded_grid(rows, cols, shaded, path):
    """rows x cols grid of equal squares with `shaded` of them filled."""
    fig, ax = plt.subplots(figsize=(max(1.6, cols * 0.55), max(1.2, rows * 0.55)))
    for i in range(rows * cols):
        r, c = divmod(i, cols)
        ax.add_patch(Rectangle((c, rows - 1 - r), 1, 1, facecolor=SHADE if i < shaded else "white",
                               edgecolor="#2c3e50", lw=1.5))
    ax.set_xlim(-0.05, cols + 0.05)
    ax.set_ylim(-0.05, rows + 0.05)
    ax.set_aspect("equal")
    ax.axis("off")
    return _save(fig, path)


# ---------------------------------------------------------------- instruments with two scales (SQA reading-scales questions)
import math  # noqa: E402


def _tick_values(lo, hi, step):
    n = int(math.floor((hi - lo) / step + 1e-9))
    return [round(lo + i * step, 6) for i in range(n + 1)]


def _is_multiple(v, step):
    return abs(v / step - round(v / step)) < 1e-6


def dial(a_unit, a_max, a_major, a_minor, b_unit, b_per_a, b_major, b_minor, needle_a, path):
    """A round gauge. The outer scale (unit `a_unit`) runs 0 to `a_max`; the inner scale (`b_unit`) is the same dial read in the
    other unit, b = a * b_per_a. The needle points at `needle_a` (a value on the outer scale)."""
    start, sweep = 225.0, 270.0
    ang = lambda a: math.radians(start - sweep * a / a_max)  # noqa: E731
    fig, ax = plt.subplots(figsize=(4.6, 4.6))
    ax.add_patch(plt.Circle((0, 0), 1.0, fc="#fdfdfd", ec="#2c3e50", lw=3))
    ax.add_patch(plt.Circle((0, 0), 0.97, fc="none", ec="#95a5a6", lw=1))
    # outer scale
    for v in _tick_values(0, a_max, a_minor):
        big = _is_multiple(v, a_major)
        r0, r1 = 0.90, 0.90 - (0.10 if big else 0.05)
        ax.plot([r0 * math.cos(ang(v)), r1 * math.cos(ang(v))], [r0 * math.sin(ang(v)), r1 * math.sin(ang(v))], color="#2c3e50", lw=1.8 if big else 0.9)
        if big:
            ax.text(0.73 * math.cos(ang(v)), 0.73 * math.sin(ang(v)), f"{v:g}", ha="center", va="center", fontsize=9.5, color="#2c3e50")
    # inner scale
    b_max = a_max * b_per_a
    for v in _tick_values(0, b_max, b_minor):
        big = _is_multiple(v, b_major)
        a = v / b_per_a
        r0, r1 = 0.55, 0.55 - (0.08 if big else 0.04)
        ax.plot([r0 * math.cos(ang(a)), r1 * math.cos(ang(a))], [r0 * math.sin(ang(a)), r1 * math.sin(ang(a))], color="#1f6f8b", lw=1.6 if big else 0.8)
        if big:
            ax.text(0.37 * math.cos(ang(a)), 0.37 * math.sin(ang(a)), f"{v:g}", ha="center", va="center", fontsize=8.5, color="#1f6f8b")
    ax.text(0.0, -0.78, a_unit, ha="center", va="center", fontsize=11, fontweight="bold", color="#2c3e50")
    ax.text(0.0, -0.62, b_unit, ha="center", va="center", fontsize=10, fontweight="bold", color="#1f6f8b")
    # needle
    th = ang(needle_a)
    ax.plot([0, 0.86 * math.cos(th)], [0, 0.86 * math.sin(th)], color="#c0392b", lw=2.6, solid_capstyle="round")
    ax.add_patch(plt.Circle((0, 0), 0.05, fc="#c0392b", ec="#7b241c"))
    ax.set_xlim(-1.05, 1.05)
    ax.set_ylim(-1.05, 1.05)
    ax.set_aspect("equal")
    ax.axis("off")
    return _save(fig, path)


def thermometer(c_lo, c_hi, c_major, c_minor, f_major, f_minor, marker_c, path):
    """A vertical thermometer with a Celsius scale on the left and a Fahrenheit scale on the right. A red line marks `marker_c`."""
    f_of = lambda c: 1.8 * c + 32  # noqa: E731
    span = c_hi - c_lo
    y = lambda c: (c - c_lo) / span  # noqa: E731
    fig, ax = plt.subplots(figsize=(3.4, 5.6))
    ax.add_patch(plt.Rectangle((-0.16, -0.04), 0.32, 1.1, fc="#fdfdfd", ec="#2c3e50", lw=2.5, joinstyle="round"))
    for c in _tick_values(c_lo, c_hi, c_minor):
        big = _is_multiple(c, c_major)
        ax.plot([-0.16, -0.16 - (0.14 if big else 0.07)], [y(c), y(c)], color="#2c3e50", lw=1.6 if big else 0.9)
        if big:
            ax.text(-0.36, y(c), f"{c:g}°", ha="right", va="center", fontsize=10)
    f_lo, f_hi = f_of(c_lo), f_of(c_hi)
    start = math.ceil(f_lo / f_minor - 1e-9) * f_minor
    for f in _tick_values(start, f_hi, f_minor):
        big = _is_multiple(f, f_major)
        yy = (f - 32) / 1.8
        ax.plot([0.16, 0.16 + (0.14 if big else 0.07)], [y(yy), y(yy)], color="#1f6f8b", lw=1.6 if big else 0.9)
        if big:
            ax.text(0.36, y(yy), f"{f:g}°", ha="left", va="center", fontsize=10, color="#1f6f8b")
    ax.text(-0.3, 1.14, "°C", ha="center", va="bottom", fontsize=12, fontweight="bold")
    ax.text(0.3, 1.14, "°F", ha="center", va="bottom", fontsize=12, fontweight="bold", color="#1f6f8b")
    ax.plot([-0.16, 0.16], [y(marker_c)] * 2, color="#c0392b", lw=3)
    ax.set_xlim(-0.75, 0.75)
    ax.set_ylim(-0.1, 1.25)
    ax.axis("off")
    return _save(fig, path)
