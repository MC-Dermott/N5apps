import streamlit as st
from core.ui.tax_bands_widget import render_tax_band_simulator
from core.ui.bus_stop_division_widget import render_bus_stop_division_widget
from core.ui.frequency_table_widget import render_frequency_table_widget
from core.ui.column_calculation_widget import render_column_calculation_widget
from core.ui.lattice_multiplication_widget import render_lattice_multiplication_widget
from core.ui.rounding_number_line_widget import render_rounding_number_line_widget
from core.ui.fraction_simplifier_widget import render_fraction_simplifier_widget
from core.ui.time_bar_widget import render_time_bar_widget
from core.ui.numeracy_scaffold_embed import (
    render_decimal_mul_div_widget,
    render_scale_stepper_widget,
)
from core.models.answers import clock_answers_match, tolerance_answers_match


def _build_duration_str(h, m):
    h, m = int(h), int(m)
    h_word = f"{h} hour{'s' if h != 1 else ''}"
    m_word = f"{m} minute{'s' if m != 1 else ''}"
    if h == 0:
        return m_word
    if m == 0:
        return h_word
    return f"{h_word} {m_word}"


def _parse_numeric(s):
    s = str(s).strip().replace(",", "")
    try:
        return float(s)
    except ValueError:
        if "/" in s:
            try:
                num, den = s.split("/", 1)
                return float(num.strip()) / float(den.strip())
            except (ValueError, ZeroDivisionError):
                pass
    return None


def _is_correct(user_input, expected):
    clock = clock_answers_match(user_input, expected)
    if clock is not None:
        return clock
    tol = tolerance_answers_match(user_input, expected)
    if tol is not None:
        return tol
    student = _parse_numeric(str(user_input))
    exp = _parse_numeric(expected)
    if student is not None and exp is not None:
        if abs(exp) < 1e-9:
            return abs(student) < 0.01
        if abs(exp) <= 1.0:
            return abs(student - exp) <= 0.005
        return abs(student - exp) / abs(exp) <= 0.02
    return str(user_input).strip().lower() == str(expected).strip().lower()


def render_scaffold(question, suffix=""):
    if not question.scaffold_steps:
        return
    with st.expander("🔍 Step-by-step scaffold"):
        for i, step in enumerate(question.scaffold_steps):
            st.markdown(f"**Step {i + 1}:** {step['prompt']}")

            inp_key = f"scaf_{question.qid}_{suffix}_{i}_inp"
            chk_key = f"scaf_{question.qid}_{suffix}_{i}_chk"
            ok_key = f"scaf_{question.qid}_{suffix}_{i}_ok"

            if step.get("answer_type") == "duration":
                col_h, col_hlbl, col_m, col_mlbl, col_btn = st.columns([1.2, 0.5, 1.2, 0.5, 1])
                with col_h:
                    h = st.number_input("Hours", min_value=0, value=0, step=1,
                                        label_visibility="collapsed",
                                        key=f"scaf_{question.qid}_{suffix}_{i}_h")
                with col_hlbl:
                    st.write("")
                    st.markdown("hrs")
                with col_m:
                    m = st.number_input("Minutes", min_value=0, max_value=59, value=0, step=1,
                                        label_visibility="collapsed",
                                        key=f"scaf_{question.qid}_{suffix}_{i}_m")
                with col_mlbl:
                    st.write("")
                    st.markdown("mins")
                with col_btn:
                    st.write("")
                    st.write("")
                    if st.button("Check", key=f"scaf_{question.qid}_{suffix}_{i}_btn"):
                        user_val = _build_duration_str(h, m)
                        st.session_state[chk_key] = True
                        st.session_state[ok_key] = _is_correct(user_val, step["answer"])
            else:
                col1, col2 = st.columns([3, 1])
                with col1:
                    if step.get("options"):
                        user_val = st.selectbox("Answer:", step["options"], index=None,
                                                placeholder="Choose…", key=inp_key) or ""
                    else:
                        user_val = st.text_input("Answer:", key=inp_key, label_visibility="visible")
                with col2:
                    st.write("")
                    st.write("")
                    if st.button("Check", key=f"scaf_{question.qid}_{suffix}_{i}_btn"):
                        st.session_state[chk_key] = True
                        st.session_state[ok_key] = _is_correct(user_val, step["answer"])

            if st.session_state.get(chk_key):
                if st.session_state.get(ok_key):
                    st.success("✓ Correct!")
                else:
                    st.error("✗ Not quite — check your working and try again.")

            if i < len(question.scaffold_steps) - 1:
                st.divider()


def render_simulation(question):
    """Renders any interactive widget/simulation for this question in its own
    expander, separate from the scaffold. Dispatch on question.metadata["diagram"]
    the same way as scaffold widgets previously did — add new "elif" branches here
    for future simulations rather than embedding them in render_scaffold."""
    if question.metadata.get("diagram") == "tax_bands":
        with st.expander("🎮 Simulation"):
            render_tax_band_simulator(**question.metadata["diagram_params"])
    elif question.metadata.get("diagram") == "bus_stop_division":
        with st.expander("🎮 Interactive Scaffold"):
            render_bus_stop_division_widget(**question.metadata["diagram_params"])
    elif question.metadata.get("diagram") == "frequency_table_angles":
        with st.expander("🎮 Simulation"):
            render_frequency_table_widget(**question.metadata["diagram_params"])
    elif question.metadata.get("diagram") == "column_calculation":
        with st.expander("🎮 Simulation"):
            render_column_calculation_widget(**question.metadata["diagram_params"])
    elif question.metadata.get("diagram") == "lattice_multiplication":
        with st.expander("🎮 Simulation"):
            render_lattice_multiplication_widget(**question.metadata["diagram_params"])
    elif question.metadata.get("diagram") == "rounding_number_line":
        with st.expander("🎮 Simulation"):
            render_rounding_number_line_widget(**question.metadata["diagram_params"])
    elif question.metadata.get("diagram") == "fraction_simplifier":
        with st.expander("🎮 Simulation"):
            render_fraction_simplifier_widget(**question.metadata["diagram_params"])
    elif question.metadata.get("diagram") == "time_bar":
        with st.expander("🎮 Interactive Time Bar"):
            render_time_bar_widget(**question.metadata["diagram_params"])
    elif question.metadata.get("diagram") == "decimal_column":
        with st.expander("🎮 Interactive Scaffold"):
            params = question.metadata["diagram_params"]
            a, b = str(params["a"]), str(params["b"])
            dp = max(len(n.partition(".")[2]) for n in (a, b))
            render_column_calculation_widget(float(a), float(b), params["op"], dp=dp)
    elif question.metadata.get("diagram") == "decimal_mul_div":
        with st.expander("🎮 Interactive Scaffold"):
            render_decimal_mul_div_widget(**question.metadata["diagram_params"])
    elif question.metadata.get("simulation") == "scale_stepper":
        with st.expander("🎮 Interactive Scaffold"):
            render_scale_stepper_widget(**question.metadata["simulation_params"])
