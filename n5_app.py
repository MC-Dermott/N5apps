import logging

import streamlit as st

logging.basicConfig(level=logging.INFO)

from core.engine.session_manager import (
    initialise_session, reset_test, reset_numeracy_assessment, reset_unit_assessment,
)
from core.engine.question_factory import generate_question, get_levels, QUAL_REGISTRY, calc_mode_available
from core.ui.question_ui import render_question, render_question_header
from core.ui.multipart_ui import render_multipart_practice
from core.ui.scaffold_ui import render_scaffold, render_simulation
from core.ui.working_tools import render_working_tools
from core.ui.notes_ui import render_notes, render_examples, split_notes_and_example
from core.ui.solution_ui import render_solution, render_common_mistake
from core.ui.test_ui import render_test
from core.ui.numeracy_assessment_ui import render_numeracy_assessment
from core.ui.unit_assessment_ui import render_unit_assessment
from core.ui.auth_ui import render_auth, render_change_password
from core.auth.auth import login_as_admin
from core.ui.dashboard_ui import render_dashboard
from core.ui.student_dashboard_ui import render_student_dashboard
from core.ui.assignments_ui import render_my_assignments, render_assignment_runner, render_teacher_assignments
from core.ui.revision_guide_ui import render_revision_guide
from core.ui.past_paper_ui import render_past_papers, reset_past_paper
from core.data.past_papers import get_past_paper_units, get_past_paper_topics
from core.db.assignments import outstanding_count
from core.db.tracker import save_practice_attempt
from core.models.answers import clock_answers_match, tolerance_answers_match

initialise_session()

from core.ui.pen_ui import render_pen
render_pen()   # write-on-the-page pen, shared with the revision sites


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


def _answers_match(user, expected):
    clock = clock_answers_match(user, expected)
    if clock is not None:
        return clock
    tol = tolerance_answers_match(user, expected)
    if tol is not None:
        return tol
    u = _parse_numeric(user)
    e = _parse_numeric(expected)
    if u is not None and e is not None:
        return abs(u - e) < 0.01
    return str(user).strip().lower() == str(expected).strip().lower()


st.set_page_config(page_title="Applications of Maths Practice")

if "submitted" not in st.session_state:
    st.session_state.submitted = False


def _do_logout():
    for key in ["user", "qualification", "submitted", "last_qualification",
                "last_topic", "last_question_type", "last_tracked_qid",
                "show_dashboard", "show_student_dashboard", "show_assignments",
                "show_teacher_assignments", "active_assignment",
                "show_revision_guide", "revision_goto"]:
        st.session_state.pop(key, None)
    reset_test()
    reset_numeracy_assessment()
    reset_unit_assessment()


def _render_auth_button():
    """Top-right login/logout button, shown on every page."""
    user = st.session_state.get("user")
    if user:
        st.caption(f"**{user['username']}**")
        if st.button("Log out", key="logout_corner"):
            _do_logout()
            st.rerun()
        if st.button("Change password", key="change_pw_corner"):
            st.session_state.show_change_password = True
            st.rerun()


# --- Auth page ---
if st.session_state.get("show_auth"):
    if st.button("← Back"):
        st.session_state.pop("show_auth", None)
        st.rerun()
    render_auth()
    st.stop()

user = st.session_state.get("user")  # None if not logged in

# --- Admin bypass: visiting the app with ?admin_key=<ADMIN_KEY secret> in the URL
# logs you straight in as the configured admin account, skipping the login form. ---
if not user:
    admin_key = st.query_params.get("admin_key")
    if admin_key:
        admin_user = login_as_admin(admin_key)
        # Strip the key from the address bar so it doesn't linger in browser history.
        del st.query_params["admin_key"]
        if admin_user:
            st.session_state.user = admin_user
            user = admin_user

# --- Login gate: block all access until authenticated ---
if not user:
    render_auth()
    st.stop()

# --- Change password page ---
if st.session_state.get("show_change_password") and user:
    if st.button("← Back"):
        st.session_state.pop("show_change_password", None)
        st.rerun()
    render_change_password(user)
    st.stop()

# --- Student progress dashboard ---
if st.session_state.get("show_student_dashboard"):
    st.title("Applications of Maths Practice")
    col_back, col_corner = st.columns([5, 1])
    with col_back:
        if st.button("← Back"):
            st.session_state.pop("show_student_dashboard", None)
            st.rerun()
    with col_corner:
        _render_auth_button()
    render_student_dashboard(user)
    st.stop()

# --- Teacher dashboard ---
if st.session_state.get("show_dashboard"):
    st.title("Applications of Maths Practice")
    col_back, col_corner = st.columns([5, 1])
    with col_back:
        if st.button("← Back to practice"):
            st.session_state.pop("show_dashboard", None)
            st.rerun()
    with col_corner:
        _render_auth_button()
    render_dashboard()
    st.stop()

# --- Revision guide ---
if st.session_state.get("show_revision_guide"):
    st.title("Applications of Maths Practice")
    col_back, col_corner = st.columns([5, 1])
    with col_back:
        if st.button("← Back"):
            st.session_state.pop("show_revision_guide", None)
            st.rerun()
    with col_corner:
        _render_auth_button()
    render_revision_guide(user)
    st.stop()

# --- Assignments pages ---
if st.session_state.get("show_assignments") or st.session_state.get("show_teacher_assignments"):
    st.title("Applications of Maths Practice")
    col_back, col_corner = st.columns([5, 1])
    with col_back:
        if st.button("← Back"):
            for key in ("show_assignments", "show_teacher_assignments", "active_assignment"):
                st.session_state.pop(key, None)
            reset_test()
            reset_unit_assessment()
            st.rerun()
    with col_corner:
        _render_auth_button()
    if st.session_state.get("show_teacher_assignments"):
        render_teacher_assignments(user)
    elif st.session_state.get("active_assignment"):
        render_assignment_runner(user)
    else:
        render_my_assignments(user)
    st.stop()

# --- Homepage: qualification selection ---
if "qualification" not in st.session_state:
    st.title("Applications of Maths Practice")

    col_title, col_corner = st.columns([5, 1])
    with col_corner:
        _render_auth_button()

    if user and user["role"] == "teacher":
        if st.button("📊 Teacher Dashboard", use_container_width=True):
            st.session_state.show_dashboard = True
            st.rerun()
        if st.button("📝 Set & Track Assignments", use_container_width=True):
            st.session_state.show_teacher_assignments = True
            st.rerun()
        st.write("")

    if user and user["role"] != "teacher":
        todo = outstanding_count(user)
        if st.button("📝 My Assignments" + (f" ({todo} to do)" if todo else ""), use_container_width=True,
                     type="primary" if todo else "secondary"):
            st.session_state.show_assignments = True
            st.rerun()
        st.write("")
        if st.button("🧭 My Revision Guide", use_container_width=True):
            st.session_state.show_revision_guide = True
            st.rerun()
        st.write("")

    if st.button("📈 My Progress", use_container_width=True):
        st.session_state.show_student_dashboard = True
        st.rerun()
    st.write("")

    st.write("Choose your level to get started.")
    st.write("")

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        if st.button("National 4", use_container_width=True):
            st.session_state.qualification = "National 4"
            st.rerun()
    with col2:
        if st.button("National 5", use_container_width=True):
            st.session_state.qualification = "National 5"
            st.rerun()
    with col3:
        if st.button("Higher", use_container_width=True):
            st.session_state.qualification = "Higher"
            st.rerun()
    with col4:
        if st.button("N5 Numeracy", use_container_width=True):
            st.session_state.qualification = "N5 Numeracy"
            st.rerun()
    st.stop()

qualification = st.session_state.qualification

st.title("Applications of Maths Practice")

col_info, col_corner = st.columns([5, 1])
with col_info:
    label = f"Level: **{qualification}**"
    if user:
        label += f" | **{user['username']}**"
    st.caption(label)
with col_corner:
    _render_auth_button()

if st.button("← Change Level"):
    st.session_state.pop("qualification", None)
    st.session_state.submitted = False
    reset_test()
    reset_numeracy_assessment()
    reset_unit_assessment()
    st.rerun()

if st.session_state.get("last_qualification") != qualification:
    st.session_state.last_qualification = qualification
    st.session_state.submitted = False
    reset_test()
    reset_numeracy_assessment()
    reset_unit_assessment()

st.divider()

# --- Mode and topic selection ---
_mode_options = ["Practice", "Test", "Unit Assessment"]
if qualification == "N5 Numeracy":
    _mode_options.append("Practice Assessment")
if get_past_paper_units(qualification):
    _mode_options.append("Past Paper Questions")
goto = st.session_state.pop("revision_goto", None)  # set by the Revision Guide's "Practise" buttons
if goto and goto["question_type"] in QUAL_REGISTRY[qualification].get(goto["unit"], {}):
    st.session_state[f"mode_{qualification}"] = "Practice"
    st.session_state[f"unit_{qualification}"] = goto["unit"]
    st.session_state[f"qtype_{qualification}_{goto['unit']}"] = goto["question_type"]
    st.session_state.quiz["current_question"] = None
mode = st.radio("Mode", _mode_options, horizontal=True, index=0, key=f"mode_{qualification}")

if st.session_state.mode != mode:
    st.session_state.mode = mode
    st.session_state.submitted = False
    reset_test()
    reset_unit_assessment()
    reset_past_paper()
    if mode != "Practice Assessment":
        reset_numeracy_assessment()

user_id = user["id"] if user else None

# --- N5 Numeracy Practice Assessment shortcut ---
if mode == "Practice Assessment":
    render_numeracy_assessment(user_id=user_id)
    st.stop()

# --- Past Paper Questions: has its own topic list, which includes skills the app has no practice questions for ---
if mode == "Past Paper Questions":
    paper_unit = st.selectbox("Choose Unit", get_past_paper_units(qualification), key=f"pp_unit_{qualification}")
    paper_topic = st.selectbox("Choose Topic", get_past_paper_topics(qualification, paper_unit),
                               key=f"pp_topic_{qualification}_{paper_unit}")
    if st.session_state.get("last_past_paper_topic") != (qualification, paper_unit, paper_topic):
        st.session_state.last_past_paper_topic = (qualification, paper_unit, paper_topic)
        reset_past_paper()
    st.divider()
    render_past_papers(qualification, paper_unit, paper_topic)
    st.stop()

# --- Unit Assessment shortcut: 10 random questions, harder levels, across a unit ---
if mode == "Unit Assessment":
    unit_topic = st.selectbox("Choose Unit", list(QUAL_REGISTRY[qualification].keys()))

    if st.session_state.get("last_unit_assessment_topic") != unit_topic:
        st.session_state.last_unit_assessment_topic = unit_topic
        reset_unit_assessment()

    unit_calc_mode = False
    if qualification != "Higher":
        unit_calc_choice = st.radio("Calculator", ["Calculator", "Non-calculator"], horizontal=True, index=0)
        unit_calc_mode = unit_calc_choice == "Non-calculator"

    if st.session_state.get("last_unit_assessment_calc_mode") != unit_calc_mode:
        st.session_state.last_unit_assessment_calc_mode = unit_calc_mode
        reset_unit_assessment()

    render_unit_assessment(unit_topic, qualification=qualification, user_id=user_id, calc_mode=unit_calc_mode)
    st.stop()

st.divider()

# --- Unit and topic selection ---
topic_registry = QUAL_REGISTRY[qualification]


def _jump_to_topic(unit, qtype, search_key):
    """Button callback: point the Unit / Topic selectors at a search result and clear the search box."""
    st.session_state[f"unit_{qualification}"] = unit
    st.session_state[f"qtype_{qualification}_{unit}"] = qtype
    st.session_state[search_key] = ""


_search_key = f"topic_search_{qualification}"
_query = st.text_input("Search for a topic", key=_search_key, placeholder="e.g. ratio, percentages, sine rule…")
_words = _query.lower().split()
if _words:
    _matches = [(u, t) for u, types in topic_registry.items() for t in types
                if all(w in f"{u} {t}".lower() for w in _words)]
    if not _matches:
        st.caption("No topics match that search.")
    for _i, (_u, _t) in enumerate(_matches[:10]):
        st.button(f"{_t}  ·  {_u}", key=f"search_hit_{qualification}_{_i}", use_container_width=True,
                  on_click=_jump_to_topic, args=(_u, _t, _search_key))
    if len(_matches) > 10:
        st.caption(f"Showing 10 of {len(_matches)} matches — type more to narrow it down.")

topic = st.selectbox("Choose Unit", list(topic_registry.keys()), key=f"unit_{qualification}")

if st.session_state.get("last_topic") != topic:
    st.session_state.last_topic = topic
    st.session_state.submitted = False
    reset_test()

question_types = list(topic_registry[topic].keys())
question_type = st.selectbox("Choose Topic", question_types, key=f"qtype_{qualification}_{topic}")

if st.session_state.get("last_question_type") != question_type:
    st.session_state.last_question_type = question_type
    st.session_state.submitted = False
    reset_test()

# --- Level selection (not for Test: a Test mixes all of a Topic's levels) ---
levels = get_levels(topic, question_type, qualification)
selected_level = None

if levels and mode != "Test":
    level_options = ["All Question Types"] + list(levels.keys())
    level_choice = st.selectbox("Choose Question Type", level_options)
    selected_level = None if level_choice == "All Question Types" else level_choice

# --- Calculator / Non-calculator (only where a non-calculator variant exists;
# stays hidden otherwise so the UI doesn't grow a dead control per topic) ---
calc_mode = False
if qualification != "Higher" and calc_mode_available(topic, question_type, level=selected_level, qualification=qualification):
    calc_choice = st.radio("Calculator", ["Calculator", "Non-calculator"], horizontal=True, index=0)
    calc_mode = calc_choice == "Non-calculator"

if st.session_state.get("last_calc_mode") != calc_mode:
    st.session_state.last_calc_mode = calc_mode
    st.session_state.submitted = False
    reset_test()

# --- Mode routing ---
if mode == "Test":
    render_test(topic, question_type, qualification=qualification, user_id=user_id, calc_mode=calc_mode)

else:
    quiz = st.session_state.quiz

    # --- Notes: shown before generating a question, so it reflects a
    # lightweight preview question for this topic/type/level until an actual
    # question exists, then switches to that question's own notes. ---
    notes_container = st.container()

    if st.button("Generate Question"):
        quiz["current_question"] = generate_question(topic, question_type, level=selected_level, qualification=qualification, calc_mode=calc_mode)
        st.session_state.submitted = False
        st.session_state.pop("last_tracked_qid", None)
        st.rerun()

    question = quiz.get("current_question")

    if question:
        notes_source = question.notes
    else:
        notes_key = (qualification, topic, question_type, selected_level)
        if quiz.get("notes_key") != notes_key:
            quiz["notes_key"] = notes_key
            preview_question = generate_question(topic, question_type, level=selected_level, qualification=qualification)
            quiz["preview_notes"] = preview_question.notes
        notes_source = quiz.get("preview_notes", "")

    concept_text, example_text = split_notes_and_example(notes_source)
    with notes_container:
        render_notes(concept_text)

    if question and question.parts:
        render_question_header(question)
        parts_submitted = [f"mp_{question.qid}_{i}" in st.session_state for i in range(len(question.parts))]
        if not all(parts_submitted):
            render_examples(example_text)
            render_simulation(question)
            render_working_tools(question)
        st.divider()

        all_done, all_correct = render_multipart_practice(question, _answers_match)

        if all_done and user_id and st.session_state.get("last_tracked_qid") != question.qid:
            save_practice_attempt(user_id, qualification, topic, question_type, all_correct)
            st.session_state.last_tracked_qid = question.qid

    elif question:
        top_answer = render_question(question, suffix="top")

        if not st.session_state.submitted:
            render_examples(example_text)
            render_scaffold(question, suffix="main")
            render_simulation(question)
            render_working_tools(question)

        if st.button("Submit Answer", key="submit_top"):
            st.session_state.submitted = True
            st.rerun()

        if st.session_state.submitted:
            user_answer = top_answer.strip()
            correct = _answers_match(user_answer, question.correct_answer)

            if user_id and st.session_state.get("last_tracked_qid") != question.qid:
                save_practice_attempt(user_id, qualification, topic, question_type, correct)
                st.session_state.last_tracked_qid = question.qid

            if correct:
                st.success("✅ Correct!")
            else:
                st.error(f"❌ Incorrect. Correct answer: {question.correct_answer}")
                render_common_mistake(question, user_answer)

            render_solution(question)
