"""Calculations and formulae, SQA National 5 style: order of operations with decimals (is someone's answer right?), using a formula whose
quantities need their units changed first (BMI, volume flow rate, pressure, power), volume then density, and a length made of repeated
lines and gaps. Past papers: 2018 P1 Q6 and Q4, 2019 P2 Q8(a), 2021 P2 Q9(d), 2024 P2 Q2, 2025 P2 Q1, 2026 P1 Q9."""
import math
import random
from decimal import ROUND_HALF_UP, Decimal
from fractions import Fraction

from core.models.question_model import Question, make_part, multipart_worked_solution

TOPIC = "Numeracy"
QTYPE = "Calculations and Formulae"

NOTES = """
**Order of operations (BODMAS)**

Work out **B**rackets first, then **O**rders (powers), then **D**ivision and **M**ultiplication (left to right), and last **A**ddition and **S**ubtraction (left to right).

*Example:* 27.2 − 4.6 × 3 + 4.7
1. Multiply first: 4.6 × 3 = 13.8
2. Then go left to right: 27.2 − 13.8 = 13.4, then 13.4 + 4.7 = **18.1**

⚠ Do **not** just work from left to right. Multiplication and division come before addition and subtraction.

**Using a formula**

1. Write the formula.
2. Check the **units**. If a quantity is in the wrong unit, change it **before** you substitute (cm → m: ÷ 100, minutes → seconds: × 60, kJ → J: × 1000, cm² → m²: ÷ 10 000).
3. **Substitute** the numbers, then calculate.
4. Round as the question asks, and write the **unit** of the answer.

**Lines and gaps.** If there are **n lines** there are **n − 1 gaps** between them.
Length = (n × length of a line) + ((n − 1) × length of a gap).
"""


def _fr(x):
    return Fraction(str(x))


def _t(x):
    """A Fraction as a plain decimal string (exact: every number here has at most 3 decimal places)."""
    d = Decimal(x.numerator) / Decimal(x.denominator)
    s = format(d.normalize(), "f")
    return s


def _rnd(x, dp):
    q = Decimal(1).scaleb(-dp)
    return float(Decimal(x).quantize(q, rounding=ROUND_HALF_UP))


def _dec1(lo, hi):
    return _fr(round(random.uniform(lo, hi), 1))


# ---------------------------------------------------------------- order of operations
def _expr():
    """(text, steps, worked, answer, left-to-right answer) for a calculation with decimals."""
    for _ in range(200):
        kind = random.choice(["mul", "div", "bracket", "two_mul"])
        if kind == "mul":                       # a - b x c + d
            a, b, c, d = _dec1(15, 60), _dec1(1.5, 9.9), _fr(random.randint(2, 9)), _dec1(1, 12)
            text = f"{_t(a)} − {_t(b)} × {_t(c)} + {_t(d)}"
            m = b * c
            val, ltr = a - m + d, (a - b) * c + d
            steps = [{"prompt": f"Which part do you work out first? Do it: {_t(b)} × {_t(c)} =", "answer": float(m)},
                     {"prompt": f"Now work from left to right: {_t(a)} − {_t(m)} =", "answer": float(a - m)},
                     {"prompt": f"Finally add {_t(d)}.", "answer": float(val)}]
            worked = [f"Multiply first: {_t(b)} × {_t(c)} = {_t(m)}", f"{_t(a)} − {_t(m)} + {_t(d)}", f"= {_t(a - m)} + {_t(d)} = **{_t(val)}**"]
        elif kind == "div":                     # a + b / c - d
            c = random.choice([2, 4, 5])
            k = _dec1(1.5, 9.9)
            b = k * c
            a, d = _dec1(5, 30), _dec1(1, 9)
            text = f"{_t(a)} + {_t(b)} ÷ {c} − {_t(d)}"
            q = b / c
            val, ltr = a + q - d, (a + b) / c - d
            steps = [{"prompt": f"Which part do you work out first? Do it: {_t(b)} ÷ {c} =", "answer": float(q)},
                     {"prompt": f"Now work from left to right: {_t(a)} + {_t(q)} =", "answer": float(a + q)},
                     {"prompt": f"Finally subtract {_t(d)}.", "answer": float(val)}]
            worked = [f"Divide first: {_t(b)} ÷ {c} = {_t(q)}", f"{_t(a)} + {_t(q)} − {_t(d)}", f"= {_t(a + q)} − {_t(d)} = **{_t(val)}**"]
        elif kind == "bracket":                 # (a + b) x c - d
            a, b, c, d = _dec1(2, 15), _dec1(2, 15), _fr(random.randint(2, 6)), _dec1(1, 9)
            text = f"({_t(a)} + {_t(b)}) × {_t(c)} − {_t(d)}"
            s = a + b
            val, ltr = s * c - d, s * c - d
            ltr = a + b * c - d                 # what you get if you ignore the brackets
            steps = [{"prompt": f"Brackets first: {_t(a)} + {_t(b)} =", "answer": float(s)},
                     {"prompt": f"Then multiply: {_t(s)} × {_t(c)} =", "answer": float(s * c)},
                     {"prompt": f"Finally subtract {_t(d)}.", "answer": float(val)}]
            worked = [f"Brackets first: {_t(a)} + {_t(b)} = {_t(s)}", f"{_t(s)} × {_t(c)} − {_t(d)}", f"= {_t(s * c)} − {_t(d)} = **{_t(val)}**"]
        else:                                   # a x b - c x d
            a, b, c, d = _fr(random.randint(2, 9)), _dec1(1.5, 8.9), _fr(random.randint(2, 6)), _dec1(1.5, 6.9)
            text = f"{_t(a)} × {_t(b)} − {_t(c)} × {_t(d)}"
            m1, m2 = a * b, c * d
            val, ltr = m1 - m2, ((a * b - c) * d)
            steps = [{"prompt": f"First multiplication: {_t(a)} × {_t(b)} =", "answer": float(m1)},
                     {"prompt": f"Second multiplication: {_t(c)} × {_t(d)} =", "answer": float(m2)},
                     {"prompt": f"Subtract: {_t(m1)} − {_t(m2)} =", "answer": float(val)}]
            worked = [f"{_t(a)} × {_t(b)} = {_t(m1)} and {_t(c)} × {_t(d)} = {_t(m2)}", f"{_t(m1)} − {_t(m2)} = **{_t(val)}**"]
        if val > 0 and val != ltr and abs(float(val) - float(ltr)) > 0.01:
            return text, steps, worked, val, ltr
    raise RuntimeError("no expression")


def generate_calculations_l1():
    """Evaluate a calculation with decimals."""
    text, steps, worked, val, ltr = _expr()
    q = Question(question_text=f"Calculate, **without a calculator**:\n\n**{text}**", correct_answer=float(val), topic=TOPIC, question_type=QTYPE,
                 scaffold_steps=steps, worked_solution=worked, notes=NOTES)
    q.distractors = [{"value": float(ltr), "mistake": "You worked from left to right. Multiplication and division (and brackets) come first."}]
    return q


def generate_calculations_l2():
    """Is someone's answer correct? (2018 P1 Q6)"""
    text, steps, worked, val, ltr = _expr()
    name = random.choice(["Tom", "Aisha", "Callum", "Mia", "Ryan", "Isla"])
    claim_right = random.random() < 0.4
    claim = val if claim_right else ltr
    a = make_part("(a)", f"{name} says the answer to **{text}** is **{_t(claim)}**. Is {name} correct?",
                  "Yes" if claim_right else "No", options=["Yes", "No"],
                  scaffold_steps=steps[:-1] + [{"prompt": "Now finish the calculation. What is the answer?", "answer": float(val)}],
                  worked_solution=worked + [f"The correct answer is {_t(val)}, so {name} is **{'correct' if claim_right else 'not correct'}**."])
    b = make_part("(b)", "What is the correct answer?", float(val), scaffold_steps=steps, worked_solution=worked)
    if not claim_right:
        b.distractors = [{"value": float(ltr), "mistake": "That is the answer you get by working from left to right. Do multiplication and division first."}]
    parts = [a, b]
    return Question(question_text="Do not use a calculator.", correct_answer=float(val), topic=TOPIC, question_type=QTYPE, parts=parts,
                    worked_solution=multipart_worked_solution(parts), notes=NOTES)


# ---------------------------------------------------------------- formulae
def _bmi():
    h_cm = random.choice(range(150, 196, 2))
    m = round(random.uniform(48, 110), 1)
    h = h_cm / 100
    ans = _rnd(Decimal(str(m)) / (Decimal(h_cm) / 100) ** 2, 1)
    wrong = _rnd(Decimal(str(m)) / Decimal(h_cm) ** 2, 1)
    return dict(
        intro=f"A Body Mass Index (BMI) is worked out with the formula **BMI = mass ÷ height²**, with the mass in kilograms and the height in **metres**.\n\n"
              f"A patient has a mass of **{m} kg** and a height of **{h_cm} cm**.\n\nCalculate the BMI. Give your answer to 1 decimal place.",
        steps=[{"prompt": "The formula needs the height in metres. Change the height from cm to m (÷ 100).", "answer": h},
               {"prompt": "Square the height in metres.", "answer": round(h * h, 6)},
               {"prompt": f"Divide the mass by that. Round to 1 decimal place.", "answer": ans}],
        worked=[f"Height = {h_cm} ÷ 100 = {h} m", f"BMI = {m} ÷ {h}² = {m} ÷ {round(h * h, 4)}", f"= **{ans}**"],
        ans=ans, dis=[(wrong, "You used the height in centimetres. Change it to metres before you substitute.")])


def _vfr():
    secs = random.choice([30, 60, 90, 120, 150, 180])
    rate = random.choice([0.2, 0.25, 0.4, 0.5, 0.6, 0.8, 1.2, 1.5, 2.5])
    vol = round(rate * secs, 6)
    if abs(vol - round(vol)) > 1e-9:
        return _vfr()
    vol = int(round(vol))
    mins = secs / 60
    return dict(
        intro=f"The volume flow rate of a liquid is **VFR = volume ÷ time**, with the volume in m³ and the time in **seconds**.\n\n"
              f"**{vol} m³** of water flows from a tank in **{_f(mins)} minutes**.\n\nCalculate the volume flow rate in m³ per second.",
        steps=[{"prompt": "The time must be in seconds. Change the minutes to seconds (× 60).", "answer": secs},
               {"prompt": "Divide the volume by the time in seconds.", "answer": rate}],
        worked=[f"Time = {_f(mins)} × 60 = {secs} seconds", f"VFR = {vol} ÷ {secs} = **{_f(rate)} m³ per second**"],
        ans=rate, dis=[(round(vol / mins, 4), "You used the time in minutes. The formula needs the time in seconds.")])


def _pressure():
    area_cm2 = random.choice([20, 25, 40, 50, 80, 100, 125, 200])
    pressure = random.choice([20000, 25000, 40000, 50000, 80000, 100000, 125000])
    area_m2 = area_cm2 / 10000
    force = round(pressure * area_m2, 6)
    if abs(force - round(force)) > 1e-9:
        return _pressure()
    force = int(round(force))
    return dict(
        intro=f"Pressure is worked out with the formula **pressure = force ÷ area**, with the force in newtons (N) and the area in **m²**. "
              f"The answer is in pascals (Pa).\n\nA force of **{force} N** acts on an area of **{area_cm2} cm²**.\n\nCalculate the pressure in pascals.",
        steps=[{"prompt": "Change the area from cm² to m² (÷ 10 000).", "answer": area_m2},
               {"prompt": "Divide the force by the area in m².", "answer": pressure}],
        worked=[f"Area = {area_cm2} ÷ 10 000 = {area_m2} m²", f"Pressure = {force} ÷ {area_m2} = **{pressure} Pa**"],
        ans=pressure, dis=[(round(force / area_cm2, 4), "You used the area in cm². Change it to m² first (÷ 10 000).")])


def _power():
    mins = random.choice([2, 5, 10, 15, 20, 30])
    watts = random.choice([40, 60, 75, 100, 120, 150, 250, 400, 500, 800, 1500])
    kj = watts * mins * 60 / 1000
    if abs(kj - round(kj, 2)) > 1e-9:
        return _power()
    return dict(
        intro=f"The power of an appliance is **P = E ÷ t**, with the energy E in joules (J) and the time t in seconds. P is in watts.\n\n"
              f"An appliance uses **{_f(kj)} kJ** of energy in **{mins} minutes**.\n\nCalculate its power in watts. (1 kJ = 1000 J)",
        steps=[{"prompt": "Change the energy to joules (× 1000).", "answer": kj * 1000},
               {"prompt": "Change the time to seconds (× 60).", "answer": mins * 60},
               {"prompt": "Divide the energy by the time.", "answer": watts}],
        worked=[f"Energy = {_f(kj)} × 1000 = {_f(kj * 1000)} J", f"Time = {mins} × 60 = {mins * 60} s", f"P = {_f(kj * 1000)} ÷ {mins * 60} = **{watts} W**"],
        ans=watts, dis=[(round(kj / mins, 4), "You did not change the units. The energy must be in joules and the time in seconds.")])


def _f(x):
    return format(float(x), "g")


def generate_calculations_l3():
    """Use a formula after changing a unit."""
    s = random.choice([_bmi, _vfr, _pressure, _power])()
    q = Question(question_text=s["intro"], correct_answer=s["ans"], topic=TOPIC, question_type=QTYPE, scaffold_steps=s["steps"],
                 worked_solution=s["worked"], notes=NOTES)
    q.distractors = [{"value": v, "mistake": m} for v, m in s["dis"] if abs(v - s["ans"]) > 0.01]
    return q


def generate_calculations_l4():
    """Volume of a sphere, then density (2024 P2 Q2)."""
    for _ in range(100):
        d = random.choice([3.2, 4.0, 4.5, 5.2, 5.6, 6.0, 6.4, 7.2, 8.0])
        mass = random.randint(40, 300)
        r = d / 2
        vol = 4 / 3 * math.pi * r ** 3
        v1 = round(vol, 1)
        dens = _rnd(Decimal(mass) / Decimal(vol), 1)
        if _rnd(Decimal(mass) / Decimal(v1), 1) == dens:
            break
    ball = random.choice(["a snooker ball", "a ball bearing", "a marble", "a metal ball"])
    ctx = (f"{ball.capitalize()} is a sphere with a diameter of **{d} cm**. The volume of a sphere is **V = 4/3 π r³**. "
           f"The density of an object is **density = mass ÷ volume**.")
    a = make_part("(a)", "Calculate the volume of the sphere. Give your answer to 1 decimal place, in cm³.", v1,
                  scaffold_steps=[{"prompt": f"The formula uses the **radius**. Halve the diameter {d}.", "answer": r},
                                  {"prompt": "Cube the radius (r × r × r).", "answer": round(r ** 3, 6)},
                                  {"prompt": "Multiply by 4/3 and by π. Round to 1 decimal place.", "answer": v1}],
                  worked_solution=[f"r = {d} ÷ 2 = {r} cm", f"V = 4/3 × π × {r}³ = **{v1} cm³**"],
                  distractors=[{"value": round(4 / 3 * math.pi * d ** 3, 1), "mistake": "You used the diameter instead of the radius."}])
    b = make_part("(b)", f"The mass of the sphere is **{mass} g**. Calculate its density in grams per cm³. Give your answer to 1 decimal place.", dens,
                  scaffold_steps=[{"prompt": "Use your answer to part (a) as the volume. Divide the mass by the volume.", "answer": dens}],
                  worked_solution=[f"Density = {mass} ÷ {v1} = **{dens} g per cm³**"])
    parts = [a, b]
    return Question(question_text=ctx, correct_answer=v1, topic=TOPIC, question_type=QTYPE, parts=parts,
                    worked_solution=multipart_worked_solution(parts), notes=NOTES)


_LINES = [
    ("A new road bridge has **{n} white lines** painted along the centre of the road. Each line is **{L} m** long. There is a gap of **{g} m** between each line.\n\n"
     "The first line starts at the start of the bridge and the last line ends at the end of the bridge.\n\nCalculate the length of the bridge.", "m"),
    ("A fence has **{n} panels** in a row. Each panel is **{L} m** wide. There is a gap of **{g} m** between each pair of panels. "
     "There is no gap at either end.\n\nCalculate the total length of the fence.", "m"),
    ("A row of **{n} market stalls** is set up. Each stall is **{L} m** wide. There is a gap of **{g} m** between each pair of stalls and no gap at the ends.\n\n"
     "Calculate the total length of the row.", "m"),
    ("A path is made from **{n} paving slabs** in a line. Each slab is **{L} cm** long. There is a gap of **{g} cm** between each pair of slabs and no gap at the ends.\n\n"
     "Calculate the total length of the path in cm.", "cm"),
]


def generate_calculations_l5():
    """Repeated lines and gaps (2019 P2 Q8(a))."""
    text, unit = random.choice(_LINES)
    n = random.choice([x for x in range(12, 400) if x % 5 != 0 or random.random() < 0.3])
    if unit == "cm":
        L, g = random.choice([30, 40, 45, 50, 60]), random.choice([2, 3, 4, 5])
    else:
        L, g = random.choice([2, 3, 4, 5, 6]), random.choice([1, 2, 3])
    gaps = n - 1
    total = n * L + gaps * g
    q = Question(question_text=text.format(n=n, L=L, g=g), correct_answer=total, topic=TOPIC, question_type=QTYPE,
                 scaffold_steps=[{"prompt": f"There are {n} of them in a row. How many **gaps** are there between them?", "answer": gaps},
                                 {"prompt": f"Total length of the {n} items: {n} × {L} =", "answer": n * L},
                                 {"prompt": f"Total length of the {gaps} gaps: {gaps} × {g} =", "answer": gaps * g},
                                 {"prompt": "Add them together.", "answer": total}],
                 worked_solution=[f"Number of gaps = {n} − 1 = {gaps}", f"{n} × {L} = {n * L} {unit}", f"{gaps} × {g} = {gaps * g} {unit}",
                                  f"Total = {n * L} + {gaps * g} = **{total} {unit}**"],
                 notes=NOTES)
    q.distractors = [{"value": n * L + n * g, "mistake": f"You used {n} gaps. With {n} in a row there are only {gaps} gaps between them."},
                     {"value": n * L, "mistake": "You left out the gaps."}]
    return q


def generate_calculations_question():
    return random.choice([generate_calculations_l1, generate_calculations_l2, generate_calculations_l3,
                          generate_calculations_l4, generate_calculations_l5])()
