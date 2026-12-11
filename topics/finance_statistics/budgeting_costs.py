"""Budgeting, saving and costs, SQA National 5 style: add up the costs of a plan (with a percentage fee), save for it week by week,
pick the cheapest parts from a table, compare special offers, find the price that gives a profit, and compare packages over a year.
Past papers: 2018 P1 Q2, 2018 P2 Q3 and Q8, 2021 P2 Q8(a), 2022 P1 Q10, 2024 P2 Q7, 2024 P1 Q3, 2026 P1 Q3, 2023 P1 Q1."""
import math
import random
from decimal import ROUND_HALF_UP, Decimal

from core.models.question_model import Question, make_part, multipart_worked_solution

TOPIC = "Finance and Statistics"
QTYPE = "Budgeting, Saving and Costs"

NOTES = """
**Budgeting, saving and costs**

**Total cost.** List every cost, **multiply** any that repeat (4 nights × £90), then **add** them all. A percentage fee is a percentage of the
**price it is taken from**: 1.5% of £85 800 = 0.015 × 85 800.

**Saving up.** Weeks needed = total cost ÷ amount saved each week. You cannot save for part of a week, so **round up** to the next whole number.

**Cheapest option.** Work out the **total** for each choice, or pick the cheapest of each part, and then compare. Check the question's **conditions** first
(speed, length of contract, ...) and leave out any choice that does not meet them.

**Special offers.** Work out the price **with** the offer for the number you need (for example 36 boxes: 12 groups of 3).

**Profit.** Money needed = cost + profit wanted. Price of one = money needed ÷ number sold. Round **up** so you really make the profit.

⚠ Remember anything that comes more than once (2 wheels, 2 tyres). Show the total for each choice, so you can show that yours is the cheapest.
"""

NAMES = ["Jennifer", "Callum", "Aisha", "Ryan", "Mia", "Euan", "Priya", "Liam", "Sophie", "Kai"]


def _m(x):
    """Pounds as text."""
    x = float(x)
    return f"£{x:,.2f}" if abs(x - round(x)) > 1e-9 else f"£{int(round(x)):,}"


def _up(x, dp=2):
    q = Decimal(1).scaleb(-dp)
    from decimal import ROUND_CEILING
    return float(Decimal(str(round(x, 8))).quantize(q, rounding=ROUND_CEILING))


def _r2(x):
    return float(Decimal(str(round(x, 8))).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


# ---------------------------------------------------------------- levels
def generate_budgeting_costs_l1():
    """Total cost of a plan, with a percentage fee."""
    kind = random.choice(["trip", "house"])
    name = random.choice(NAMES)
    if kind == "trip":
        nights = random.randint(3, 7)
        flights = random.randrange(180, 420, 10)
        room = random.randrange(70, 130, 5)
        spend = random.randrange(250, 600, 25)
        ins = random.randrange(20, 45, 5)
        total = flights + nights * room + spend + ins
        text = (f"{name} is planning a **{nights} night** city break. The costs are:\n\n| Cost | Price |\n|---|---|\n| Flights | {_m(flights)} |\n"
                f"| Accommodation | {_m(room)} per night |\n| Spending money | {_m(spend)} |\n| Insurance | {_m(ins)} |\n\nCalculate the **total cost** of the break.")
        steps = [{"prompt": f"Cost of accommodation: {nights} × {_m(room)}.", "answer": nights * room},
                 {"prompt": "Add the accommodation to the flights, spending money and insurance.", "answer": total}]
        worked = [f"Accommodation = {nights} × {_m(room)} = {_m(nights * room)}",
                  f"Total = {_m(flights)} + {_m(nights * room)} + {_m(spend)} + {_m(ins)} = **{_m(total)}**"]
        dis = [{"value": flights + room + spend + ins, "mistake": "You only paid for one night. The accommodation is charged for every night."}]
    else:
        price = random.randrange(70000, 190000, 500)
        pct = random.choice([1, 1.5, 2, 2.5])
        extra = random.choice([150, 200, 250, 300, 350])
        fee = price * pct / 100
        total = price + fee + extra
        text = (f"{name} buys a flat at auction to renovate. The purchase price is **{_m(price)}**. In addition, {name} pays:\n\n"
                f"- **{pct}%** of the purchase price in legal fees\n- a fee of **{_m(extra)}** to the auction house\n\nCalculate the total amount paid.")
        steps = [{"prompt": f"Work out {pct}% of {_m(price)}.", "answer": round(fee, 2)},
                 {"prompt": "Add the purchase price, the legal fees and the auction house fee.", "answer": round(total, 2)}]
        worked = [f"{pct}% of {_m(price)} = {pct / 100} × {price} = {_m(fee)}", f"Total = {_m(price)} + {_m(fee)} + {_m(extra)} = **{_m(total)}**"]
        dis = [{"value": price + extra, "mistake": "You left out the legal fees (a percentage of the purchase price)."}]
    q = Question(question_text=text, correct_answer=round(total, 2), topic=TOPIC, question_type=QTYPE, scaffold_steps=steps,
                 worked_solution=worked, notes=NOTES)
    q.distractors = dis
    return q


def generate_budgeting_costs_l2():
    """Weeks of saving (round up)."""
    name = random.choice(NAMES)
    nights = random.randint(3, 6)
    flights = random.randrange(200, 400, 10)
    room = random.randrange(60, 120, 5)
    spend = random.randrange(250, 550, 25)
    ins = random.randrange(20, 45, 5)
    total = flights + nights * room + spend + ins
    wage = random.choice([300, 350, 400, 450, 500])
    frac_n, frac_d = random.choice([(1, 8), (1, 10), (1, 5), (1, 4)])
    weekly = wage * frac_n / frac_d
    weeks_exact = total / weekly
    weeks = math.ceil(weeks_exact)
    if abs(weeks_exact - weeks) < 1e-9:
        return generate_budgeting_costs_l2()
    text = (f"{name} is saving for a {nights} night break. The break costs: flights {_m(flights)}, accommodation {_m(room)} per night, "
            f"spending money {_m(spend)} and insurance {_m(ins)}.\n\n{name} earns **{_m(wage)}** each week and saves **{frac_n}/{frac_d}** of it.\n\n"
            f"Calculate the **minimum number of weeks** it will take {name} to save enough.")
    q = Question(question_text=text, correct_answer=weeks, topic=TOPIC, question_type=QTYPE,
                 scaffold_steps=[{"prompt": "Work out the total cost of the break.", "answer": total},
                                 {"prompt": f"How much is saved each week? ({frac_n}/{frac_d} of {_m(wage)})", "answer": weekly},
                                 {"prompt": "Divide the total cost by the weekly saving.", "answer": round(weeks_exact, 4)},
                                 {"prompt": "You cannot save for part of a week. Round **up** to a whole number of weeks.", "answer": weeks}],
                 worked_solution=[f"Total cost = {_m(flights)} + {nights} × {_m(room)} + {_m(spend)} + {_m(ins)} = {_m(total)}",
                                  f"Saved each week = {frac_n}/{frac_d} × {wage} = {_m(weekly)}",
                                  f"Weeks = {total} ÷ {_f(weekly)} = {_f(round(weeks_exact, 2))}", f"Round up: **{weeks} weeks**"], notes=NOTES)
    q.distractors = [{"value": math.floor(weeks_exact), "mistake": "You rounded down. After that many weeks you would not have saved enough, so round up."}]
    return q


def _f(x):
    return format(float(x), "g")


PARTS_SETS = [
    dict(item="a track bike", frame=2200, parts=["Handlebar", "Saddle", "Pedals (pair)", "Wheel (each)", "Tyre (each)"], qty=[1, 1, 1, 2, 2],
         shops=["Bikes 2 Go", "Bikevelo", "Velo Cycles", "Cycle Trax"], lo=[35, 25, 30, 40, 25], hi=[75, 50, 65, 70, 55]),
    dict(item="a gaming computer", frame=640, parts=["Graphics card", "Memory", "Hard drive", "Fan (each)", "Cable (each)"], qty=[1, 1, 1, 3, 2],
         shops=["PC Planet", "ByteMart", "Tech Direct", "ChipShop"], lo=[110, 40, 35, 6, 4], hi=[190, 80, 70, 14, 9]),
]


def generate_budgeting_costs_l3():
    """Cheapest parts from a table of retailers (2018 P2 Q8)."""
    s = random.choice(PARTS_SETS)
    k = len(s["parts"])
    table = []
    for _ in s["shops"]:
        table.append([round(random.uniform(s["lo"][i], s["hi"][i]), 0) + random.choice([0, 0.5, 0.99]) for i in range(k)])
    # avoid ties in the minimum for each part
    for i in range(k):
        col = [row[i] for row in table]
        if col.count(min(col)) > 1:
            return generate_budgeting_costs_l3()
    best = [min(row[i] for row in table) for i in range(k)]
    total_parts = sum(best[i] * s["qty"][i] for i in range(k))
    total = s["frame"] + total_parts
    head = "| Shop | " + " | ".join(s["parts"]) + " |\n|---|" + "---|" * k + "\n"
    rows = "\n".join(f"| {sh} | " + " | ".join(f"{_m(v)}" for v in r) + " |" for sh, r in zip(s["shops"], table))
    text = (f"{random.choice(NAMES)} is building {s['item']}. The parts needed are: " + ", ".join(f"{q} × {p.lower()}" if q > 1 else p.lower() for p, q in zip(s["parts"], s["qty"]))
            + f".\n\nPrices from four shops:\n\n{head}{rows}\n\nThe main frame costs **{_m(s['frame'])}**. Parts can be bought from **different** shops.\n\n"
              f"Calculate the **minimum total cost** of the frame and the parts.")
    steps = [{"prompt": f"The cheapest {s['parts'][i].lower()}: price for one, then × {s['qty'][i]}.", "answer": best[i] * s["qty"][i]} for i in range(k)]
    steps.append({"prompt": "Add the frame and all of the cheapest parts.", "answer": total})
    worked = [f"{s['parts'][i]}: cheapest {_m(best[i])}" + (f" × {s['qty'][i]} = {_m(best[i] * s['qty'][i])}" if s["qty"][i] > 1 else "") for i in range(k)]
    worked.append(f"Total = {_m(s['frame'])} + {_m(total_parts)} = **{_m(total)}**")
    q = Question(question_text=text, correct_answer=round(total, 2), topic=TOPIC, question_type=QTYPE, scaffold_steps=steps, worked_solution=worked, notes=NOTES)
    once = s["frame"] + sum(best)
    q.distractors = [{"value": round(once, 2), "mistake": "You bought only one of the parts that are needed more than once."}]
    q.distractors = [d for d in q.distractors if abs(d["value"] - total) > 0.01]
    return q


def generate_budgeting_costs_l4():
    """Special offers: which shop is cheapest, and by how much? (2024 P2 Q7(b))"""
    for _ in range(100):
        n = random.choice([20, 24, 27, 30, 36, 40, 45])
        pa, pb, pc = (random.randrange(18, 36, 2) for _ in range(3))
        third = random.choice([20, 25, 30, 40, 50])
        thresh = random.choice([20, 24, 30])
        half = random.choice([10, 20, 25]) if False else None
        disc = random.choice([10, 15, 20])
        # shop A: every third box gets `third`% off ; shop B: `disc`% off the total when `thresh` or more boxes ; shop C: plain price
        a_total = (n // 3) * (2 * pa + pa * (100 - third) / 100) + (n % 3) * pa
        b_total = n * pb * ((100 - disc) / 100 if n >= thresh else 1)
        c_total = n * pc
        totals = sorted([a_total, b_total, c_total])
        if totals[1] - totals[0] > 8:
            break
    shops = ["A", "B", "C"]
    t = {"A": a_total, "B": b_total, "C": c_total}
    cheapest = min(t, key=t.get)
    item = random.choice(["boxes of floor tiles", "boxes of paving slabs", "tins of paint", "boxes of laminate flooring"])
    text = (f"{random.choice(NAMES)} needs **{n} {item}**. Three shops sell them.\n\n| Shop | Price for one | Special offer |\n|---|---|---|\n"
            f"| A | {_m(pa)} | Buy 2 and get **{third}% off** the third |\n| B | {_m(pb)} | **{disc}% off** the total when {thresh} or more are bought |\n"
            f"| C | {_m(pc)} | No offer |\n\n")
    a = make_part("(a)", "Calculate the **lowest price** for buying them. ", round(t[cheapest], 2),
                  scaffold_steps=[{"prompt": f"Shop A: every group of 3 costs 2 × {_m(pa)} plus {100 - third}% of {_m(pa)}. Total for {n}?", "answer": round(a_total, 2)},
                                  {"prompt": f"Shop B: {n} × {_m(pb)}, then take off {disc}% if {n} is at least {thresh}. Total?", "answer": round(b_total, 2)},
                                  {"prompt": f"Shop C: {n} × {_m(pc)}.", "answer": round(c_total, 2)},
                                  {"prompt": "Which is the lowest of the three totals?", "answer": round(t[cheapest], 2)}],
                  worked_solution=[f"Shop A: {n // 3} groups of 3 at (2 × {pa} + {_f(pa * (100 - third) / 100)}) = {_m(a_total)}" + (f", plus {n % 3} more at {_m(pa)}" if n % 3 else ""),
                                   f"Shop B: {n} × {pb} = {n * pb}" + (f", less {disc}% = {_m(b_total)}" if n >= thresh else f" (fewer than {thresh}, so no discount) = {_m(b_total)}"),
                                   f"Shop C: {n} × {pc} = {_m(c_total)}", f"Lowest price: **{_m(t[cheapest])}** at shop {cheapest}."])
    b = make_part("(b)", "Which shop has the lowest price?", cheapest, options=shops,
                  worked_solution=[f"Shop {cheapest} has the lowest total, {_m(t[cheapest])}."])
    parts = [a, b]
    return Question(question_text=text, correct_answer=round(t[cheapest], 2), topic=TOPIC, question_type=QTYPE, parts=parts,
                    worked_solution=multipart_worked_solution(parts), notes=NOTES)


def generate_budgeting_costs_l5():
    """Price to charge to make a profit (2021 P2 Q8(a), 2022 P1 Q10)."""
    for _ in range(100):
        trays = random.choice([8, 10, 12, 15])
        per = random.choice([12, 16, 20, 24])
        n = trays * per
        cost = round(random.uniform(25, 60), 2)
        profit = random.choice([15, 20, 25, 30, 40])
        price_exact = (cost + profit) / n
        price = _up(price_exact, 2)
        if abs(price - price_exact) > 1e-9:
            break
    thing = random.choice(["shortbread", "flapjacks", "cupcakes", "tablet"])
    q = Question(
        question_text=(f"A club bakes **{trays} trays** of {thing} to sell at an event. Each tray makes **{per}** pieces. The total cost of making the {thing} is **{_m(cost)}**.\n\n"
                       f"The club wants to make a profit of at least **{_m(profit)}**.\n\nCalculate the **minimum price** to charge for one piece. Round up to the next penny."),
        correct_answer=price, topic=TOPIC, question_type=QTYPE,
        scaffold_steps=[{"prompt": f"How many pieces are there? ({trays} × {per})", "answer": n},
                        {"prompt": "How much money must the club take in? (cost + profit)", "answer": round(cost + profit, 2)},
                        {"prompt": "Divide by the number of pieces.", "answer": round(price_exact, 4)},
                        {"prompt": "Round **up** to the next penny.", "answer": price}],
        worked_solution=[f"Pieces = {trays} × {per} = {n}", f"Money needed = {_m(cost)} + {_m(profit)} = {_m(cost + profit)}",
                         f"Price of one = {_f(round(cost + profit, 2))} ÷ {n} = {_f(round(price_exact, 4))}", f"Round up: **{_m(price)}**"], notes=NOTES)
    q.distractors = [{"value": _r2(cost / n), "mistake": "You only covered the cost. The club also wants the profit, so add it before you divide."},
                     {"value": _r2(price_exact) if _r2(price_exact) < price else price - 0.01,
                      "mistake": "You rounded down. A price that is a bit too low would not give the whole profit, so round up."}]
    q.distractors = [d for d in q.distractors if abs(d["value"] - price) > 0.011]
    return q


PACKS = [
    dict(what="broadband", unit="Mbps", extra="Data (GB)", extras=[25, 50, 100, 200], ask_extra=50, base=(20, 40)),
    dict(what="mobile phone", unit="GB data", extra="Minutes", extras=[500, 1000, 2000, 3000], ask_extra=1000, base=(12, 30)),
    dict(what="gym", unit="classes a week", extra="Pool access", extras=[0, 1], ask_extra=1, base=(25, 55)),
]


def generate_budgeting_costs_l6():
    """Compare packages over a year with conditions (2018 P2 Q3)."""
    for _ in range(200):
        n = 5
        speed_ok = random.sample([52, 52, 38, 52, 52, 40], n)
        usage = random.sample([25, 50, 100, 200, 50, 100], n)
        contract = random.choice([12, 12, 12, 18, 24])
        rows = []
        for i in range(n):
            monthly = round(random.uniform(14, 26), 0) + random.choice([0.99, 0.49, 0])
            setup = random.choice([0, 0, 29.99, 49.99, 59.99, 79.99])
            line = random.choice([6.99, 7.99, 8.95])
            term = random.choice([12, 12, 12, 18, 24])
            rows.append(dict(P="ABCDE"[i], speed=speed_ok[i], usage=usage[i], line=line, monthly=monthly, setup=setup, term=term))
        need_speed, need_usage = 52, 50
        ok = [r for r in rows if r["speed"] >= need_speed and r["usage"] >= need_usage and r["term"] == 12]
        if len(ok) >= 2:
            def cost(r):
                return r["setup"] + 12 * (r["monthly"] + r["line"])
            costs = sorted((_r2(cost(r)), r["P"]) for r in ok)
            if costs[1][0] - costs[0][0] > 3:
                break
    else:
        raise RuntimeError("no packages")
    table = ("| Package | Speed (Mbps) | Usage (GB) | Monthly line rental | Monthly broadband cost | Set-up fee | Contract (months) |\n|---|---|---|---|---|---|---|\n"
             + "\n".join(f"| {r['P']} | {r['speed']} | {r['usage']} | {_m(r['line'])} | {_m(r['monthly'])} | {_m(r['setup'])} | {r['term']} |" for r in rows))
    best_cost, best = costs[0]
    text = (f"Ross is choosing a broadband package. He needs:\n\n- a speed of at least **{need_speed} Mbps**\n- at least **{need_usage} GB** of usage\n- a **12 month** contract\n\n{table}\n\n"
            f"He will choose the package with the lowest **cost for one year**: the set-up fee, plus 12 months of line rental and broadband.")
    a = make_part("(a)", "Calculate the **cost for one year** of the cheapest package that meets all three needs.", best_cost,
                  scaffold_steps=[{"prompt": "Which packages have a speed of at least 52, at least 50 GB and a 12 month contract? Count them.", "answer": len(ok)},
                                  {"prompt": f"Year cost for package {best}: set-up fee + 12 × (line rental + monthly cost).", "answer": best_cost}],
                  worked_solution=[f"Packages that meet the needs: {', '.join(r['P'] for r in ok)}."] +
                                  [f"Package {r['P']}: {_m(r['setup'])} + 12 × ({_m(r['line'])} + {_m(r['monthly'])}) = {_m(_r2(cost(r)))}" for r in ok] +
                                  [f"Lowest: **{_m(best_cost)}** (package {best})."])
    b = make_part("(b)", "Which package will Ross choose?", best, options=[r["P"] for r in ok],
                  worked_solution=[f"Package {best} is the cheapest of the packages that meet his needs."])
    parts = [a, b]
    return Question(question_text=text, correct_answer=best_cost, topic=TOPIC, question_type=QTYPE, parts=parts,
                    worked_solution=multipart_worked_solution(parts), notes=NOTES)


def generate_budgeting_costs_question():
    return random.choice([generate_budgeting_costs_l1, generate_budgeting_costs_l2, generate_budgeting_costs_l3,
                          generate_budgeting_costs_l4, generate_budgeting_costs_l5, generate_budgeting_costs_l6])()
