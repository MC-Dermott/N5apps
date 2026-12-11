"""Scale drawings and bearings, SQA National 5 style. In the exam pupils construct a two-leg journey with a ruler and protractor and then
measure the distance and bearing back to the start. On screen the pupil reads a finished drawing (a 1 cm grid and a bearing ring), so
those readings are marked within a tolerance (`ToleranceAnswer`). Other questions practise the skills underneath: scales, three-figure
bearings, return bearings and what to draw. Past papers: 2018 P1 Q12, 2019 P1 Q8, 2021 P2 Q8, 2024 P1 Q11, 2025 P2 Q8, 2026 P2 Q4."""
import math
import random

from core.models.answers import ToleranceAnswer
from core.models.question_model import Question, make_part, multipart_worked_solution

TOPIC = "Geometry and Measure"
QTYPE = "Scale Drawings and Bearings"
_DIAG = "topics.geometry_measure.scale_bearings_diagrams"

NOTES = """
**Scale drawings and bearings**

**Scale.** *1 cm : 10 km* means **1 cm** on the drawing is **10 km** in real life.
- Real life → drawing: **divide** by the scale (45 km ÷ 10 = 4.5 cm).
- Drawing → real life: **multiply** by the scale (3.2 cm × 10 = 32 km).

**Bearings** are measured from **north**, **clockwise**, and always have **three figures** (so 45° is written **045°**).

**Return bearing.** To go back the way you came, turn round: the bearing changes by **180°**.
- If the bearing is **less than 180°**, **add** 180° (065° → 245°).
- If the bearing is **180° or more**, **subtract** 180° (245° → 065°).

**Drawing a journey.** Draw a **north line at every corner**, and measure each bearing from the north line **at that corner**.
Use the scale to work out how long to draw each leg.

**Reading the answer from the drawing.** Measure the straight line back to the start with a ruler and change the length to real life with the scale.
Measure its bearing with a protractor, from the north line at the point you start from. Answers close to the correct one are accepted.

⚠ Measure the bearing at the **right point**, from north, clockwise, and write **three figures**.
"""

SCALES = [("km", 10), ("km", 20), ("km", 5), ("m", 100), ("m", 50), ("m", 10)]
PLACES = ["Lighthouse", "Harbour", "Airport", "Farm", "Camp", "Island", "Castle", "Village"]


def _f(x):
    return format(float(x), "g")


def _b3(b):
    return f"{int(round(b)) % 360:03d}"


def _back(b):
    return (b + 180) % 360


# ---------------------------------------------------------------- levels
def generate_scale_bearings_l1():
    """Change a real distance to a drawing length, or the other way round."""
    unit, per = random.choice(SCALES)
    to_drawing = random.random() < 0.55
    if to_drawing:
        cm = random.choice([x / 2 for x in range(5, 25)])
        real = cm * per
        what = random.choice(["a path", "a ferry route", "a flight", "a boat journey", "a cycle ride"])
        text = (f"A map has a scale of **1 cm : {per} {unit}**. {what.capitalize()} is **{_f(real)} {unit}** long.\n\n"
                f"How long is it on the drawing? Answer in **cm**.")
        ans = cm
        steps = [{"prompt": f"How many {unit} does 1 cm stand for?", "answer": per},
                 {"prompt": f"Divide {_f(real)} {unit} by {per} {unit} to find the length in cm.", "answer": cm}]
        sol = [f"1 cm stands for {per} {unit}.", f"{_f(real)} ÷ {per} = **{_f(cm)} cm**"]
        dis = [{"value": real * per, "mistake": "You multiplied. Going from real life to the drawing, you divide by the scale."}]
    else:
        cm = random.choice([x / 2 for x in range(5, 25)])
        real = cm * per
        text = (f"A scale drawing has a scale of **1 cm : {per} {unit}**. A line on the drawing is **{_f(cm)} cm** long.\n\n"
                f"How far is that in real life? Answer in **{unit}**.")
        ans = real
        steps = [{"prompt": f"How many {unit} does 1 cm stand for?", "answer": per},
                 {"prompt": f"Multiply {_f(cm)} cm by {per} to find the real distance in {unit}.", "answer": real}]
        sol = [f"1 cm stands for {per} {unit}.", f"{_f(cm)} × {per} = **{_f(real)} {unit}**"]
        dis = [{"value": cm / per, "mistake": "You divided. Going from the drawing to real life, you multiply by the scale."}]
    dis = [d for d in dis if abs(d["value"] - ans) > 0.01]
    q = Question(question_text=text, correct_answer=ans, topic=TOPIC, question_type=QTYPE, scaffold_steps=steps,
                 worked_solution=sol, notes=NOTES)
    q.distractors = dis
    return q


def generate_scale_bearings_l2():
    """Return bearing, with a diagram."""
    a, b = random.sample(PLACES, 2)
    while a[0] == b[0]:
        a, b = random.sample(PLACES, 2)
    bearing = random.choice([x for x in range(15, 346, 5) if x % 90 != 0])
    ans = _back(bearing)
    rule = "add 180°" if bearing < 180 else "subtract 180°"
    calc = f"{_b3(bearing)}° {'+' if bearing < 180 else '−'} 180° = {_b3(ans)}°"
    q = Question(
        question_text=f"The **{b}** is on a bearing of **{_b3(bearing)}°** from the **{a}**.\n\n"
                      f"What is the bearing of the **{a}** from the **{b}**? Write your answer with three figures.",
        correct_answer=ans, topic=TOPIC, question_type=QTYPE,
        scaffold_steps=[{"prompt": f"The bearing {_b3(bearing)}° is {'less' if bearing < 180 else 'more'} than 180°. Do you add 180° or subtract 180°?",
                         "answer": "add" if bearing < 180 else "subtract"},
                        {"prompt": "Work out the return bearing.", "answer": ans}],
        worked_solution=[f"Going back, the bearing changes by 180°. {_b3(bearing)}° is {'less' if bearing < 180 else 'more'} than 180°, so {rule}.",
                         f"{calc}", f"The bearing of the {a} from the {b} is **{_b3(ans)}°**."],
        notes=NOTES, metadata={"diagram": "composite_shape", "diagram_params": {
            "module_path": _DIAG, "kind": "bearing_pair", "width": 330, "args": [bearing, a[0], b[0]]}})
    q.question_text = q.question_text.replace(f"**{b}**", f"**{b} ({b[0]})**", 1).replace(f"**{a}**", f"**{a} ({a[0]})**", 1)
    q.distractors = [{"value": float(bearing), "mistake": "You gave the same bearing. The return bearing is 180° different."},
                     {"value": float(abs(180 - bearing)), "mistake": "You took the bearing away from 180°. Add or subtract 180° to the bearing."}]
    q.distractors = [d for d in q.distractors if abs(d["value"] - ans) > 0.01]
    return q


def _journey():
    unit, per = random.choice([("km", 10), ("km", 10), ("km", 20), ("m", 100)])
    for _ in range(500):
        b1 = random.choice(range(10, 360, 5))
        b2 = random.choice(range(10, 360, 5))
        d1 = random.choice([x / 2 for x in range(6, 15)])
        d2 = random.choice([x / 2 for x in range(6, 15)])
        p0 = (0.0, 0.0)
        p1 = (d1 * math.sin(math.radians(b1)), d1 * math.cos(math.radians(b1)))
        p2 = (p1[0] + d2 * math.sin(math.radians(b2)), p1[1] + d2 * math.cos(math.radians(b2)))
        back_dx, back_dy = p0[0] - p2[0], p0[1] - p2[1]
        back = math.hypot(back_dx, back_dy)
        back_b = math.degrees(math.atan2(back_dx, back_dy)) % 360
        turn = abs(((b2 - b1 + 180) % 360) - 180)
        far = max(abs(p2[0] - p0[0]), abs(p2[1] - p0[1]))
        if (back >= 3.2 and 30 <= turn <= 150 and min(abs(back_b - k) for k in (0, 360)) > 8 and far < 11 and back < 11
                and abs(((b1 - b2 + 180) % 360) - 180) > 20):
            return dict(unit=unit, per=per, b1=b1, b2=b2, d1=d1, d2=d2, p0=p0, p1=p1, p2=p2, back=back, back_b=back_b)
    raise RuntimeError("no journey")


def generate_scale_bearings_l3():
    """What to draw: leg lengths for the scale, and where each bearing is measured from."""
    j = _journey()
    unit, per = j["unit"], j["per"]
    r1, r2 = j["d1"] * per, j["d2"] * per
    a, b, c = "A", "B", "C"
    ctx = (f"A boat leaves a harbour at **A**. It sails **{_f(r1)} {unit}** on a bearing of **{_b3(j['b1'])}°** to **B**. "
           f"Then it sails **{_f(r2)} {unit}** on a bearing of **{_b3(j['b2'])}°** to **C**.\n\n"
           f"You are going to make a scale drawing of the journey. Use a scale of **1 cm : {per} {unit}**.")
    p1 = make_part("(a)", "How long will you draw the line **AB**, in cm?", j["d1"],
                   scaffold_steps=[{"prompt": f"Divide {_f(r1)} {unit} by {per}.", "answer": j["d1"]}],
                   worked_solution=[f"{_f(r1)} ÷ {per} = **{_f(j['d1'])} cm**"])
    p2 = make_part("(b)", "How long will you draw the line **BC**, in cm?", j["d2"],
                   scaffold_steps=[{"prompt": f"Divide {_f(r2)} {unit} by {per}.", "answer": j["d2"]}],
                   worked_solution=[f"{_f(r2)} ÷ {per} = **{_f(j['d2'])} cm**"])
    opts = ["From the north line at A", "From the north line at B", "From the line AB"]
    p3 = make_part("(c)", f"To draw BC you need the bearing of **{_b3(j['b2'])}°**. Where do you measure it from?", opts[1], options=opts,
                   worked_solution=["A bearing is always measured **from north**, **clockwise**, **at the point you leave from**.",
                                    "The boat leaves from B, so draw a north line at B and measure the bearing from it."])
    parts = [p1, p2, p3]
    return Question(question_text=ctx, correct_answer=j["d1"], topic=TOPIC, question_type=QTYPE, parts=parts,
                    worked_solution=multipart_worked_solution(parts), notes=NOTES)


def generate_scale_bearings_l4():
    """Read the return distance and bearing from a finished scale drawing."""
    j = _journey()
    unit, per = j["unit"], j["per"]
    pts = [j["p0"], j["p1"], j["p2"]]
    pts = [(round(p[0], 3), round(p[1], 3)) for p in pts]
    names = ["S", "A", "B"]
    diag = {"diagram": "composite_shape", "diagram_params": {"module_path": _DIAG, "kind": "journey", "width": 520,
                                                            "args": [pts, names, 2]}}
    dist = j["back"] * per
    tol_d = 0.3 * per
    ans_d = ToleranceAnswer(round(dist, 2), tol_d)
    ans_b = ToleranceAnswer(round(j["back_b"], 1), 3.0)
    ctx = (f"The scale drawing shows a journey from **S** to **A** to **B**. The drawing is on 1 cm squares and the scale is **1 cm : {per} {unit}**.\n\n"
           f"The dashed line shows the way back from **B** to **S**. The ring at B is a bearing scale, with north at the top (000°).")
    pa = make_part("(a)", f"Use the grid to measure the length of the dashed line. What is the distance from B back to S in real life, in **{unit}**?",
                   ans_d,
                   scaffold_steps=[{"prompt": "Measure the dashed line in cm (count squares along it, using Pythagoras if you like).",
                                    "answer": ToleranceAnswer(round(j["back"], 2), 0.3)},
                                   {"prompt": f"Multiply the length in cm by {per} to change it to {unit}.", "answer": ans_d}],
                   worked_solution=[f"The dashed line is about {_f(round(j['back'], 1))} cm long.",
                                    f"{_f(round(j['back'], 1))} × {per} ≈ **{_f(round(dist))} {unit}**. (Anything from {_f(round(dist - tol_d, 1))} to {_f(round(dist + tol_d, 1))} is accepted.)"])
    pb = make_part("(b)", "Use the ring at B to find the **bearing of S from B**. Write the three figures.", ans_b,
                   scaffold_steps=[{"prompt": "Follow the dashed line from B to where it crosses the ring. Which number on the ring is closest?", "answer": ans_b}],
                   worked_solution=[f"The dashed line crosses the ring at about **{_b3(j['back_b'])}°**. (Within 3° is accepted.)"])
    parts = [pa, pb]
    return Question(question_text=ctx, correct_answer=ans_d, topic=TOPIC, question_type=QTYPE, parts=parts,
                    worked_solution=multipart_worked_solution(parts), notes=NOTES, metadata=diag)


def generate_scale_bearings_l5():
    """A scale drawing of a ramp: read the height and find the gradient (2019 P1 Q8)."""
    angle = random.choice([6, 8, 9, 10, 12, 14, 15, 16, 18, 20])
    per = random.choice([0.5, 0.5, 0.25])
    base_cm = 8.0
    base_real = base_cm * per
    h_cm = base_cm * math.tan(math.radians(angle))
    h_real = h_cm * per
    grad = math.tan(math.radians(angle))
    who = random.choice(["a driveway", "a wheelchair ramp", "a loading ramp", "a path"])
    ans_h = ToleranceAnswer(round(h_cm, 2), 0.25)
    ans_g = ToleranceAnswer(round(grad, 3), 0.04)
    ctx = (f"The cross-section of {who} is a right-angled triangle. The base is **{_f(base_real)} m** long and the sloping side makes an angle of **{angle}°** with the base.\n\n"
           f"A scale drawing is shown on 1 cm squares. The scale is **1 cm : {_f(per)} m**.")
    pa = make_part("(a)", "Measure the height of the triangle on the drawing, in **cm**.", ans_h,
                   scaffold_steps=[{"prompt": "Count the squares up the vertical side.", "answer": ans_h}],
                   worked_solution=[f"The vertical side is about **{_f(round(h_cm, 1))} cm**. (Within 0.25 cm is accepted.)"])
    pb = make_part("(b)", "Use the drawing to find the **gradient**. Give your answer as a decimal.", ans_g,
                   scaffold_steps=[{"prompt": f"The base of the drawing is {_f(base_cm)} cm. Gradient = vertical height ÷ horizontal distance. Both must be in cm.", "answer": ans_g}],
                   worked_solution=[f"Gradient = vertical ÷ horizontal = {_f(round(h_cm, 1))} ÷ {_f(base_cm)} ≈ **{_f(round(grad, 2))}**.",
                                    f"(The real height is about {_f(round(h_real, 2))} m and the real base is {_f(base_real)} m: the gradient is the same, because the scale cancels.)"])
    parts = [pa, pb]
    return Question(question_text=ctx, correct_answer=ans_h, topic=TOPIC, question_type=QTYPE, parts=parts,
                    worked_solution=multipart_worked_solution(parts), notes=NOTES,
                    metadata={"diagram": "composite_shape", "diagram_params": {"module_path": _DIAG, "kind": "ramp", "width": 430,
                                                                                "args": [base_cm, angle]}})


def generate_scale_bearings_question():
    return random.choice([generate_scale_bearings_l1, generate_scale_bearings_l2, generate_scale_bearings_l3,
                          generate_scale_bearings_l4, generate_scale_bearings_l5])()
