"""Reading scales, SQA style: an instrument with TWO scales (a gauge in psi and bar, a speedometer in mph and km/h, a thermometer in °C and °F).
The needle (or red line) is drawn at a value on one scale; the pupil reads the other scale. Answers are read between marks, so they are marked
within a tolerance of half a small gap on the scale being read (`ToleranceAnswer`). Past papers: 2018 Q4, 2019 Q4, 2021 Q4, 2022 Q1, 2023 Q2, 2024 Q1, 2026 Q1 (Paper 1)."""
import random

from core.models.answers import ToleranceAnswer
from core.models.question_model import Question, make_part, multipart_worked_solution

TOPIC = "Numeracy"
QTYPE = "Reading Scales"
_DIAG = "topics.numeracy.core_skills_diagrams"

NOTES = """
**Reading an instrument with two scales:**

1. Find the scale for the **unit you are given** and the scale for the **unit you are asked for**.
2. On the scale you are **asked for**, look at two numbered marks next to each other, and work out what **one small gap** is worth
   (difference ÷ number of gaps).
3. Put your eye along the needle (or line) to the scale you are asked for. Count small gaps from the nearest number.
4. Write the reading **with its unit**. You are reading between marks, so a value very close to yours is accepted.

⚠ Don't read the scale you were already given. The number you are given is not the answer.
"""

# name, context sentences, (unit, max, major, minor) of the outer scale A, (unit, major, minor) of the inner scale B, B per A
DIALS = [
    dict(kind="tyre pressure gauge", who=["Lorry", "Van", "Bus", "Trailer"], noun="tyre pressure",
         a=("psi", 160, 20, 5), b=("bar", 1, 0.2), ratio=1 / 14.5038, lo=10, hi=150),
    dict(kind="tyre pressure gauge", who=["Bike", "Car", "Tractor"], noun="tyre pressure",
         a=("kPa", 400, 100, 10), b=("psi", 10, 1), ratio=1 / 6.89476, lo=40, hi=380),
    dict(kind="speedometer", who=["Lorry", "Van", "Minibus", "Coach"], noun="speed",
         a=("mph", 100, 10, 2), b=("km/h", 20, 5), ratio=1.609344, lo=10, hi=96),
]
THERMOS = dict(c=(-20, 50, 10, 2), f=(10, 2), lo=-18, hi=48)


def _nice(x):
    return round(x + 1e-12, 2)


def _fmt(x):
    return format(float(x), "g")


def _gap(minor_ticks):
    return minor_ticks


def _tolerance_answer(value, minor):
    return ToleranceAnswer(_nice(value), minor / 2)


def _accept(ans):
    return f"{_fmt(float(ans) - ans.tol)} to {_fmt(float(ans) + ans.tol)}"


# ---------------------------------------------------------------- dials
def _dial_setup(forward=None):
    d = random.choice(DIALS)
    forward = random.random() < 0.6 if forward is None else forward       # given on outer scale, read the inner one?
    a_unit, a_max, a_major, a_minor = d["a"]
    b_unit, b_major, b_minor = d["b"]
    ratio = d["ratio"]
    if forward:
        given_unit, ask_unit, ask_minor, ask_major = a_unit, b_unit, b_minor, b_major
        ticks = [v for v in range(0, a_max + 1) if v % a_minor == 0 and d["lo"] <= v <= d["hi"]]
        v = random.choice(ticks)
        needle_a, answer = v, v * ratio
        given, given_minor, given_major = v, a_minor, a_major
        factor_text = f"{a_unit} → {b_unit}"
    else:
        given_unit, ask_unit, ask_minor, ask_major = b_unit, a_unit, a_minor, a_major
        b_max = a_max * ratio
        ticks = [round(i * b_minor, 6) for i in range(1, int(b_max / b_minor))
                 if d["lo"] * ratio <= i * b_minor <= d["hi"] * ratio]
        v = random.choice(ticks)
        needle_a, answer = v / ratio, v / ratio
        given, given_minor, given_major = v, b_minor, b_major
        factor_text = f"{b_unit} → {a_unit}"
    ans = _tolerance_answer(answer, ask_minor)
    diagram = {"diagram": "composite_shape", "diagram_params": {
        "module_path": _DIAG, "kind": "dial", "width": 380,
        "args": [a_unit, a_max, a_major, a_minor, b_unit, ratio, b_major, b_minor, float(needle_a)]}}
    return dict(d=d, ans=ans, given=given, given_unit=given_unit, ask_unit=ask_unit, ask_minor=ask_minor, ask_major=ask_major,
                diagram=diagram, a_unit=a_unit, b_unit=b_unit, needle_a=needle_a, who=random.choice(d["who"]))


def _read_steps(unit, minor, major, ans):
    gaps = round(major / minor)
    return [
        {"prompt": f"Look at the **{unit}** scale. How many small gaps are there between two numbered marks?", "answer": gaps},
        {"prompt": f"What is one small gap worth on the {unit} scale? ({_fmt(major)} ÷ {gaps})", "answer": float(_fmt(minor))},
        {"prompt": f"Follow the needle to the {unit} scale. What is the reading in {unit}?", "answer": ans},
    ]


def _worked_read(unit, minor, major, ans):
    gaps = round(major / minor)
    return [f"On the {unit} scale, {gaps} small gaps between numbered marks: one gap = {_fmt(major)} ÷ {gaps} = {_fmt(minor)} {unit}.",
            f"The needle is at about **{_fmt(float(ans))} {unit}**. (Any reading from {_accept(ans)} is accepted.)"]


def generate_reading_scales_l3():
    """A gauge with two scales: read the other unit."""
    s = _dial_setup()
    d, ans = s["d"], s["ans"]
    q = Question(
        question_text=f"{s['who']}'s {d['noun']} is shown on a {d['kind']}. The needle points to **{_fmt(s['given'])} {s['given_unit']}**.\n\n"
                      f"What is the {d['noun']} in **{s['ask_unit']}**? Read it from the {s['ask_unit']} scale.",
        correct_answer=ans, topic=TOPIC, question_type=QTYPE,
        scaffold_steps=_read_steps(s["ask_unit"], s["ask_minor"], s["ask_major"], ans),
        worked_solution=_worked_read(s["ask_unit"], s["ask_minor"], s["ask_major"], ans),
        notes=NOTES, metadata=dict(s["diagram"]))
    q.distractors = [{"value": float(s["given"]), "mistake": f"You gave the {s['given_unit']} number you were already told. Read the {s['ask_unit']} scale instead."}]
    return q


def generate_reading_scales_l5():
    """A gauge with two scales, then decide if it is safe / within a limit."""
    s = _dial_setup(forward=True)
    d, ans = s["d"], s["ans"]
    ask_unit, ask_minor = s["ask_unit"], s["ask_minor"]
    value = float(ans)
    if d["kind"] == "speedometer":
        # a limit given in the unit being read (e.g. mph) when the needle is shown in the other (km/h)... here needle is on mph, limit in km/h
        limit = round(value * random.choice([0.8, 0.88, 1.12, 1.2]) / 5) * 5
        while abs(limit - value) < 2.5 * ask_minor:
            limit += 5
        ok = value <= limit
        cond = f"The speed limit on this road is **{_fmt(limit)} {ask_unit}**."
        text_b = f"Is {s['who'].lower()} within the speed limit?"
        opts, right = ["Yes, within the limit", "No, over the limit"], ("Yes, within the limit" if ok else "No, over the limit")
        reason = f"{_fmt(value)} {ask_unit} is {'not over' if ok else 'over'} {_fmt(limit)} {ask_unit}."
    else:
        step = 0.5 if ask_unit == "bar" else 5
        want_safe = random.random() < 0.6
        lo = hi = None
        for want in (want_safe, not want_safe):           # a very low reading can only be "not safe": the second pass allows it
            for _ in range(400):
                lo_c = round((value + random.randint(-6, 6) * step) / step) * step
                hi_c = lo_c + random.randint(2, 5) * step
                inside = lo_c <= value <= hi_c
                clear = abs(value - lo_c) >= 2 * ans.tol and abs(value - hi_c) >= 2 * ans.tol
                if lo_c > 0 and clear and inside == want:
                    lo, hi = lo_c, hi_c
                    break
            if lo is not None:
                break
        assert lo is not None, "no clear safe range found"
        lo, hi = round(lo, 2), round(hi, 2)
        ok = lo <= value <= hi
        cond = f"The {d['noun']} must be between **{_fmt(lo)} {ask_unit}** and **{_fmt(hi)} {ask_unit}** to be safe."
        text_b = f"Is the {d['noun']} safe?"
        opts, right = ["Safe", "Not safe"], ("Safe" if ok else "Not safe")
        reason = f"{_fmt(value)} {ask_unit} is {'between' if ok else 'not between'} {_fmt(lo)} and {_fmt(hi)}."
    a = make_part("(a)", f"Use the {ask_unit} scale to find the reading in **{ask_unit}**.", ans,
                  scaffold_steps=_read_steps(ask_unit, ask_minor, s["ask_major"], ans), worked_solution=_worked_read(ask_unit, ask_minor, s["ask_major"], ans))
    b = make_part("(b)", text_b, right, options=opts, worked_solution=[reason, f"**{right}**"])
    parts = [a, b]
    return Question(
        question_text=f"A {d['kind']} is shown. {s['who']}'s {d['noun']} is **{_fmt(s['given'])} {s['given_unit']}** (the needle).\n\n{cond}",
        correct_answer=ans, topic=TOPIC, question_type=QTYPE, parts=parts, worked_solution=multipart_worked_solution(parts),
        notes=NOTES, metadata=dict(s["diagram"]))


# ---------------------------------------------------------------- thermometers
def generate_reading_scales_l4():
    """A thermometer with two scales: read the other unit."""
    c_lo, c_hi, c_major, c_minor = THERMOS["c"]
    f_major, f_minor = THERMOS["f"]
    forward = random.random() < 0.6                   # given in °C, read °F?
    if forward:
        c = random.choice([v for v in range(c_lo, c_hi + 1) if v % c_minor == 0 and THERMOS["lo"] <= v <= THERMOS["hi"] and v != 0])
        marker, given, g_unit, ask_unit, answer, minor, major = c, c, "°C", "°F", 1.8 * c + 32, f_minor, f_major
    else:
        fs = [f for f in range(0, 123) if f % f_minor == 0 and c_lo <= (f - 32) / 1.8 <= c_hi and THERMOS["lo"] <= (f - 32) / 1.8 <= THERMOS["hi"]]
        f = random.choice(fs)
        marker, given, g_unit, ask_unit, answer, minor, major = (f - 32) / 1.8, f, "°F", "°C", (f - 32) / 1.8, c_minor, c_major
    ans = _tolerance_answer(answer, minor)
    place = random.choice(["a classroom", "a greenhouse", "a freezer", "a fridge", "a hot tub", "an outdoor shed"])
    diagram = {"diagram": "composite_shape", "diagram_params": {
        "module_path": _DIAG, "kind": "thermometer", "width": 260,
        "args": [c_lo, c_hi, c_major, c_minor, f_major, f_minor, float(marker)]}}
    q = Question(
        question_text=f"The temperature in {place} is **{_fmt(given)} {g_unit}**. The red line on the thermometer shows this temperature.\n\n"
                      f"What is the temperature in **{ask_unit}**? Read it from the {ask_unit} scale.",
        correct_answer=ans, topic=TOPIC, question_type=QTYPE,
        scaffold_steps=_read_steps(ask_unit, minor, major, ans), worked_solution=_worked_read(ask_unit, minor, major, ans),
        notes=NOTES, metadata=diagram)
    q.distractors = [{"value": float(given), "mistake": f"You gave the {g_unit} number you were already told. Read the {ask_unit} scale instead."}]
    return q


def generate_reading_scales_dual_question():
    return random.choice([generate_reading_scales_l3, generate_reading_scales_l4, generate_reading_scales_l5])()
