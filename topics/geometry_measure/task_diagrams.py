"""Task (precedence) diagrams, SQA National 5 style: a table of tasks with the task(s) that must come first and the time each takes,
and a diagram of boxes (letter and time). The questions ask what comes first, which task is in a blank box, the minimum time for the
whole job (the longest route through the diagram) and which route is critical.
Past papers: 2018 P2 Q9, 2019 P2 Q9(b), 2021 P1 Q10, 2022 P1 Q4, 2023 P1 Q10, 2024 P2 Q7(c), 2025 P1 Q3, 2026 P1 Q4."""
import random

from core.models.question_model import Question, make_part, multipart_worked_solution

TOPIC = "Geometry and Measure"
QTYPE = "Task (Precedence) Diagrams"
_DIAG = "topics.geometry_measure.task_diagrams_diagrams"

NOTES = """
**Task (precedence) diagrams**

A big job is split into **tasks**. Some tasks can only start when others are **finished**. The table tells you which ones:
the **preceding task** is the one that must be finished first. *None* means the task can start straight away.

In the diagram each task is a **box**: the **letter** on top and the **time** underneath. An arrow goes **from** a task **to**
the tasks that need it finished.

**Finding the minimum time for the whole job**

1. Write down every **route** through the diagram, from a box with no arrow going in to a box with no arrow coming out.
2. **Add up the times** along each route.
3. The **longest** route is the **minimum time**. Everything on the other routes can fit in around it.

⚠ Use the **longest** total, not the shortest. The job is not finished until the slowest route is finished.
⚠ Check the **units**. If the times are in seconds and the question asks about minutes, change the units at the end (÷ 60).

**Example.** A has no preceding task and takes 4. B needs A and takes 6. C needs A and takes 3. D needs B and C and takes 2.
Route A → B → D = 4 + 6 + 2 = 12. Route A → C → D = 4 + 3 + 2 = 9. The minimum time is **12**.
"""

# letter -> (description, preceding tasks); the table lists the tasks in letter order
SCENARIOS = [
    dict(subject="A bakery is making a batch of bread rolls.", unit="minutes", lo=3, hi=40, step=1, tasks={
        "A": ("Weigh the ingredients", ""), "B": ("Mix the dough", "A"), "C": ("Grease the baking trays", "A"),
        "D": ("Leave the dough to rise", "B"), "E": ("Heat the oven", "C"), "F": ("Shape the rolls", "C D"),
        "G": ("Bake the rolls", "E F"), "H": ("Make the glaze", "B"), "I": ("Glaze the rolls and let them cool", "G H")}),
    dict(subject="A school is painting a classroom.", unit="hours", lo=1, hi=9, step=1, tasks={
        "A": ("Move the furniture out", ""), "B": ("Fill the holes in the walls", "A"), "C": ("Sand the walls", "B"),
        "D": ("Buy the paint", ""), "E": ("Paint the ceiling", "C D"), "F": ("Paint the walls", "E"),
        "G": ("Paint the door frames", "C D"), "H": ("Clean the brushes", "F G"), "I": ("Move the furniture back", "H")}),
    dict(subject="Pupils are building scenery for the school show.", unit="hours", lo=1, hi=8, step=1, tasks={
        "A": ("Design the set", ""), "B": ("Buy the wood", "A"), "C": ("Buy the paint", "A"),
        "D": ("Cut the wood", "B"), "E": ("Build the frames", "D"), "F": ("Paint the backdrop", "C"),
        "G": ("Paint the frames", "C E"), "H": ("Set up on the stage", "F G"), "I": ("Check the lights", "H")}),
    dict(subject="A company is building a garden shed.", unit="hours", lo=1, hi=12, step=1, tasks={
        "A": ("Clear the site", ""), "B": ("Order the materials", ""), "C": ("Lay the base", "A"),
        "D": ("Build the walls", "B C"), "E": ("Fit the roof", "D"), "F": ("Fit the door", "D"),
        "G": ("Fit the window", "D"), "H": ("Paint the outside", "E F G"), "I": ("Tidy the site", "H")}),
    dict(subject="A bike shop is repairing a bike.", unit="minutes", lo=2, hi=30, step=1, tasks={
        "A": ("Check the bike", ""), "B": ("Order the new part", "A"), "C": ("Clean the chain", "A"),
        "D": ("Fit the new part", "B"), "E": ("Oil the chain", "C"), "F": ("Adjust the brakes", "D E"),
        "G": ("Test ride", "F"), "H": ("Pump up the tyres", "A"), "I": ("Final inspection", "G H")}),
    dict(subject="A factory is filling and packing bottles of juice.", unit="seconds", lo=30, hi=600, step=30, tasks={
        "A": ("Fill the bottles", ""), "B": ("Put the caps on", "A"), "C": ("Print the labels", ""),
        "D": ("Stick the labels on", "B C"), "E": ("Make up the boxes", ""), "F": ("Pack the bottles into boxes", "D E"),
        "G": ("Seal the boxes", "F"), "H": ("Load the boxes on a pallet", "G"), "I": ("Wrap the pallet", "H"),
        "J": ("Check the labels", "C")}),
    dict(subject="A cafe is getting ready to serve a large order of sandwiches.", unit="seconds", lo=30, hi=420, step=30, tasks={
        "A": ("Wash the salad", ""), "B": ("Slice the bread", ""), "C": ("Chop the salad", "A"),
        "D": ("Butter the bread", "B"), "E": ("Cook the chicken", ""), "F": ("Slice the chicken", "E"),
        "G": ("Fill the sandwiches", "C D F"), "H": ("Wrap the sandwiches", "G"), "I": ("Put them in the fridge", "H"),
        "J": ("Wipe the counter", "B")}),
]


def _deps(sc):
    return {t: tuple(p.split()) for t, (_, p) in sc["tasks"].items()}


def _routes(deps):
    succ = {t: [] for t in deps}
    for t, ps in deps.items():
        for p in ps:
            succ[p].append(t)
    out = []

    def walk(t, path):
        path = path + [t]
        if not succ[t]:
            out.append(path)
        for s in succ[t]:
            walk(s, path)

    for t in sorted(deps):
        if not deps[t]:
            walk(t, [])
    return out


def _setup(unit=None):
    pool = [s for s in SCENARIOS if unit is None or s["unit"] == unit]
    sc = random.choice(pool)
    deps = _deps(sc)
    for _ in range(300):
        dur = {t: random.randrange(sc["lo"], sc["hi"] + 1, sc["step"]) for t in deps}
        routes = sorted(((sum(dur[t] for t in r), r) for r in _routes(deps)), key=lambda x: -x[0])
        if routes[0][0] > routes[1][0]:
            return sc, deps, dur, routes
    raise RuntimeError("no network with a single longest route")


def _table(sc, dur):
    rows = [f"| {t} | {d} | {p if p else 'None'} | {dur[t]} |"
            for t, (d, p) in sc["tasks"].items() for p in [", ".join(p.split())]]
    return ("| Task | Description | Preceding task | Time (" + sc["unit"] + ") |\n|---|---|---|---|\n" + "\n".join(rows))


def _meta(sc, deps, dur, blank_letters=(), blank_times=(), with_diagram=True):
    m = {"table": f"{sc['subject']} The table shows the tasks, and the task that must be finished before each one can start.\n\n" + _table(sc, dur)}
    if with_diagram:
        m.update({"diagram": "composite_shape", "diagram_params": {
            "module_path": _DIAG, "kind": "network", "width": 640,
            "args": [{t: list(p) for t, p in deps.items()}, dur, list(blank_letters), list(blank_times)]}})
    return m


def _list(items):
    items = list(items)
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1]


def _route_text(r):
    return " → ".join(r)


def _sum_text(route, dur):
    return " + ".join(str(dur[t]) for t in route)


def _min_steps(routes, dur, unit):
    steps = [{"prompt": f"Find the total time of the route **{_route_text(r)}** ({unit}).", "answer": s} for s, r in routes[:4]]
    steps.append({"prompt": "Which total do you choose for the minimum time: the shortest or the longest?", "answer": routes[0][0]})
    return steps


def _min_worked(routes, dur, unit):
    lines = [f"{_route_text(r)}: {_sum_text(r, dur)} = {s}" for s, r in routes]
    lines.append(f"The **longest** route is {_route_text(routes[0][1])}, so the minimum time is **{routes[0][0]} {unit}**.")
    return lines


# ---------------------------------------------------------------- levels
def generate_task_diagrams_l1():
    """Which task must be finished first? (reading the table)"""
    sc, deps, dur, routes = _setup()
    t = random.choice([x for x in sorted(deps) if len(deps[x]) >= 1])
    right = list(deps[t])
    wrong_pool = [x for x in sorted(deps) if x != t]
    options = {" and ".join(right)}
    tries = 0
    while len(options) < 4 and tries < 100:
        tries += 1
        k = random.choice([1, 2])
        pick = sorted(random.sample(wrong_pool, k))
        options.add(" and ".join(pick))
    options = sorted(options)
    right_text = " and ".join(right)
    desc = sc["tasks"][t][0].lower()
    part = make_part(
        "", f"Which task, or tasks, must be finished before task **{t}** ({desc}) can start?", right_text, options=options,
        scaffold_steps=[{"prompt": f"Find task {t} in the table. Read along to the **Preceding task** column. What does it say?", "answer": right_text}],
        worked_solution=[f"In the table, task {t} has preceding task(s) **{right_text}**.", f"Task {t} cannot start until {right_text} {'is' if len(right) == 1 else 'are'} finished."])
    return Question(question_text="Use the table.", correct_answer=right_text, topic=TOPIC,
                    question_type=QTYPE, parts=[part], worked_solution=part.worked_solution, notes=NOTES,
                    metadata=_meta(sc, deps, dur, with_diagram=False))


def generate_task_diagrams_l2():
    """A box in the diagram has no letter: which task is it?"""
    sc, deps, dur, routes = _setup()
    key = {t: (deps[t], dur[t]) for t in deps}
    unique = [t for t in sorted(deps) if sum(1 for u in deps if key[u] == key[t]) == 1 and deps[t]]
    t = random.choice(unique or sorted(deps))
    options = {t}
    others = [x for x in sorted(deps) if x != t]
    while len(options) < 4:
        options.add(random.choice(others))
    options = sorted(options)
    preds = deps[t]
    part = make_part(
        "", f"The box marked **?** in the diagram has lost its letter. It has a time of **{dur[t]} {sc['unit']}**. Which task is it?", t, options=options,
        scaffold_steps=[{"prompt": f"Which tasks have an arrow going **into** the box marked ?  (Arrows come from the tasks that must be finished first.)",
                         "answer": " and ".join(preds) if preds else "none"},
                        {"prompt": "Look in the table for the task with that preceding task and that time. Which letter is it?", "answer": t}],
        worked_solution=[f"Arrows come into the box from {' and '.join(preds) if preds else 'no other box (it starts straight away)'}.",
                         f"In the table, task **{t}** has preceding task{'s' if len(preds) > 1 else ''} {', '.join(preds) if preds else 'None'} and a time of {dur[t]} {sc['unit']}."])
    meta = _meta(sc, deps, dur, blank_letters=[t])
    return Question(question_text="Look at the table and the diagram.", correct_answer=t, topic=TOPIC, question_type=QTYPE,
                    parts=[part], worked_solution=part.worked_solution, notes=NOTES, metadata=meta)


def generate_task_diagrams_l3():
    """The minimum time for the whole job."""
    sc, deps, dur, routes = _setup()
    best = routes[0][0]
    q = Question(
        question_text=f"Use the diagram to work out the **minimum time**, in {sc['unit']}, to complete all of the tasks.",
        correct_answer=best, topic=TOPIC, question_type=QTYPE, scaffold_steps=_min_steps(routes, dur, sc["unit"]),
        worked_solution=_min_worked(routes, dur, sc["unit"]), notes=NOTES, metadata=_meta(sc, deps, dur))
    q.distractors = [{"value": routes[-1][0], "mistake": "You used the shortest route. The job is only finished when the longest route is finished."},
                     {"value": sum(dur.values()), "mistake": "You added every task. Tasks on different routes can be done at the same time."}]
    q.distractors = [d for d in q.distractors if abs(d["value"] - best) > 0.01]
    return q


def generate_task_diagrams_l4():
    """Minimum time and the critical route."""
    sc, deps, dur, routes = _setup()
    best, crit = routes[0]
    shown = routes[:1] + random.sample(routes[1:], min(3, len(routes) - 1))
    options = sorted({_route_text(r) for _, r in shown})
    right = _route_text(crit)
    a = make_part("(a)", f"Calculate the minimum time, in {sc['unit']}, to complete all of the tasks.", best,
                  scaffold_steps=_min_steps(routes, dur, sc["unit"]), worked_solution=_min_worked(routes, dur, sc["unit"]))
    b = make_part("(b)", "Which route is the **critical route** (the one that decides the minimum time)?", right, options=options,
                  scaffold_steps=[{"prompt": "The critical route is the one with the largest total. What is that total?", "answer": best}],
                  worked_solution=[f"The critical route is the longest: **{right}** ({best} {sc['unit']}).",
                                   "If any task on this route is late, the whole job is late."])
    parts = [a, b]
    return Question(question_text="Use the table and the diagram.", correct_answer=best, topic=TOPIC, question_type=QTYPE, parts=parts,
                    worked_solution=multipart_worked_solution(parts), notes=NOTES, metadata=_meta(sc, deps, dur))


def generate_task_diagrams_l5():
    """Times in seconds: minimum time, then is the target met? (2018 P2 Q9(b), 2025 P1 Q3)"""
    sc, deps, dur, routes = _setup("seconds")
    best = routes[0][0]
    target_min = max(2, round(best / 60 + random.choice([-1, 1]) * random.choice([1, 2])))
    if target_min * 60 == best:
        target_min += 1
    meets = best < target_min * 60
    who = random.choice(["The manager", "The supervisor", "The owner"])
    a = make_part("(a)", "Calculate the minimum time, in **seconds**, to complete all of the tasks.", best,
                  scaffold_steps=_min_steps(routes, dur, "seconds"), worked_solution=_min_worked(routes, dur, "seconds"))
    limit = target_min * 60
    right = "Yes, that is correct" if meets else "No, that is not correct"
    options = ["Yes, that is correct", "No, that is not correct"]
    b = make_part("(b)", f"{who} says: *\"The whole job can be done in less than {target_min} minutes.\"* Is that correct?",
                  right, options=options,
                  scaffold_steps=[{"prompt": f"Change {target_min} minutes into seconds. (× 60)", "answer": limit}],
                  worked_solution=[f"{target_min} minutes = {target_min} × 60 = {limit} seconds.",
                                   f"The minimum time is {best} seconds, which is {'less than' if meets else 'not less than'} {limit} seconds.",
                                   f"**{right}**"])
    parts = [a, b]
    return Question(question_text="Use the table and the diagram.", correct_answer=best, topic=TOPIC, question_type=QTYPE, parts=parts,
                    worked_solution=multipart_worked_solution(parts), notes=NOTES, metadata=_meta(sc, deps, dur))


def generate_task_diagrams_question():
    return random.choice([generate_task_diagrams_l1, generate_task_diagrams_l2, generate_task_diagrams_l3,
                          generate_task_diagrams_l4, generate_task_diagrams_l5])()
