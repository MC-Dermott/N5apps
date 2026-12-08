import io
import itertools
import re

import streamlit as st
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np
import openpyxl

from core.ui.pert_diagram_widget import render_pert_diagram_widget


def _build_duration_str(h, m):
    h, m = int(h), int(m)
    h_word = f"{h} hour{'s' if h != 1 else ''}"
    m_word = f"{m} minute{'s' if m != 1 else ''}"
    if h == 0:
        return m_word
    if m == 0:
        return h_word
    return f"{h_word} {m_word}"


def _render_duration_input(qid, suffix):
    h_key, m_key = f"dur_h_{qid}_{suffix}", f"dur_m_{qid}_{suffix}"
    col_h, col_hlbl, col_m, col_mlbl = st.columns([1.2, 0.5, 1.2, 0.5])
    with col_h:
        h = st.number_input("Hours", min_value=0, step=1,
                             label_visibility="collapsed", key=h_key)
    with col_hlbl:
        st.write("")
        st.markdown("hrs")
    with col_m:
        m = st.number_input("Minutes", min_value=0, max_value=59, step=1,
                             label_visibility="collapsed", key=m_key)
    with col_mlbl:
        st.write("")
        st.markdown("mins")
    return _build_duration_str(h, m)


def _extract_spreadsheet_answer(uploaded_file, sheet_name, cell_ref):
    try:
        wb = openpyxl.load_workbook(io.BytesIO(uploaded_file.getvalue()), data_only=True)
        return wb[sheet_name][cell_ref].value
    except Exception:
        return None


def _render_spreadsheet_input(question, suffix):
    st.download_button(
        "📥 Download spreadsheet",
        data=question.metadata["spreadsheet_bytes"],
        file_name=question.metadata.get("spreadsheet_filename", "question.xlsx"),
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        key=f"dl_{question.qid}_{suffix}",
    )
    uploaded = st.file_uploader(
        "📤 Upload your completed spreadsheet",
        type=["xlsx"],
        key=f"up_{question.qid}_{suffix}",
    )
    if uploaded is None:
        return ""

    sheet_name, cell_ref = question.metadata["spreadsheet_answer_cell"]
    value = _extract_spreadsheet_answer(uploaded, sheet_name, cell_ref)
    if value is None:
        st.warning(
            "Couldn't read a value from that cell — make sure you've saved the file "
            "(in Excel, Google Sheets, or LibreOffice) before uploading."
        )
        return ""

    # A rate cell formatted as a percentage holds a fraction (0.149 for 14.9%); the question's
    # correct_answer is the percentage. A pupil who typed 14.9 as a plain number is left as-is.
    if question.metadata.get("spreadsheet_answer_percent") and isinstance(value, (int, float)) and abs(value) < 1:
        value = round(value * 100, 4)
        st.info(f"Detected answer from uploaded file: **{value}%**")
        return str(value)

    st.info(f"Detected answer from uploaded file: **{value}**")
    return str(value)


def render_question(question, suffix="default"):
    render_question_header(question)
    return render_answer_input(question, suffix)


def _render_frame_input(frame, key):
    """A sentence with blanks. Returns the finished sentence, or "" until every blank is chosen."""
    picks, blank = [], 0
    for i, segment in enumerate(frame):
        if isinstance(segment, list):
            blank += 1
            picks.append(st.selectbox(f"Blank {blank}", segment, index=None, placeholder="Choose…",
                                      key=f"{key}_{i}"))
        else:
            picks.append(segment)
    st.markdown("**Your sentence:** " + "".join(p if p is not None else " ______ " for p in picks))
    return "" if any(p is None for p in picks) else "".join(picks)


def render_answer_input(question, suffix="default"):
    if question.metadata.get("frame"):
        return _render_frame_input(question.metadata["frame"], f"ans_{question.qid}_{suffix}")
    if question.metadata.get("options"):
        return st.radio("Your answer", question.metadata["options"], index=None,
                        key=f"ans_{question.qid}_{suffix}") or ""
    if question.metadata.get("answer_type") == "duration":
        return _render_duration_input(question.qid, suffix)
    if question.metadata.get("spreadsheet_bytes"):
        return _render_spreadsheet_input(question, suffix)
    return st.text_input("Your answer", key=f"ans_{question.qid}_{suffix}")


def prefill_answer_input(question, suffix, answer):
    """Put a pupil's saved answer back into render_answer_input's widget before it is drawn —
    used when they go back to a test question to change it. Returns False when the input can't
    be refilled (a spreadsheet upload), so the caller keeps the saved answer if nothing new is
    given."""
    if question.metadata.get("spreadsheet_bytes"):
        return False
    if answer in (None, ""):
        return True
    frame = question.metadata.get("frame")
    if frame:
        blanks = [i for i, segment in enumerate(frame) if isinstance(segment, list)]
        for choice in itertools.product(*(frame[i] for i in blanks)):
            filled = dict(zip(blanks, choice))
            if "".join(filled.get(i, segment) for i, segment in enumerate(frame)) == answer:
                for i, value in filled.items():
                    st.session_state.setdefault(f"ans_{question.qid}_{suffix}_{i}", value)
                return True
        return False
    if question.metadata.get("answer_type") == "duration":
        h_key, m_key = f"dur_h_{question.qid}_{suffix}", f"dur_m_{question.qid}_{suffix}"
        if h_key not in st.session_state:
            h = re.search(r"(\d+)\s*hour", str(answer))
            m = re.search(r"(\d+)\s*minute", str(answer))
            st.session_state[h_key] = int(h.group(1)) if h else 0
            st.session_state[m_key] = min(59, int(m.group(1))) if m else 0
        return True
    key = f"ans_{question.qid}_{suffix}"
    if key not in st.session_state:
        options = question.metadata.get("options")
        if options and answer not in options:
            return False
        st.session_state[key] = answer
    return True


def render_question_header(question):
    """Everything above the answer box: reference sheet, table, question text, diagram. For a
    multipart question, question_text is the shared context for all its parts."""
    if question.metadata.get("reference_sheet"):
        st.markdown(question.metadata["reference_sheet"])
        st.divider()
    if question.metadata.get("table"):
        st.markdown(question.metadata["table"])
    if question.parts:
        st.info(question.question_text)
    else:
        st.subheader(question.question_text)

    if question.metadata.get("diagram") == "two_triangle":
        _render_two_triangle_diagram(
            question.metadata["diagram_params"],
            question.metadata.get("unit", "m"),
        )
    elif question.metadata.get("diagram") == "isosceles_height":
        _render_isosceles_diagram(
            question.metadata["diagram_params"],
            question.metadata.get("unit", "m"),
        )
    elif question.metadata.get("diagram") == "sphere":
        _render_sphere_diagram(
            question.metadata["diagram_params"],
            question.metadata.get("unit", "cm"),
        )
    elif question.metadata.get("diagram") == "cone":
        _render_cone_diagram(
            question.metadata["diagram_params"],
            question.metadata.get("unit", "cm"),
        )
    elif question.metadata.get("diagram") == "cylinder":
        _render_cylinder_diagram(
            question.metadata["diagram_params"],
            question.metadata.get("unit", "cm"),
        )
    elif question.metadata.get("diagram") == "bar_chart":
        _render_bar_chart(question.metadata["diagram_params"])
    elif question.metadata.get("diagram") == "pie_chart":
        _render_pie_chart(question.metadata["diagram_params"])
    elif question.metadata.get("diagram") == "blood_pressure":
        _render_blood_pressure(question.metadata["diagram_params"])
    elif question.metadata.get("diagram") == "pert_chart":
        render_pert_diagram_widget(qid=question.qid, **question.metadata["diagram_params"])
    elif question.metadata.get("diagram") == "gantt_chart":
        _render_gantt_chart(question.metadata["diagram_params"])
    elif question.metadata.get("diagram") == "composite_shape":
        _render_composite_shape(question.metadata["diagram_params"])


def _render_composite_shape(p):
    """A composite shape (rectangle + semi-circle, quarter circle garden, door with a window …)
    drawn by core/ui/composite_shapes.py from p = {"kind": <function name>, "args": [...]}, or a
    3D solid (prism, bottle, silo …) from core/ui/composite_solids.py when p["module"] == "solids", or
    any module named by p["module_path"] whose function takes (*args, path_or_buffer)."""
    import importlib
    from core.ui import composite_shapes, composite_solids
    if p.get("module_path"):                      # e.g. "topics.geometry_measure.pythagoras_diagrams"
        module = importlib.import_module(p["module_path"])
    else:
        module = composite_solids if p.get("module") == "solids" else composite_shapes
    buf = io.BytesIO()
    getattr(module, p["kind"])(*p["args"], buf)
    st.image(buf.getvalue(), width=p.get("width", 420))


def _render_two_triangle_diagram(p, unit):
    BD, DC, AD, AB, AC = p["BD"], p["DC"], p["AD"], p["AB"], p["AC"]
    find_ac = p["find_ac"]

    B = np.array([0.0, 0.0])
    D = np.array([float(BD), 0.0])
    C = np.array([float(BD + DC), 0.0])
    A = np.array([float(BD), float(AD)])

    total_base = BD + DC
    fig_w = 7
    fig_h = max(3.5, min(6.5, fig_w * AD / total_base * 1.1))
    fig, ax = plt.subplots(figsize=(fig_w, fig_h))

    # Outer triangle
    tri = plt.Polygon([B, A, C], fill=False, edgecolor="#2c3e50", linewidth=2.5)
    ax.add_patch(tri)

    # Altitude (dashed)
    ax.plot([D[0], A[0]], [D[1], A[1]], color="#666", linestyle="--", linewidth=1.5, zorder=2)

    # Right-angle square at D (between altitude and BC, toward C)
    sq = min(total_base, AD) * 0.055
    rect = patches.Rectangle(
        (BD, 0), sq, sq, fill=False, edgecolor="#666", linewidth=1.2, zorder=3
    )
    ax.add_patch(rect)

    # Height label (h) beside the dashed line
    pad = min(total_base, AD) * 0.09
    ax.text(D[0] + pad * 0.9, AD / 2, "h", fontsize=11, ha="left", va="center", color="#666", style="italic")

    # Label helpers
    base_kw = dict(fontsize=11, ha="center", va="center",
                   bbox=dict(boxstyle="round,pad=0.18", fc="white", ec="none"))
    unk_kw = dict(fontsize=13, ha="center", va="center", color="crimson", fontweight="bold",
                  bbox=dict(boxstyle="round,pad=0.18", fc="white", ec="none"))

    off = min(total_base, AD) * 0.13

    # BD label — below baseline
    ax.text((B[0] + D[0]) / 2, -off * 0.65, f"{BD} {unit}", **base_kw)

    # DC label — below baseline
    ax.text((D[0] + C[0]) / 2, -off * 0.65, f"{DC} {unit}", **base_kw)

    # AB label — outside the triangle, left of AB
    mid_AB = (A + B) / 2
    # Perpendicular to AB pointing left (outside): rotate BA direction 90° CCW
    n_AB = np.array([-float(AD), float(BD)])
    n_AB = n_AB / np.linalg.norm(n_AB) * off
    if find_ac:
        ax.text(mid_AB[0] + n_AB[0], mid_AB[1] + n_AB[1], f"{AB} {unit}", **base_kw)
    else:
        ax.text(mid_AB[0] + n_AB[0], mid_AB[1] + n_AB[1], "?", **unk_kw)

    # AC label — outside the triangle, right of AC
    mid_AC = (A + C) / 2
    # Perpendicular to AC pointing right (outside): left perp of A→C direction
    n_AC = np.array([float(AD), float(DC)])
    n_AC = n_AC / np.linalg.norm(n_AC) * off
    if find_ac:
        ax.text(mid_AC[0] + n_AC[0], mid_AC[1] + n_AC[1], "?", **unk_kw)
    else:
        ax.text(mid_AC[0] + n_AC[0], mid_AC[1] + n_AC[1], f"{AC} {unit}", **base_kw)

    ax.set_aspect("equal")
    ax.autoscale_view()
    xl, yl = ax.get_xlim(), ax.get_ylim()
    margin = min(total_base, AD) * 0.35
    ax.set_xlim(xl[0] - margin, xl[1] + margin)
    ax.set_ylim(yl[0] - margin, yl[1] + margin)
    ax.axis("off")
    fig.patch.set_facecolor("white")
    plt.tight_layout()
    st.pyplot(fig, use_container_width=False)
    plt.close(fig)


def _render_isosceles_diagram(p, unit):
    h, half_base, s = p["h"], p["half_base"], p["s"]
    base = 2 * half_base

    left  = np.array([0.0, 0.0])
    right = np.array([float(base), 0.0])
    mid   = np.array([float(half_base), 0.0])
    apex  = np.array([float(half_base), float(h)])

    fig_w = 7
    fig_h = max(3.5, min(6.5, fig_w * h / base * 1.2))
    fig, ax = plt.subplots(figsize=(fig_w, fig_h))

    # Triangle outline
    tri = plt.Polygon([left, apex, right], fill=False, edgecolor="#2c3e50", linewidth=2.5)
    ax.add_patch(tri)

    # Height (dashed)
    ax.plot([mid[0], apex[0]], [mid[1], apex[1]], color="#666", linestyle="--", linewidth=1.5, zorder=2)

    # Right-angle square at midpoint of base (toward right)
    sq = min(base, h) * 0.055
    rect = patches.Rectangle(
        (half_base, 0), sq, sq, fill=False, edgecolor="#666", linewidth=1.2, zorder=3
    )
    ax.add_patch(rect)

    off = min(base, h) * 0.13

    base_kw = dict(fontsize=11, ha="center", va="center",
                   bbox=dict(boxstyle="round,pad=0.18", fc="white", ec="none"))
    unk_kw  = dict(fontsize=13, ha="center", va="center", color="crimson", fontweight="bold",
                   bbox=dict(boxstyle="round,pad=0.18", fc="white", ec="none"))

    # Left half-base label
    ax.text(half_base / 2, -off * 0.65, f"{half_base} {unit}", **base_kw)
    # Right half-base label
    ax.text(half_base + half_base / 2, -off * 0.65, f"{half_base} {unit}", **base_kw)

    # Left sloping side — perpendicular offset pointing upper-left (outside)
    mid_L = (left + apex) / 2
    n_L = np.array([-float(h), float(half_base)])
    n_L = n_L / np.linalg.norm(n_L) * off
    ax.text(mid_L[0] + n_L[0], mid_L[1] + n_L[1], f"{s} {unit}", **base_kw)

    # Right sloping side — perpendicular offset pointing upper-right (outside)
    mid_R = (right + apex) / 2
    n_R = np.array([float(h), float(half_base)])
    n_R = n_R / np.linalg.norm(n_R) * off
    ax.text(mid_R[0] + n_R[0], mid_R[1] + n_R[1], f"{s} {unit}", **base_kw)

    # Height label "?" beside the dashed line
    ax.text(half_base + off * 0.8, h / 2, "?", **unk_kw)

    ax.set_aspect("equal")
    ax.autoscale_view()
    xl, yl = ax.get_xlim(), ax.get_ylim()
    margin = min(base, h) * 0.35
    ax.set_xlim(xl[0] - margin, xl[1] + margin)
    ax.set_ylim(yl[0] - margin, yl[1] + margin)
    ax.axis("off")
    fig.patch.set_facecolor("white")
    plt.tight_layout()
    st.pyplot(fig, use_container_width=False)
    plt.close(fig)


def _render_sphere_diagram(p, unit):
    r = p["r"]
    use_diam = p["use_diam"]
    d = p.get("d")

    fig, ax = plt.subplots(figsize=(4, 4))

    # Outer circle
    ax.add_patch(plt.Circle((0, 0), r, fill=False, edgecolor="#2c3e50", linewidth=2.5))

    # Equatorial ellipse: dashed back arc, solid front arc
    ax.add_patch(patches.Arc((0, 0), 2 * r, 0.6 * r,
                              theta1=0, theta2=180,
                              edgecolor="#999", linewidth=1.2, linestyle="--"))
    ax.add_patch(patches.Arc((0, 0), 2 * r, 0.6 * r,
                              theta1=180, theta2=360,
                              edgecolor="#666", linewidth=1.5))

    lbl_kw = dict(fontsize=11, ha="center", va="center",
                  bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none"))

    if use_diam:
        ax.annotate("", xy=(r, 0), xytext=(-r, 0),
                    arrowprops=dict(arrowstyle="<->", color="#2c3e50", lw=1.5))
        ax.text(0, r * 0.22, f"{d} {unit}", **lbl_kw)
    else:
        ax.plot([0, r], [0, 0], color="#2c3e50", linewidth=1.8)
        ax.plot(0, 0, "o", color="#2c3e50", markersize=4)
        ax.text(r / 2, r * 0.18, f"{r:g} {unit}", **lbl_kw)

    margin = r * 0.35
    ax.set_xlim(-r - margin, r + margin)
    ax.set_ylim(-r - margin, r + margin)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.patch.set_facecolor("white")
    plt.tight_layout()
    st.pyplot(fig, use_container_width=False)
    plt.close(fig)


def _render_cone_diagram(p, unit):
    r = p["r"]
    h = p["h"]
    use_diam = p["use_diam"]
    d = p.get("d")

    # Normalised visual coordinates so the cone always looks proportional
    vr, vh, ey = 1.0, 2.0, 0.28

    fig, ax = plt.subplots(figsize=(4, 4.5))

    # Base ellipse: dashed back arc, solid front arc
    ax.add_patch(patches.Arc((0, 0), 2 * vr, 2 * ey,
                              theta1=0, theta2=180,
                              edgecolor="#999", linewidth=1.2, linestyle="--"))
    ax.add_patch(patches.Arc((0, 0), 2 * vr, 2 * ey,
                              theta1=180, theta2=360,
                              edgecolor="#2c3e50", linewidth=2))

    # Sloping sides
    ax.plot([-vr, 0], [0, vh], color="#2c3e50", linewidth=2.5, zorder=3)
    ax.plot([vr, 0], [0, vh], color="#2c3e50", linewidth=2.5, zorder=3)

    # Height dashed line
    ax.plot([0, 0], [0, vh], color="#666", linestyle="--", linewidth=1.5, zorder=2)

    # Right-angle square at base of height
    sq = 0.1
    ax.add_patch(patches.Rectangle((0, 0), sq, sq, fill=False,
                                    edgecolor="#666", linewidth=1.2, zorder=4))

    lbl_kw = dict(fontsize=11, ha="center", va="center",
                  bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none"))

    ax.text(0.22, vh / 2, f"h = {h:g} {unit}", ha="left", va="center", fontsize=11,
            bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none"))

    if use_diam:
        ax.annotate("", xy=(vr, -ey * 1.6), xytext=(-vr, -ey * 1.6),
                    arrowprops=dict(arrowstyle="<->", color="#2c3e50", lw=1.5))
        ax.text(0, -ey * 3.0, f"d = {d:g} {unit}", **lbl_kw)
    else:
        ax.plot([0, vr], [-ey * 0.4, -ey * 0.4], color="#2c3e50", linewidth=1.8)
        ax.plot(0, 0, "o", color="#2c3e50", markersize=3)
        ax.text(vr / 2, -ey * 1.6, f"r = {r:g} {unit}", **lbl_kw)

    ax.set_xlim(-vr * 1.7, vr * 2.1)
    ax.set_ylim(-ey * 5, vh * 1.2)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.patch.set_facecolor("white")
    plt.tight_layout()
    st.pyplot(fig, use_container_width=False)
    plt.close(fig)


def _render_cylinder_diagram(p, unit):
    r = p["r"]
    h = p["h"]
    use_diam = p["use_diam"]
    d = p.get("d")

    # Normalised visual coordinates
    vr, vh, ey = 1.0, 2.5, 0.3

    fig, ax = plt.subplots(figsize=(4, 5))

    # Bottom ellipse (full solid — entirely visible)
    ax.add_patch(patches.Ellipse((0, 0), 2 * vr, 2 * ey, fill=False,
                                  edgecolor="#2c3e50", linewidth=2))

    # Top ellipse: dashed back arc, solid front arc
    ax.add_patch(patches.Arc((0, vh), 2 * vr, 2 * ey,
                              theta1=0, theta2=180,
                              edgecolor="#999", linewidth=1.2, linestyle="--"))
    ax.add_patch(patches.Arc((0, vh), 2 * vr, 2 * ey,
                              theta1=180, theta2=360,
                              edgecolor="#2c3e50", linewidth=2))

    # Side lines
    ax.plot([-vr, -vr], [0, vh], color="#2c3e50", linewidth=2.5, zorder=3)
    ax.plot([vr, vr], [0, vh], color="#2c3e50", linewidth=2.5, zorder=3)

    lbl_kw = dict(fontsize=11, ha="center", va="center",
                  bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none"))

    # Height double-headed arrow on the right
    hx = vr * 1.5
    ax.annotate("", xy=(hx, vh), xytext=(hx, 0),
                arrowprops=dict(arrowstyle="<->", color="#555", lw=1.2))
    ax.text(hx + 0.2, vh / 2, f"h = {h:g} {unit}", ha="left", va="center", fontsize=11)

    # Radius / diameter label on top face
    if use_diam:
        ax.annotate("", xy=(vr, vh + ey * 1.3), xytext=(-vr, vh + ey * 1.3),
                    arrowprops=dict(arrowstyle="<->", color="#2c3e50", lw=1.5))
        ax.text(0, vh + ey * 2.6, f"d = {d:g} {unit}", **lbl_kw)
    else:
        ax.plot([0, vr], [vh + ey * 0.2, vh + ey * 0.2], color="#2c3e50", linewidth=1.8)
        ax.plot(0, vh, "o", color="#2c3e50", markersize=3)
        ax.text(vr / 2, vh + ey * 1.6, f"r = {r:g} {unit}", **lbl_kw)

    ax.set_xlim(-vr * 1.5, vr * 3.2)
    ax.set_ylim(-ey * 2.5, vh + ey * 4.5)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.patch.set_facecolor("white")
    plt.tight_layout()
    st.pyplot(fig, use_container_width=False)
    plt.close(fig)


def _render_bar_chart(p):
    categories = p["categories"]
    g1 = p["group1_data"]
    g2 = p["group2_data"]
    g1_name = p["group1_name"]
    g2_name = p["group2_name"]

    x = np.arange(len(categories))
    width = 0.38

    fig, ax = plt.subplots(figsize=(9, 5))
    ax.bar(x - width / 2, g1, width, label=g1_name, color="#2c3e50")
    ax.bar(x + width / 2, g2, width, label=g2_name, color="#95a5a6")

    max_val = max(max(g1), max(g2))
    ax.set_ylim(0, max_val + 5)
    ax.set_xticks(x)
    ax.set_xticklabels(categories)
    ax.set_xlabel(p.get("x_label", "Category"), fontsize=11)
    ax.set_ylabel(p.get("y_label", "Frequency"), fontsize=11)
    ax.set_title(p.get("title", "Bar Chart"), fontsize=13, fontweight="bold")
    ax.legend(loc="upper right")
    ax.yaxis.set_major_locator(plt.MultipleLocator(5))
    ax.grid(axis="y", linestyle="--", alpha=0.5)
    fig.patch.set_facecolor("white")
    plt.tight_layout()
    st.pyplot(fig, use_container_width=False)
    plt.close(fig)


def _text_color_for(hex_color):
    """White text on a dark wedge, black text on a light one (perceived-luminance threshold)."""
    hex_color = hex_color.lstrip("#")
    r, g, b = (int(hex_color[i:i + 2], 16) for i in (0, 2, 4))
    luminance = 0.299 * r + 0.587 * g + 0.114 * b
    return "black" if luminance > 140 else "white"


def _render_pie_chart(p):
    """Generic pie chart diagram: a full pie, every wedge in its own colour (no grey/blank
    filler) — `categories`/`angles` define the wedges, summing to 360. Optional: `colors` (one
    per category — defaults to a fixed palette, cycled); `wedge_labels` (one per category,
    defaults to "<angle>°" — pass "" to leave a wedge unlabelled, or "?" for a missing/target
    angle); `show_labels` (whether matplotlib draws the category name directly next to each
    wedge, default True — turn off when using `show_legend` instead, SQA-exam style: angles only
    on the wedges, names in a colour-swatch key to the right); `show_legend` (draw that key from
    `categories`/`colors`, default False); `caption` (title text above the chart, e.g. a
    reference amount/total)."""
    categories = p["categories"]
    angles = p["angles"]
    wedge_labels = p.get("wedge_labels", [f"{a}°" for a in angles])
    colors = p.get("colors") or (
        ["#3498db", "#2ecc71", "#e74c3c", "#f39c12", "#9b59b6", "#1abc9c"] * (len(categories) // 6 + 1)
    )[:len(categories)]
    caption = p.get("caption", "")
    show_legend = p.get("show_legend", False)

    fig, ax = plt.subplots(figsize=(8.5, 5) if show_legend else (7, 5))
    wedges, _ = ax.pie(
        angles,
        labels=categories if p.get("show_labels", not show_legend) else None,
        colors=colors,
        startangle=90,
        counterclock=False,
        wedgeprops={"edgecolor": "white", "linewidth": 2},
    )

    if show_legend:
        ax.legend(wedges, categories, loc="center left", bbox_to_anchor=(1.02, 0.5),
                   frameon=False, fontsize=11)

    for wedge, label, color in zip(wedges, wedge_labels, colors):
        if not label:
            continue
        theta = np.radians((wedge.theta1 + wedge.theta2) / 2)
        r = 0.6
        ax.text(r * np.cos(theta), r * np.sin(theta), label,
                ha="center", va="center", fontsize=10, fontweight="bold",
                color=_text_color_for(color))

    if caption:
        ax.set_title(caption, fontsize=10, pad=12)
    fig.patch.set_facecolor("white")
    if show_legend:
        plt.tight_layout(rect=[0, 0, 0.72, 1])
    else:
        plt.tight_layout()
    st.pyplot(fig, use_container_width=False)
    plt.close(fig)


def _render_gantt_chart(p):
    """Gantt chart: one bar per task, positioned at its EST and running for its duration.
    Non-critical tasks get a hatched extension out to their LFT, showing their float."""
    tasks = p["tasks"]
    est = p["est"]
    durations = p["durations"]
    lft = p["lft"]
    critical = set(p["critical"])
    unit = p.get("unit", "hours")

    fig, ax = plt.subplots(figsize=(9, max(3, 0.5 * len(tasks) + 1)))
    y_positions = list(range(len(tasks)))[::-1]

    for y, t in zip(y_positions, tasks):
        start = est[t]
        dur = durations[t]
        ax.barh(y, dur, left=start, height=0.6, color="#2c3e50", zorder=3)
        if t not in critical:
            float_len = lft[t] - (start + dur)
            if float_len > 0:
                ax.barh(y, float_len, left=start + dur, height=0.6, facecolor="none",
                        edgecolor="#2c3e50", hatch="///", linewidth=1.2, zorder=3)

    ax.set_yticks(y_positions)
    ax.set_yticklabels(tasks)
    ax.set_ylabel("task", fontsize=11)
    ax.set_xlabel(f"time ({unit})", fontsize=11)
    max_t = max(lft.values())
    ax.set_xlim(0, max_t + 1)
    ax.xaxis.set_major_locator(plt.MultipleLocator(max(1, max_t // 15)))
    ax.grid(axis="x", linestyle="--", alpha=0.4, zorder=0)
    fig.patch.set_facecolor("white")
    plt.tight_layout()
    st.pyplot(fig, use_container_width=False)
    plt.close(fig)


def _render_blood_pressure(p):
    systolic = p["systolic"]
    diastolic = p["diastolic"]

    fig, ax = plt.subplots(figsize=(6, 6))

    # Red background (high blood pressure — whole chart)
    ax.add_patch(patches.Rectangle((40, 70), 60, 120, facecolor="#e74c3c", alpha=0.6, zorder=1))

    # Pre-high (yellow): diastolic 80–90, systolic 120–140
    ax.add_patch(patches.Rectangle((80, 120), 10, 20, facecolor="#f39c12", alpha=0.9, zorder=2))
    ax.text(85, 130, "Pre-high\nblood\npressure", ha="center", va="center",
            fontsize=7, zorder=5, color="black")

    # Ideal (green): diastolic 60–80, systolic 90–120
    ax.add_patch(patches.Rectangle((60, 90), 20, 30, facecolor="#27ae60", alpha=0.9, zorder=2))
    ax.text(70, 105, "Ideal\nblood\npressure", ha="center", va="center",
            fontsize=7, zorder=5, color="white")

    # Low (purple): diastolic 40–60, systolic 70–90
    ax.add_patch(patches.Rectangle((40, 70), 20, 20, facecolor="#8e44ad", alpha=0.9, zorder=2))
    ax.text(50, 80, "Low", ha="center", va="center", fontsize=8, zorder=5, color="white")

    ax.text(90, 170, "High blood pressure", ha="center", va="center",
            fontsize=9, color="white", zorder=5, fontweight="bold")

    # Mark the reading
    ax.plot(diastolic, systolic, "ko", markersize=10, zorder=10)
    ax.plot(diastolic, systolic, "wo", markersize=5, zorder=11)
    ax.axhline(systolic, color="black", linestyle="--", linewidth=0.8, alpha=0.5, zorder=6)
    ax.axvline(diastolic, color="black", linestyle="--", linewidth=0.8, alpha=0.5, zorder=6)

    ax.set_xlim(40, 100)
    ax.set_ylim(70, 190)
    ax.set_xlabel("Diastolic", fontsize=12)
    ax.set_ylabel("Systolic", fontsize=12)
    ax.set_title("Blood Pressure Chart", fontsize=13, fontweight="bold")
    ax.xaxis.set_major_locator(plt.MultipleLocator(10))
    ax.yaxis.set_major_locator(plt.MultipleLocator(10))
    ax.grid(True, linestyle="--", alpha=0.3, zorder=0)

    fig.patch.set_facecolor("white")
    plt.tight_layout()
    st.pyplot(fig, use_container_width=False)
    plt.close(fig)
