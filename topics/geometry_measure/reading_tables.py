"""Reading scales and tables, SQA National 5 style. The scale levels (a gauge, a speedometer or a thermometer with two scales) are the
same generators as the Core Skills "Reading Scales" levels 3 to 5; the table levels are new: look up a price in a two-way table, find
points from a table of performances, and cost a choice from a table of rates.
Past papers: scales 2018 P1 Q4, 2019 P1 Q4, 2021 P1 Q4, 2022 P1 Q1, 2023 P1 Q2, 2024 P1 Q1, 2026 P1 Q1; tables 2022 P2 Q5, 2023 P2 Q4(b)."""
import random

from core.models.question_model import Question, make_part, multipart_worked_solution
from topics.numeracy.reading_dual_scales import (generate_reading_scales_l3, generate_reading_scales_l4,
                                                 generate_reading_scales_l5)

TOPIC = "Geometry and Measure"
QTYPE = "Reading Scales and Tables"

NOTES = """
**Reading scales**

1. Find the scale for the unit you are **asked for**.
2. Work out what **one small gap** is worth: (difference between two numbered marks) ÷ (number of gaps).
3. Follow the needle across, count the gaps from the nearest number, and write the **reading with its unit**.

**Reading a table**

1. Find the **row** (down the side) and the **column** (along the top) that match what you are asked about.
2. Read the number where the row and the column meet.
3. Use **all** of the numbers you need, then calculate.

**Tables of points or bands.** Find the **highest row you reach**. For a time, a **smaller** number is better. For a distance, a **bigger** number is better.

⚠ Read the right row **and** the right column. Check the unit before you write your answer.
"""


def _m(x):
    x = float(x)
    return f"£{x:,.2f}" if abs(x - round(x)) > 1e-9 else f"£{int(round(x)):,}"


def generate_reading_tables_l1():
    """Two-way price table: a group's total."""
    site = random.choice([
        dict(place="a ferry", rows=["Adult", "Child (5 to 15)", "Senior"], cols=["Peak season", "Off-peak"], lo=6, hi=34),
        dict(place="a theme park", rows=["Adult", "Child", "Family helper"], cols=["Weekday", "Weekend"], lo=8, hi=45),
        dict(place="a leisure centre", rows=["Adult", "Child", "Concession"], cols=["Morning", "Evening"], lo=2, hi=11),
    ])
    price = {}
    for r in range(3):
        base = random.randint(site["lo"], site["hi"])
        price[r] = [base, base + random.randint(1, 4)] if random.random() < 0.6 else [base + random.randint(1, 4), base]
    c = random.randrange(2)
    counts = [random.randint(1, 4), random.randint(0, 4), random.randint(0, 3)]
    if sum(counts) < 3:
        counts[0] += 2
    total = sum(counts[r] * price[r][c] for r in range(3))
    head = f"| Ticket | {site['cols'][0]} | {site['cols'][1]} |\n|---|---|---|\n"
    table = head + "\n".join(f"| {site['rows'][r]} | {_m(price[r][0])} | {_m(price[r][1])} |" for r in range(3))
    group = ", ".join(f"**{counts[r]}** {site['rows'][r].lower()}" for r in range(3) if counts[r])
    used = [r for r in range(3) if counts[r]]
    steps = [{"prompt": f"{site['rows'][r]}: {counts[r]} × {_m(price[r][c])}.", "answer": counts[r] * price[r][c]} for r in used]
    steps.append({"prompt": "Add up the costs.", "answer": total})
    wrong = sum(counts[r] * price[r][1 - c] for r in range(3))
    q = Question(question_text=f"The prices for {site['place']} are shown in the table.\n\n{table}\n\nA group travels in the **{site['cols'][c].lower()}** period: {group}.\n\nCalculate the total cost.",
                 correct_answer=total, topic=TOPIC, question_type=QTYPE, scaffold_steps=steps,
                 worked_solution=[f"{site['rows'][r]}: {counts[r]} × {_m(price[r][c])} = {_m(counts[r] * price[r][c])}" for r in used] +
                                 [f"Total = **{_m(total)}**"], notes=NOTES)
    q.distractors = [{"value": wrong, "mistake": f"You read the wrong column. The group travels in the {site['cols'][c].lower()} period."}]
    q.distractors = [d for d in q.distractors if abs(d["value"] - total) > 0.01]
    return q


EVENTS = [
    # name, unit, lower_is_better, start, step (per points level)
    ("100 m hurdles", "s", True, 14.40, -0.14),
    ("High jump", "m", False, 1.63, 0.02),
    ("Shot put", "m", False, 14.0, 0.30),
    ("200 m", "s", True, 25.40, -0.21),
    ("Long jump", "m", False, 5.80, 0.06),
]


def generate_reading_tables_l2():
    """Points table (2022 P2 Q5): the points for each performance, then the total."""
    evs = random.sample(EVENTS, 3)
    levels = [900, 920, 940, 960, 980, 1000]
    rows = []
    for i, p in enumerate(levels):
        rows.append([round(start + step * i, 2) for _, _, _, start, step in evs])
    head = "| Points | " + " | ".join(f"{n} ({u})" for n, u, _, _, _ in evs) + " |\n|---|" + "---|" * 3 + "\n"
    table = head + "\n".join(f"| {p} | " + " | ".join(f"{v:g}" if v != int(v) else f"{v:g}" for v in rows[i]) + " |" for i, p in enumerate(levels))
    pts = []
    perf = []
    for j, (n, u, low, start, step) in enumerate(evs):
        lv = random.randrange(0, 5)
        a, b = rows[lv][j], rows[lv + 1][j]
        better = (lambda x, y: x < y) if low else (lambda x, y: x > y)
        v = a
        while not (min(a, b) < v < max(a, b)):
            v = round(a + (b - a) * random.uniform(0.2, 0.8), 2)
        pts.append(levels[lv])           # reaches the row `lv` but not row lv+1
        perf.append(v)
    name = random.choice(["Ellie", "Daniel", "Hana", "Marcus"])
    perf_text = ", ".join(f"{n}: **{perf[j]:g} {evs[j][1]}**" for j, (n, *_) in enumerate(evs))
    total = sum(pts)
    steps = []
    for j, (n, u, low, *_r) in enumerate(evs):
        steps.append({"prompt": f"{n}: {perf[j]:g} {u}. Find the highest row in the {n} column that {name} reaches ({'a smaller time is better' if low else 'a bigger distance or height is better'}). How many points?", "answer": pts[j]})
    steps.append({"prompt": "Add the three points scores.", "answer": total})
    q = Question(question_text=(f"In a multi-event competition, points are awarded for each performance. {name} gets a score for **the highest row that the performance reaches**.\n\n{table}\n\n"
                                f"{name}'s results: {perf_text}.\n\nWork out {name}'s **total points** for these three events."),
                 correct_answer=total, topic=TOPIC, question_type=QTYPE, scaffold_steps=steps,
                 worked_solution=[f"{evs[j][0]}: {perf[j]:g} {evs[j][1]} reaches **{pts[j]}** points." for j in range(3)] + [f"Total = {' + '.join(map(str, pts))} = **{total}**"],
                 notes=NOTES)
    return q


GLASS = [("Standard", 12), ("Anti-glare", 16), ("Mirror finish", 22)]
FIXINGS = [("Basic", 19), ("Standard", 32), ("Premium", 42)]
BACKING = [("No backing", 0), ("Foil backing", 20), ("Wood backing", 35)]


def generate_reading_tables_l3():
    """Cost a choice from a table of rates (2023 P2 Q4(b))."""
    g, f, b = random.choice(GLASS), random.choice(FIXINGS), random.choice(BACKING)
    area = random.choice([0.6, 0.8, 1.2, 1.5, 1.8, 2.4, 3.0])
    n = random.choice([1, 2, 3, 4])
    unit_cost = round(g[1] * area + f[1] + b[1], 2)
    total = round(n * unit_cost, 2)
    table = ("| Glass coating | Cost |\n|---|---|\n" + "\n".join(f"| {a} | £{c} per m² |" for a, c in GLASS) +
             "\n\n| Fixings | Cost |\n|---|---|\n" + "\n".join(f"| {a} | £{c} per mirror |" for a, c in FIXINGS) +
             "\n\n| Backing | Cost |\n|---|---|\n" + "\n".join(f"| {a} | £{c} per mirror |" for a, c in BACKING))
    a1 = make_part("(a)", f"Calculate the cost of **one** mirror with {g[0].lower()} glass coating, **{f[0].lower()}** fixings and **{b[0].lower()}**. Each mirror has an area of **{area} m²**.",
                   unit_cost,
                   scaffold_steps=[{"prompt": f"Cost of the glass coating: {area} × £{g[1]}.", "answer": round(g[1] * area, 2)},
                                   {"prompt": f"Add the fixings (£{f[1]}) and the backing (£{b[1]}).", "answer": unit_cost}],
                   worked_solution=[f"Glass = {area} × {g[1]} = {_m(g[1] * area)}", f"One mirror = {_m(g[1] * area)} + {_m(f[1])} + {_m(b[1])} = **{_m(unit_cost)}**"])
    b1 = make_part("(b)", f"A hotel orders **{n}** of these mirrors. Calculate the total cost.", total,
                   scaffold_steps=[{"prompt": f"{n} × {_m(unit_cost)}.", "answer": total}],
                   worked_solution=[f"{n} × {_m(unit_cost)} = **{_m(total)}**"])
    parts = [a1, b1]
    return Question(question_text=f"A glass company sells mirrors. The costs are in the tables.\n\n{table}", correct_answer=unit_cost, topic=TOPIC,
                    question_type=QTYPE, parts=parts, worked_solution=multipart_worked_solution(parts), notes=NOTES)


def generate_reading_tables_question():
    return random.choice([generate_reading_scales_l3, generate_reading_scales_l4, generate_reading_scales_l5,
                          generate_reading_tables_l1, generate_reading_tables_l2, generate_reading_tables_l3])()
