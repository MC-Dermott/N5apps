"""N5 Finance and Statistics — Comparing Data Sets.

Mirrors Comparing_Data_Sets_Worksheet.docx (N5 Apps/Worksheets/Finance and Statistics): median and
quartiles (SQA method — the median of each half, the median left out when n is odd), interquartile
range and consistency, mean and standard deviation (n − 1), and comparing the mean and standard
deviation in context. Distractors are the errors in the course reports and marking instructions:
an unordered list, the semi-interquartile range, ÷ n, no square root, and comments that use
'on average' for spread or talk about 'the data' / 'the standard deviation'.
"""
import math
import random

from core.models.distractors import distractors
from core.models.question_model import Question, make_part, multipart_worked_solution

TOPIC, QTYPE = "Finance and Statistics", "Comparing Data Sets"

NOTES_QUARTILES = """
**Median and quartiles**

1. Write the list **in order**.
2. Median = the middle value (or halfway between the middle two).
3. Lower quartile Q1 = median of the lower half; upper quartile Q3 = median of the upper half
   (when there's an odd number of values, leave the median out of both halves).

**Example (from the worksheet):** A fisherman records the number of creels he hauls each day for 12
days: 14, 22, 9, 17, 30, 12, 25, 19, 8, 21, 16, 27.
- Ordered: 8, 9, 12, 14, 16, 17, 19, 21, 22, 25, 27, 30
- Median = (17 + 19) ÷ 2 = **18**
- Q1 = (12 + 14) ÷ 2 = **13**,  Q3 = (22 + 25) ÷ 2 = **23.5**

⚠ An unordered list loses the median mark (2024 and 2025 marking instructions).
"""

NOTES_IQR = """
**Interquartile range and spread**

IQR = Q3 − Q1. The **larger** the IQR, the **more spread out** the data.

**Example (from the worksheet):** Q1 = 13 and Q3 = 23.5, so IQR = 23.5 − 13 = **10.5**. A second boat
has an IQR of 6, so *the numbers of creels hauled for the first boat are more spread out than for the second boat.*

⚠ Don't halve the IQR (that's the semi-interquartile range — 2019 course report), don't use
"on average" about spread, and say whose **what** is more spread out (2022–2025 course reports).
"""

NOTES_SD = """
**Mean and standard deviation** (formula on the formulae list)

s = √( Σ(x − x̄)² ÷ (n − 1) )

**Example (from the worksheet):** Six bags of peat weigh 24, 27, 22, 26, 25, 26 kg.
- Σx = 150, mean x̄ = 150 ÷ 6 = **25**
- x − x̄: −1, 2, −3, 1, 0, 1;  (x − x̄)²: 1, 4, 9, 1, 0, 1;  Σ(x − x̄)² = 16
- s = √(16 ÷ 5) = **1.79**

⚠ Divide by n − 1, not n, and don't forget the square root (2024 marking instructions).
"""

NOTES_COMPARE = """
**Comparing the mean and standard deviation** — one comment about each, in context.

**Example (from the worksheet):** Tarbert peat bags: mean 25 kg, s = 1.79 kg. Stornoway: mean 23.4 kg,
s = 2.6 kg.
- *On average, the weight of the Tarbert bags is bigger than the weight of the Stornoway bags.*
- *The weight of the Stornoway bags is more spread out than the weight of the Tarbert bags.*

⚠ "On average … more spread out" gets no mark, and neither does "the standard deviation is more spread
out" or "the data is more spread out" — say whose **what** (every course report 2018–2026). You don't need to
quote the numbers.
"""

NOTES_LINE = """
**Line graphs** — show how something changes over time.

- **Reading a value:** go up from the label to the line, then across to the scale. Work out what **one small
  square** is worth first.
- **Increase or decrease:** subtract the earlier value from the later one.
- **Drawing one:** choose a scale for each axis, label both axes, plot each point as a small cross and join
  the points with a ruler.

**Example (from the worksheet):** the number of visitors to the Stornoway museum each month: January 120,
February 150, March 210, April 280, May 340, June 310. Months go along the bottom and visitors up the side,
0 to 400 in steps of 50; plot each point, then join them with a ruler.
"""

NOTES_SCATTER = """
**Scatter graphs** — each pair of values is one **cross**; the points are **not joined**.

- **Correlation:** *positive* (both go up together), *negative* (one goes up as the other goes down) or *none*.
- **Line of best fit:** a straight, ruled line through the middle of the points, with points above **and** below it,
  across the full range of the data (not through the origin). To **estimate**, go up from the given value to the
  line, then across to the scale.
- An estimate **outside the range of the data** is less reliable.

**Example (from the worksheet):** temperature (°C) and ice creams sold: (12, 35), (14, 45), (15, 46), (17, 57),
(18, 56), (20, 72), (22, 74), (24, 88). Positive correlation; at 19 °C the line gives about 64 ice creams.
"""

# (x label, y label, x range, a, b) with y = a + b x on the line of best fit (integers, so estimates are exact)
_SCATTER_CONTEXTS = [
    ("Temperature (°C)", "Ice creams sold", (10, 26), -10, 4, "temperature", "ice creams sold"),
    ("Distance (miles)", "Time (minutes)", (3, 24), 5, 3, "distance", "time"),
    ("Age of car (years)", "Value (£ hundreds)", (1, 9), 100, -9, "age", "value"),
    ("Hours of revision", "Test score", (1, 9), 25, 7, "hours of revision", "test score"),
    ("Hours of sunshine", "Visitors", (2, 10), 10, 11, "hours of sunshine", "visitors"),
]

_LINE_CONTEXTS = [
    ("the number of cars on the Leverburgh ferry each day", "Number of cars", "Day", "cars",
     ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"], "day"),
    ("the number of visitors to the Stornoway museum each month", "Number of visitors", "Month", "visitors",
     ["Jan", "Feb", "Mar", "Apr", "May", "Jun"], "month"),
    ("the number of passengers on the Barra ferry each month", "Number of passengers", "Month", "passengers",
     ["Jan", "Feb", "Mar", "Apr", "May", "Jun"], "month"),
]

_LISTS = [
    ("the number of creels hauled each day", "creels"),
    ("the number of cars on each ferry sailing", "cars"),
    ("the number of lambs born on each croft", "lambs"),
    ("the number of visitors to a museum each day", "visitors"),
    ("the time, in minutes, of each walk to school", "minutes"),
    ("the number of scones sold each day", "scones"),
]


def _median(xs):
    xs = sorted(xs); n = len(xs)
    return xs[n // 2] if n % 2 else (xs[n // 2 - 1] + xs[n // 2]) / 2


def _quartiles(xs):
    xs = sorted(xs); n = len(xs)
    return _median(xs[:n // 2]), _median(xs), _median(xs[(n + 1) // 2:])


def _fmt(x):
    return f"{x:g}"


def _data(n):
    base = random.randint(10, 40)
    return [base + random.randint(-9, 20) for _ in range(n)]


_COMPARE_WORDS = ["bigger", "more spread out"]


def _frame(opener, names, middle, ending="."):
    """The comparison sentence with blanks: <opener><name> <middle><word> than <name><ending>."""
    return [opener, list(names), middle, _COMPARE_WORDS, " than for " if ending == "." else " than ",
            list(names), ending]


def _average_steps(measure, names, higher):
    return [{"prompt": "Which number tells you about the **average**?", "answer": f"the {measure}",
             "options": [f"the {measure}", "the standard deviation" if measure == "mean" else "the interquartile range"]},
            {"prompt": f"Whose {measure} is **bigger**?", "answer": higher, "options": list(names)},
            {"prompt": "Which words must start a comparison of averages?", "answer": "On average,",
             "options": ["The data,", "On average,", f"The {measure},"]}]


def _spread_steps(measure, names, wider):
    other = "mean" if measure == "standard deviation" else "median"
    return [{"prompt": "Which number tells you how **spread out** the values are?", "answer": f"the {measure}",
             "options": [f"the {other}", f"the {measure}"]},
            {"prompt": f"Whose {measure} is **bigger**?", "answer": wider, "options": list(names)},
            {"prompt": f"A bigger {measure} means the values are …", "answer": "more spread out",
             "options": ["bigger on average", "more spread out", "more consistent"]}]


def generate_comparing_l1(calc_mode=False):
    """Median and quartiles (non-calculator)."""
    what, unit = random.choice(_LISTS)
    n = random.choice([8, 10, 11, 12, 13])
    xs = _data(n)
    q1, md, q3 = _quartiles(xs)
    ordered = sorted(xs)
    data = ", ".join(map(str, xs))
    unordered_median = (xs[n // 2 - 1] + xs[n // 2]) / 2 if n % 2 == 0 else xs[n // 2]
    parts = [
        make_part("(a)", "Calculate the median.", md,
                  scaffold_steps=[{"prompt": "How many values are there?", "answer": n}],
                  worked_solution=[f"Ordered: {', '.join(map(str, ordered))}", f"Median = {_fmt(md)}"],
                  distractors=distractors(md, [(unordered_median, "you didn't put the list in order first — "
                                                                  "an unordered list loses the mark (marking "
                                                                  "instructions).")])),
        make_part("(b)", "Calculate the lower quartile.", q1,
                  worked_solution=[f"Lower half: {', '.join(map(str, ordered[:n // 2]))}", f"Q1 = {_fmt(q1)}"]),
        make_part("(c)", "Calculate the upper quartile.", q3,
                  worked_solution=[f"Upper half: {', '.join(map(str, ordered[(n + 1) // 2:]))}", f"Q3 = {_fmt(q3)}"]),
    ]
    return Question(question_text=f"The data shows {what}:\n\n**{data}**", correct_answer=md, topic=TOPIC,
                    question_type=QTYPE, parts=parts, worked_solution=multipart_worked_solution(parts),
                    notes=NOTES_QUARTILES)


def generate_comparing_l2(calc_mode=False):
    """IQR and a comment on which data set is more spread out."""
    names = random.sample(["Iona", "Calum", "Mairi", "Ruaridh", "Eilidh", "Finlay", "Kirsty", "Lewis"], 2)
    what, unit = random.choice(_LISTS)
    n = random.choice([8, 10, 12])
    xs = _data(n)
    q1, _, q3 = _quartiles(xs)
    iqr = q3 - q1
    other = max(1, round(iqr + random.choice([-1, 1]) * random.choice([2, 3, 4, 5])))
    if other == iqr:
        other += 2
    big, small = (names[0], names[1]) if iqr > other else (names[1], names[0])
    right = f"{big}'s {unit} are more spread out than {small}'s {unit}."
    parts = [
        make_part("(a)", f"Calculate the interquartile range for {names[0]}'s data.", iqr,
                  scaffold_steps=[{"prompt": "Q1", "answer": q1}, {"prompt": "Q3", "answer": q3}],
                  worked_solution=[f"Q1 = {_fmt(q1)}, Q3 = {_fmt(q3)}", f"IQR = {_fmt(q3)} − {_fmt(q1)} = {_fmt(iqr)}"],
                  distractors=distractors(iqr, [(iqr / 2, "that's the semi-interquartile range — don't halve "
                                                          "it (2019 course report; 2024 and 2025 marking "
                                                          "instructions).")])),
        make_part("(b)", f"{names[1]}'s {unit} have an interquartile range of {other}. Compare the spread.",
                  right, frame=_frame("", names, f"'s {unit} are ", f"'s {unit}."),
                  scaffold_steps=_spread_steps("interquartile range", names, big),
                  worked_solution=[f"{_fmt(iqr)} vs {other}: the larger IQR is more spread out.", right],
                  distractors=[
                      {"value": f"{big}'s {unit} are bigger than {small}'s {unit}.",
                       "mistake": "the interquartile range tells you about spread, so say 'more spread out'."},
                      {"value": f"{small}'s {unit} are more spread out than {big}'s {unit}.",
                       "mistake": "the bigger interquartile range is the more spread out set."},
                  ]),
    ]
    return Question(question_text=f"{names[0]} recorded {what}:\n\n**{', '.join(map(str, xs))}**",
                    correct_answer=iqr, topic=TOPIC, question_type=QTYPE, parts=parts,
                    worked_solution=multipart_worked_solution(parts), notes=NOTES_IQR)


def generate_comparing_l3(calc_mode=False):
    """Mean and standard deviation (calculator)."""
    what, unit = random.choice(_LISTS)
    n = random.choice([5, 6, 7])
    for _ in range(200):
        xs = _data(n)
        if sum(xs) % n == 0:
            break
    mu = sum(xs) / n
    ss = sum((x - mu) ** 2 for x in xs)
    sd = round(math.sqrt(ss / (n - 1)), 2)
    parts = [
        make_part("(a)", "Calculate the mean.", round(mu, 2),
                  worked_solution=[f"Mean = {sum(xs)} ÷ {n} = {_fmt(round(mu, 2))}"]),
        make_part("(b)", "Calculate the standard deviation, to 2 decimal places.", sd,
                  scaffold_steps=[{"prompt": "Σ(x − x̄)²", "answer": round(ss, 2)},
                                  {"prompt": f"Divide by n − 1 = {n - 1}", "answer": round(ss / (n - 1), 2)}],
                  worked_solution=[f"(x − x̄)²: {', '.join(_fmt(round((x - mu) ** 2, 2)) for x in xs)}",
                                   f"Σ(x − x̄)² = {_fmt(round(ss, 2))}",
                                   f"s = √({_fmt(round(ss, 2))} ÷ {n - 1}) = {sd}"],
                  distractors=distractors(sd, [
                      (round(math.sqrt(ss / n), 2), f"you divided by n = {n} — divide by n − 1 = {n - 1} "
                                                    f"(2024 marking instructions)."),
                      (round(ss / (n - 1), 2), "you forgot the square root (2024 marking instructions)."),
                      (round(math.sqrt(ss) / (n - 1), 2), "you took the square root before dividing — the "
                                                          "square root goes over the whole fraction."),
                  ])),
    ]
    return Question(question_text=f"The data shows {what}:\n\n**{', '.join(map(str, xs))}**",
                    correct_answer=sd, topic=TOPIC, question_type=QTYPE, parts=parts,
                    worked_solution=multipart_worked_solution(parts), notes=NOTES_SD)


_PAIRS = [
    ("the Tarbert bags", "the Stornoway bags", "weights", "kg", "heavier", "lighter"),
    ("Crofter A's lambs", "Crofter B's lambs", "weights", "kg", "heavier", "lighter"),
    ("Callanish", "the Blackhouse Village", "numbers of visitors", "", "higher", "lower"),
    ("Ullapool", "Oban", "crossing times", "minutes", "longer", "shorter"),
]


def generate_comparing_l4(calc_mode=False):
    """Two valid comparisons of mean and standard deviation (choose the valid comments)."""
    a, b, what, u, up, down = random.choice(_PAIRS)
    ma, mb = round(random.uniform(20, 60), 1), None
    mb = round(ma + random.choice([-1, 1]) * random.uniform(1.5, 8), 1)
    sa = round(random.uniform(1, 6), 2)
    sb = round(sa + random.choice([-1, 1]) * random.uniform(0.8, 4), 2)
    sb = max(sb, 0.5)
    hi, lo = (a, b) if ma > mb else (b, a)
    cons = a if sa > sb else b          # the data set that is MORE spread out
    other = b if cons == a else a
    mean_right = f"On average, the {what} for {hi} are bigger than for {lo}."
    sd_right = f"The {what} for {cons} are more spread out than for {other}."
    unit = f" {u}" if u else ""
    parts = [
        make_part("(a)", "Compare the means.", mean_right,
                  frame=_frame(f"On average, the {what} for ", [a, b], " are "),
                  scaffold_steps=_average_steps("mean", [a, b], hi),
                  worked_solution=[mean_right],
                  distractors=[{"value": f"On average, the {what} for {hi} are more spread out than for {lo}.",
                                "mistake": "'more spread out' is about the spread, not the average (course reports "
                                           "2018–2026)."},
                               {"value": f"On average, the {what} for {lo} are bigger than for {hi}.",
                                "mistake": "check which mean is the bigger number."}]),
        make_part("(b)", "Compare the standard deviations.", sd_right,
                  frame=_frame(f"The {what} for ", [a, b], " are "),
                  scaffold_steps=_spread_steps("standard deviation", [a, b], cons),
                  worked_solution=[sd_right],
                  distractors=[{"value": f"The {what} for {cons} are bigger than for {other}.",
                                "mistake": "the standard deviation tells you about spread, not size, so say "
                                           "'more spread out'."},
                               {"value": f"The {what} for {other} are more spread out than for {cons}.",
                                "mistake": "the bigger standard deviation is the more spread out set."}]),
    ]
    text = (f"{b[0].upper() + b[1:]}: mean {mb}{unit}, standard deviation {sb}{unit}.\n\n"
            f"{a[0].upper() + a[1:]}: mean {ma}{unit}, standard deviation {sa}{unit}.")
    return Question(question_text=text, correct_answer=mean_right, topic=TOPIC, question_type=QTYPE,
                    parts=parts, worked_solution=multipart_worked_solution(parts), notes=NOTES_COMPARE)


def _line_data(n):
    """n values, multiples of 5, one clear maximum, at least one rise (every graph has an increase to ask about)."""
    while True:
        v = [random.randrange(15, 71, 5)]
        for _ in range(n - 1):
            v.append(min(max(v[-1] + random.choice([-20, -15, -10, -5, 5, 10, 15, 20, 25]), 10), 90))
        if v.count(max(v)) == 1 and any(b > a for a, b in zip(v, v[1:])) and max(v) - min(v) >= 25:
            return v


def generate_comparing_l5(calc_mode=False):
    """Reading a line graph: a value, an increase and the peak (the worksheet's Section 6)."""
    what, ylabel, xlabel, unit, labels, noun = random.choice(_LINE_CONTEXTS)
    n = len(labels)
    vals = _line_data(n)
    ymax = (max(vals) // 10) * 10 + 20
    i = random.randrange(n)
    pairs = [(a, b) for a in range(n) for b in range(a + 1, n) if vals[b] > vals[a] and b - a >= 2]
    a, b = random.choice(pairs or [(x, y) for x in range(n) for y in range(x + 1, n) if vals[y] > vals[x]])
    peak = labels[vals.index(max(vals))]
    diff = vals[b] - vals[a]
    parts = [
        make_part("(a)", f"Write down the {ylabel.lower()} on {labels[i]}." if noun == "day" else
                  f"Write down the {ylabel.lower()} in {labels[i]}.", vals[i],
                  scaffold_steps=[{"prompt": "What is one small square worth on the vertical scale?", "answer": 5}],
                  worked_solution=[f"Go up from {labels[i]} to the line, then across to the scale: {vals[i]}."]),
        make_part("(b)", f"Calculate the increase in the {ylabel.lower().replace('number of ', 'number of ')} "
                         f"from {labels[a]} to {labels[b]}.", diff,
                  scaffold_steps=[{"prompt": f"Value on {labels[a]}", "answer": vals[a]},
                                  {"prompt": f"Value on {labels[b]}", "answer": vals[b]}],
                  worked_solution=[f"{vals[b]} − {vals[a]} = {diff}"],
                  distractors=distractors(diff, [(vals[b], "you read the later value instead of subtracting "
                                                           "the earlier one from it.")])),
        make_part("(c)", f"On which {noun} was the {ylabel.lower()} greatest?", peak, options=labels,
                  worked_solution=[f"The highest point on the graph is {labels[vals.index(max(vals))]} "
                                   f"({max(vals)})."]),
    ]
    q = Question(question_text=f"The graph shows {what}.", correct_answer=vals[i], topic=TOPIC,
                 question_type=QTYPE, parts=parts, worked_solution=multipart_worked_solution(parts),
                 notes=NOTES_LINE)
    q.metadata["diagram"] = "composite_shape"
    q.metadata["diagram_params"] = {"module_path": "topics.finance_statistics.comparing_data_diagrams",
                                    "kind": "line_graph", "args": [labels, vals, ymax, ylabel, xlabel],
                                    "width": 520}
    return q


def generate_comparing_l6(calc_mode=False):
    """Scattergraph with its line of best fit drawn: correlation, an estimate, and reliability (2025 P1 Q4, 2026 P1 Q8)."""
    xl, yl, (lo, hi), a, b, xn, yn = random.choice(_SCATTER_CONTEXTS)
    n = min(random.choice([8, 9, 10]), hi - lo - 1)     # leave at least one x free for the estimate
    xs = sorted(random.sample(range(lo, hi + 1), n))
    while True:
        ys = [a + b * x + random.choice([-4, -3, -2, 2, 3, 4]) * max(1, abs(b) // 3) // 1 for x in xs]
        res = [y - (a + b * x) for x, y in zip(xs, ys)]
        r = sum((x - sum(xs) / n) * (y - sum(ys) / n) for x, y in zip(xs, ys)) / math.sqrt(
            sum((x - sum(xs) / n) ** 2 for x in xs) * sum((y - sum(ys) / n) ** 2 for y in ys))
        if sum(v > 0 for v in res) >= 3 and sum(v < 0 for v in res) >= 3 and min(ys) > 0 and abs(r) > 0.95:
            break
    ymax = ((max(ys + [a + b * xs[0], a + b * xs[-1]]) // 10) + 2) * 10
    xmax = hi + 2
    inside = range(min(xs) + 1, max(xs))                     # inside the range of the data
    xe_options = [x for x in inside if x not in xs and (a + b * x) % 5 == 0] or \
                 [x for x in inside if (a + b * x) % 5 == 0]
    if not xe_options:                                       # rare: re-roll the data
        return generate_comparing_l6(calc_mode)
    xe = random.choice(xe_options)
    ye = a + b * xe
    positive = b > 0
    far = max(xs) + random.choice([5, 7, 9])
    corr_opts = ["Positive correlation", "Negative correlation", "No correlation"]
    corr = corr_opts[0] if positive else corr_opts[1]
    rel_right = "Less reliable: the value is outside the range of the data."
    rel_opts = [rel_right, "Just as reliable: the line goes through every point.",
                "Not possible: a line of best fit cannot be used to estimate.",
                "More reliable: it is a long way from the other points."]
    random.shuffle(rel_opts)
    parts = [
        make_part("(a)", "Describe the correlation.", corr, options=corr_opts,
                  worked_solution=[f"As the {xn} {'increases' if positive else 'increases'}, the {yn} "
                                   f"{'increases' if positive else 'decreases'}: {corr.lower()}."]),
        make_part("(b)", f"Use the line of best fit to estimate the {yn} when the {xn} is {xe}.", ye,
                  scaffold_steps=[{"prompt": "What is one small square worth on the vertical scale?", "answer": 5}],
                  worked_solution=[f"Go up from {xe} to the line, then across to the scale: {ye}."]),
        make_part("(c)", f"A pupil uses the line to estimate the {yn} when the {xn} is {far}. Which statement is correct?",
                  rel_right, options=rel_opts,
                  worked_solution=[rel_right + f" The data only goes up to {max(xs)}."]),
    ]
    q = Question(question_text=f"The scattergraph shows {xn} and {yn}, with a line of best fit drawn.",
                 correct_answer=corr, topic=TOPIC, question_type=QTYPE, parts=parts,
                 worked_solution=multipart_worked_solution(parts), notes=NOTES_SCATTER)
    q.metadata["diagram"] = "composite_shape"
    q.metadata["diagram_params"] = {"module_path": "topics.finance_statistics.comparing_data_diagrams",
                                    "kind": "scatter_graph",
                                    "args": [xs, ys, (0, xmax, 1, 2 if xmax <= 14 else 4), (0, ymax, 5, 10), xl, yl, (a, b)],
                                    "width": 560}
    return q


NOTES_AVERAGES = """
**Mean, median, mode and range**

- **Mean** = total ÷ number of values
- **Median** = middle value of the **ordered** list
- **Mode** = most common value
- **Range** = highest − lowest (a measure of spread)

**Example:** 6, 9, 4, 9, 12
- Mean = 40 ÷ 5 = **8**
- Ordered: 4, 6, 9, 9, 12, so median = **9** and mode = **9**
- Range = 12 − 4 = **8**
"""


def generate_comparing_l7(calc_mode=False):
    """Mean, median, mode and range."""
    what, unit = random.choice(_LISTS)
    while True:
        n = random.choice([7, 9])
        xs = _data(n - 1)
        xs.append(random.choice(xs))
        random.shuffle(xs)
        counts = {v: xs.count(v) for v in xs}
        modes = [v for v, c in counts.items() if c == max(counts.values())]
        if sum(xs) % n == 0 and len(modes) == 1 and sorted(xs)[n // 2] != xs[n // 2]:
            break
    mean, med, mode, rng = sum(xs) // n, sorted(xs)[n // 2], modes[0], max(xs) - min(xs)
    ordered = ", ".join(map(str, sorted(xs)))
    parts = [
        make_part("(a)", "Calculate the mean.", mean,
                  scaffold_steps=[{"prompt": "Total of the values", "answer": sum(xs)}],
                  worked_solution=[f"{sum(xs)} ÷ {n} = {mean}"]),
        make_part("(b)", "Find the median.", med,
                  worked_solution=[f"Ordered: {ordered}", f"Median = {med}"],
                  distractors=distractors(med, [(xs[n // 2], "put the list in order first.")])),
        make_part("(c)", "Write down the mode.", mode, worked_solution=[f"Mode = {mode}"]),
        make_part("(d)", "Calculate the range.", rng,
                  worked_solution=[f"{max(xs)} − {min(xs)} = {rng}"],
                  distractors=distractors(rng, [(abs(xs[-1] - xs[0]), "range is highest − lowest, not last − first.")])),
    ]
    return Question(question_text=f"The data shows {what}:\n\n**{', '.join(map(str, xs))}**", correct_answer=mean,
                    topic=TOPIC, question_type=QTYPE, parts=parts, worked_solution=multipart_worked_solution(parts),
                    notes=NOTES_AVERAGES)


NOTES_BOXPLOT = """
**Boxplots** show the five-figure summary: lowest value, Q1, median, Q3, highest value. Draw them on squared paper with a scale.

**Example (from the worksheet):** Construct a boxplot for the creels data from the median and quartiles example.
- Five-figure summary: lowest 8, Q1 13, median 18, Q3 23.5, highest 30
- Box from Q1 to Q3 with a line at the median; whiskers to the lowest and highest values; drawn against a labelled scale.

⚠ Don't draw a dot plot or just mark the five values with crosses — neither gets the marks (2024 and 2025 marking instructions).
"""

_BOX_DIAG = "topics.finance_statistics.statistical_graphs_diagrams"


def _box_metadata(plots, lo, hi, label):
    return {"diagram": "composite_shape",
            "diagram_params": {"module_path": _BOX_DIAG, "kind": "boxplots",
                               "args": [plots, lo, hi, 5, label], "width": 600}}


def generate_comparing_l8(calc_mode=False):
    """Constructing a boxplot: the five-figure summary, then pick the correct drawing."""
    what, unit = random.choice(_LISTS)
    while True:
        n = random.choice([11, 12])
        xs = _data(n)
        q1, md, q3 = _quartiles(xs)
        lo, hi = min(xs), max(xs)
        mean_like = (q1 + q3) / 2
        if lo < q1 < md < q3 < hi and q3 - q1 >= 5 and abs(mean_like - md) >= 1.5 and hi - q3 >= 2 and q1 - lo >= 2:
            break
    right = [lo, q1, md, q3, hi]
    wrong_median = [lo, q1, mean_like, q3, hi]       # median drawn in the middle of the box
    wrong_box = [lo, (lo + q1) / 2, md, (q3 + hi) / 2, hi]  # box not drawn from Q1 to Q3
    drawings = [right, wrong_median, wrong_box]
    random.shuffle(drawings)
    letters = ["A", "B", "C"]
    answer = letters[drawings.index(right)]
    axis_lo, axis_hi = int(lo // 5) * 5 - 5, int(hi // 5) * 5 + 10
    parts = [
        make_part("(a)", "Find the median.", md, worked_solution=[
            f"Ordered: {', '.join(map(str, sorted(xs)))}", f"Median = {_fmt(md)}"]),
        make_part("(b)", "Find the lower quartile.", q1, worked_solution=[f"Q1 = {_fmt(q1)}"]),
        make_part("(c)", "Find the upper quartile.", q3, worked_solution=[f"Q3 = {_fmt(q3)}"]),
        make_part("(d)", "Draw the boxplot in your jotter. Then choose the drawing below that matches yours.", answer,
                  options=letters,
                  worked_solution=[f"Lowest {lo}, Q1 {_fmt(q1)}, median {_fmt(md)}, Q3 {_fmt(q3)}, highest {hi}: "
                                   f"boxplot {answer}"]),
    ]
    q = Question(question_text=f"The data shows {what}:\n\n**{', '.join(map(str, xs))}**", correct_answer=md,
                 topic=TOPIC, question_type=QTYPE, parts=parts, worked_solution=multipart_worked_solution(parts),
                 notes=NOTES_BOXPLOT)
    q.metadata.update(_box_metadata([(f"Boxplot {l}", d) for l, d in zip(letters, drawings)], axis_lo, axis_hi,
                                    unit.capitalize()))
    return q


NOTES_BOX_COMPARE = """
**Comparing boxplots** — make one comment about the **average** (median) and one about the **spread** (IQR), in context.

**Example:** Walking times: Calum has median 14 minutes and IQR 8; Iona has median 11 minutes and IQR 4.
- *On average, Calum's walking times are bigger than Iona's.*
- *Calum's walking times are more spread out than Iona's.*

⚠ Don't use "on average" about the spread, and don't write about "the median" or "the box" — write about the data in context.
"""

_BOX_PAIRS = [("Class A", "Class B", "test marks", "Test mark", "higher", "lower"),
              ("Route 1", "Route 2", "journey times", "Journey time (minutes)", "longer", "shorter"),
              ("Shop A", "Shop B", "daily sales", "Daily sales", "higher", "lower"),
              ("Team X", "Team Y", "race times", "Race time (seconds)", "longer", "shorter")]


def generate_comparing_l9(calc_mode=False):
    """Comparing two boxplots: read a median and an IQR, then choose valid comments."""
    a, b, what, label, up, down = random.choice(_BOX_PAIRS)
    while True:
        plots = []
        for _ in range(2):
            lo = random.randint(10, 22)
            q1 = lo + random.randint(3, 8)
            md = q1 + random.randint(2, 7)
            q3 = md + random.randint(2, 7)
            plots.append([lo, q1, md, q3, q3 + random.randint(3, 8)])
        ma, mb = plots[0][2], plots[1][2]
        ia, ib = plots[0][3] - plots[0][1], plots[1][3] - plots[1][1]
        if abs(ma - mb) >= 2 and abs(ia - ib) >= 2:
            break
    hi, lo_ = (a, b) if ma > mb else (b, a)
    wide, narrow = (a, b) if ia > ib else (b, a)
    mean_right = f"On average, the {what} for {hi} are bigger than for {lo_}."
    sd_right = f"The {what} for {wide} are more spread out than for {narrow}."
    parts = [
        make_part("(a)", f"Write down the median for {a}.", ma, worked_solution=[f"Line inside the box: {ma}"]),
        make_part("(b)", f"Calculate the interquartile range for {b}.", ib,
                  scaffold_steps=[{"prompt": "Q1 (left end of the box)", "answer": plots[1][1]},
                                  {"prompt": "Q3 (right end of the box)", "answer": plots[1][3]}],
                  worked_solution=[f"{plots[1][3]} − {plots[1][1]} = {ib}"],
                  distractors=distractors(ib, [(plots[1][4] - plots[1][0], "that's the range (whisker to whisker) — "
                                                                           "the IQR is the width of the box.")])),
        make_part("(c)", "Compare the averages.", mean_right,
                  frame=_frame(f"On average, the {what} for ", [a, b], " are "),
                  scaffold_steps=_average_steps("median", [a, b], hi), worked_solution=[mean_right]),
        make_part("(d)", "Compare the spread.", sd_right,
                  frame=_frame(f"The {what} for ", [a, b], " are "),
                  scaffold_steps=_spread_steps("interquartile range", [a, b], wide), worked_solution=[sd_right]),
    ]
    q = Question(question_text=f"The boxplots show the {what} for {a} and {b}.", correct_answer=ma, topic=TOPIC,
                 question_type=QTYPE, parts=parts, worked_solution=multipart_worked_solution(parts),
                 notes=NOTES_BOX_COMPARE)
    q.metadata.update(_box_metadata([(a, plots[0]), (b, plots[1])], 5, 55, label))
    return q


NOTES_STEM_QUARTILES = """
**Median and quartiles from a stem and leaf diagram**

The stem is the tens digit and the leaf is the units digit. The leaves are already in order, so
**count the leaves** (not the stems).

**Example (from the worksheet):** a diagram with 13 values (12, 15, 19, 22, 24, 27, 29, 31, 33, 36, 38, 42, 47).
- The median is the 7th value = **29**.
- Q1 = median of the first 6 values = (19 + 22) ÷ 2 = **20.5**; Q3 = median of the last 6 values = (36 + 38) ÷ 2 = **37**.
- IQR = 37 − 20.5 = **16.5**.

⚠ Always read the **key** (2 | 4 means 24). Don't count the stems as values.
"""

NOTES_STEM_COMPARE = """
**Comparing two back-to-back stem and leaf diagrams**

The stem is in the middle. Read the **left** side from the stem **outwards** (right to left) and the right side
from the stem outwards (left to right). Find the median and the IQR of each, then make **one comment about the
average** and **one about the spread**, in context.

**Example:** median 21 and IQR 19 for ferry A; median 18 and IQR 10 for ferry B.
- *On average, the minutes late for ferry A are bigger than for ferry B.*
- *The minutes late for ferry A are more spread out than for ferry B.*

⚠ Use "on average" only for the median. Don't say "the data" or "the IQR is more spread out".
"""

_SL_CONTEXTS = [("the number of visitors to a visitor centre each day", "visitors"),
                ("the lengths of fish caught off Barra", "cm"),
                ("the marks of pupils in a test", "marks"),
                ("the ages of the members of a walking group", "years"),
                ("the times taken to finish a puzzle", "minutes")]


def _stem_rows(xs, lo_stem, hi_stem):
    return [f"{s} | " + " ".join(str(v % 10) for v in sorted(xs) if v // 10 == s) for s in range(lo_stem, hi_stem + 1)]


def generate_comparing_l10(calc_mode=False):
    """Median, quartiles and IQR read from a stem and leaf diagram (counting leaves)."""
    what, unit = random.choice(_SL_CONTEXTS)
    while True:
        n = random.choice([11, 12, 13, 14, 15])
        xs = sorted(random.randint(10, 59) for _ in range(n))
        if len({v // 10 for v in xs}) >= 4 and len(set(xs)) >= n - 2:
            break
    lo_s, hi_s = xs[0] // 10, xs[-1] // 10
    q1, md, q3 = _quartiles(xs)
    iqr = q3 - q1
    block = "```\n" + "\n".join(_stem_rows(xs, lo_s, hi_s)) + f"\n\nKey: {lo_s} | {xs[0] % 10} means {xs[0]} {unit}\n```"
    lower, upper = xs[:n // 2], xs[(n + 1) // 2:]
    parts = [
        make_part("(a)", "Find the median.", md,
                  scaffold_steps=[{"prompt": "How many values (leaves) are there?", "answer": n}],
                  worked_solution=[f"{n} values: the median is the {'middle value' if n % 2 else 'mean of the two middle values'}: {_fmt(md)}"],
                  distractors=distractors(md, [(xs[len(xs) // 2] % 10, "give the whole value (stem and leaf), not just the leaf.")])),
        make_part("(b)", "Find the lower quartile.", q1,
                  worked_solution=[f"Lower half: {', '.join(map(str, lower))}", f"Q1 = {_fmt(q1)}"]),
        make_part("(c)", "Find the upper quartile.", q3,
                  worked_solution=[f"Upper half: {', '.join(map(str, upper))}", f"Q3 = {_fmt(q3)}"]),
        make_part("(d)", "Calculate the interquartile range.", iqr,
                  worked_solution=[f"IQR = {_fmt(q3)} − {_fmt(q1)} = {_fmt(iqr)}"],
                  distractors=distractors(iqr, [(iqr / 2, "that's the semi-interquartile range — don't halve it."),
                                                (xs[-1] - xs[0], "that's the range — the IQR is Q3 − Q1.")])),
    ]
    return Question(question_text=f"The stem and leaf diagram shows {what}.\n\n{block}", correct_answer=md, topic=TOPIC,
                    question_type=QTYPE, parts=parts, worked_solution=multipart_worked_solution(parts),
                    notes=NOTES_STEM_QUARTILES)


_SL_PAIRS = [("Ferry A", "Ferry B", "minutes late", "later", "earlier"),
             ("Class A", "Class B", "test marks", "higher", "lower"),
             ("Shop A", "Shop B", "daily sales", "higher", "lower"),
             ("Team X", "Team Y", "race times", "longer", "shorter")]


def generate_comparing_l11(calc_mode=False):
    """Back-to-back stem and leaf diagram: median and IQR of each set, then a comment on average and spread."""
    a, b, what, up, down = random.choice(_SL_PAIRS)
    while True:
        n = random.choice([9, 11, 13])
        xa = sorted(random.randint(2, 38) for _ in range(n))
        xb = sorted(random.randint(2, 38) for _ in range(n))
        q1a, ma, q3a = _quartiles(xa); q1b, mb, q3b = _quartiles(xb)
        ia, ib = q3a - q1a, q3b - q1b
        stems = {v // 10 for v in xa + xb}
        if abs(ma - mb) >= 2 and abs(ia - ib) >= 3 and len(stems) >= 3:
            break
    lo_s, hi_s = min(v // 10 for v in xa + xb), max(v // 10 for v in xa + xb)
    rows = []
    for s_ in range(lo_s, hi_s + 1):
        left = " ".join(str(v % 10) for v in reversed(xa) if v // 10 == s_)
        right = " ".join(str(v % 10) for v in xb if v // 10 == s_)
        rows.append(f"{left:>{n * 2}} | {s_} | {right}")
    head = f"{a:>{n * 2}}   S   {b}"
    key = f"S = stem.  Key: {a}: 1 | 2 means 21; {b}: 2 | 1 means 21"
    block = "```\n" + head + "\n" + "\n".join(rows) + "\n\n" + key + "\n```"
    hi_n, lo_n = (a, b) if ma > mb else (b, a)
    wide, narrow = (a, b) if ia > ib else (b, a)
    avg_right = f"On average, the {what} for {hi_n} are bigger than for {lo_n}."
    spread_right = f"The {what} for {wide} are more spread out than for {narrow}."
    parts = [
        make_part("(a)", f"Find the median for {a}.", ma,
                  scaffold_steps=[{"prompt": "How many values are there?", "answer": n}],
                  worked_solution=[f"Read the left side outwards from the stem. Median = {_fmt(ma)}"]),
        make_part("(b)", f"Calculate the interquartile range for {b}.", ib,
                  scaffold_steps=[{"prompt": f"Q1 for {b}", "answer": q1b}, {"prompt": f"Q3 for {b}", "answer": q3b}],
                  worked_solution=[f"{_fmt(q3b)} − {_fmt(q1b)} = {_fmt(ib)}"]),
        make_part("(c)", "Compare the averages.", avg_right,
                  frame=_frame(f"On average, the {what} for ", [a, b], " are "),
                  scaffold_steps=_average_steps("median", [a, b], hi_n), worked_solution=[f"Medians: {a} {_fmt(ma)}, {b} {_fmt(mb)}", avg_right]),
        make_part("(d)", "Compare the spread.", spread_right,
                  frame=_frame(f"The {what} for ", [a, b], " are "),
                  scaffold_steps=_spread_steps("interquartile range", [a, b], wide),
                  worked_solution=[f"IQRs: {a} {_fmt(ia)}, {b} {_fmt(ib)}", spread_right]),
    ]
    return Question(question_text=f"The back-to-back stem and leaf diagram shows the {what} for {a} and {b}.\n\n{block}",
                    correct_answer=ma, topic=TOPIC, question_type=QTYPE, parts=parts,
                    worked_solution=multipart_worked_solution(parts), notes=NOTES_STEM_COMPARE)


def generate_comparing_question(calc_mode=False):
    return random.choice([generate_comparing_l1, generate_comparing_l2, generate_comparing_l3,
                          generate_comparing_l4, generate_comparing_l5, generate_comparing_l6,
                          generate_comparing_l7, generate_comparing_l8, generate_comparing_l9,
                          generate_comparing_l10, generate_comparing_l11])(calc_mode=calc_mode)
