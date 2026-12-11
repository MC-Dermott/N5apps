"""Task (precedence) diagram drawn the way SQA draws it: each task is a box (letter on top, time underneath) and an
arrow goes from a task to every task that can only start once it is finished. Drawn through the generic composite_shape hook:
metadata {"diagram": "composite_shape", "diagram_params": {"module_path": ..., "kind": "network", "args": [...]}}.
Each function saves a PNG to `path` (a file path or BytesIO)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyArrowPatch, Rectangle  # noqa: E402


def layers(deps):
    """Column of each task: one more than its latest predecessor, so every arrow runs left to right."""
    depth = {}

    def d(t):
        if t not in depth:
            depth[t] = 1 + max((d(p) for p in deps[t]), default=-1)
        return depth[t]

    for t in deps:
        d(t)
    return depth


def positions(deps):
    """(x, y) of every box: columns by `layers`, rows ordered by the average row of the predecessors so arrows cross as little as possible."""
    depth = layers(deps)
    cols = {}
    for t in sorted(deps):
        cols.setdefault(depth[t], []).append(t)
    row = {}
    for c in sorted(cols):
        members = cols[c]
        if c == 0:
            members.sort()
        else:
            members.sort(key=lambda t: (sum(row[p] for p in deps[t]) / len(deps[t]) if deps[t] else 0, t))
        n = len(members)
        for i, t in enumerate(members):
            row[t] = (n - 1) / 2 - i          # centred on 0, first member on top
    return {t: (depth[t], row[t]) for t in deps}


def network(deps, durations, blank_letters=(), blank_times=(), path=None):
    """The diagram. `blank_letters` / `blank_times`: tasks whose letter / time is shown as '?' for the pupil to find."""
    pos = positions(deps)
    xs = [p[0] for p in pos.values()]
    ys = [p[1] for p in pos.values()]
    gx, gy = 1.9, 1.25                 # spacing between boxes
    bw, bh = 1.15, 0.92
    width = (max(xs) + 1) * gx
    height = (max(ys) - min(ys) + 1) * gy + 0.3
    fig, ax = plt.subplots(figsize=(max(5.5, width * 0.9), max(2.6, height * 0.95)))
    ax.set_aspect("equal")
    centre = {t: (x * gx, y * gy) for t, (x, y) in pos.items()}
    for t, preds in deps.items():
        for p in preds:
            (x1, y1), (x2, y2) = centre[p], centre[t]
            span = pos[t][0] - pos[p][0]
            rad = 0.0
            if span > 1:               # skip over the columns in between
                rad = 0.25 if y2 >= y1 else -0.25
                if abs(y2 - y1) < 0.01:
                    rad = 0.28
            ax.add_patch(FancyArrowPatch((x1 + bw / 2, y1), (x2 - bw / 2, y2), arrowstyle="-|>", mutation_scale=13,
                                         connectionstyle=f"arc3,rad={rad}", color="#34495e", lw=1.4, shrinkA=0, shrinkB=0, zorder=1))
    for t, (cx, cy) in centre.items():
        ax.add_patch(Rectangle((cx - bw / 2, cy - bh / 2), bw, bh, fc="#fdfefe", ec="#2c3e50", lw=1.8, zorder=2))
        ax.plot([cx - bw / 2, cx + bw / 2], [cy, cy], color="#2c3e50", lw=1.2, zorder=3)
        ax.text(cx, cy + bh / 4, "?" if t in blank_letters else t, ha="center", va="center", fontsize=15, fontweight="bold",
                color="#c0392b" if t in blank_letters else "#1b2631", zorder=4)
        ax.text(cx, cy - bh / 4, "?" if t in blank_times else str(durations[t]), ha="center", va="center", fontsize=14,
                color="#c0392b" if t in blank_times else "#1b2631", zorder=4)
    ax.set_xlim(-bw, max(x for x, _ in centre.values()) + bw)
    ax.set_ylim(min(y for _, y in centre.values()) - bh, max(y for _, y in centre.values()) + bh)
    ax.axis("off")
    fig.tight_layout(pad=0.2)
    fig.savefig(path, bbox_inches="tight", pad_inches=0.08, format="png", dpi=120)
    plt.close(fig)
    return path
