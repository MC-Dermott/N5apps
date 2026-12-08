"""Buttons that open a multiplication (lattice) or division (bus stop) scaffold beside any
NON-CALCULATOR question that needs one (see `metadata["non_calculator"]`, set by the question factory). The pupil types in the numbers themselves, so opening it gives nothing away.

Both tools are Luke's standalone scaffolds (`Resources/Maths/scaffolds/maths_scaffolds.html`), copied
to `assets/maths_scaffolds.html` without the web fonts. One change was made to the copy: the bus stop
also divides a number that already has decimal places. If the standalone changes, port it here.

    render_working_tools(question)                 # in the practice page
    operations(question)                           # {"multiply", "divide"} that apply
"""
import re
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

_ASSET = Path(__file__).parent / "assets" / "maths_scaffolds.html"

TOOLS = {
    "multiply": {"label": "✖️ Multiplication scaffold", "height": 820},
    "divide": {"label": "➗ Division scaffold", "height": 760},
}
_SIGNS = {"multiply": re.compile(r"×|\\times|\\cdot"), "divide": re.compile(r"÷|\\div(?![a-z])|\\[dt]?frac")}
# a question whose own widget is already this tool doesn't need a second copy
_OWN_WIDGET = {"multiply": "lattice_multiplication", "divide": "bus_stop_division"}

_HIDE = "<style>.backBtn, .appContainer h1, .appContainer .sub, .appContainer .foot{display:none!important}</style>"

_SETUP = {
    "multiply": """
  showApp('lat-app');
  document.querySelector('#lat-modePills .pill[data-mode="custom"]').click();
  document.getElementById('lat-modePills').parentElement.style.display = 'none';
  const a = document.getElementById('lat-aInput'), b = document.getElementById('lat-bInput');
  a.value = ''; b.value = '';
  document.getElementById('lat-startBtn').addEventListener('click', () => {
    [a, b].forEach(x => { x.value = x.value.replace(/[£,\\s]/g, ''); });
  }, true);
  document.getElementById('lat-resetBtn').addEventListener('click', () => { a.value = ''; b.value = ''; });
""",
    "divide": """
  showApp('bs-app');
  const setup = document.getElementById('bs-setup');
  setup.innerHTML = `<div class="field" style="display:flex; gap:14px; flex-wrap:wrap;">
      <div><label for="own-number">Number you are dividing</label>
        <input id="own-number" type="text" inputmode="decimal" autocomplete="off" style="width:150px; font-size:18px; padding:8px;"></div>
      <div><label for="own-divisor">Divide by</label>
        <input id="own-divisor" type="text" inputmode="numeric" autocomplete="off" style="width:100px; font-size:18px; padding:8px;"></div>
    </div>
    <div class="checkFeedback bad" id="own-feedback"></div>
    <button class="btn" id="own-start">Start</button>`;
  const number = document.getElementById('own-number'), by = document.getElementById('own-divisor');
  const start = () => {
    const n = number.value.replace(/[£,\\s]/g, ''), d = by.value.replace(/[£,\\s]/g, '');
    const say = text => { document.getElementById('own-feedback').textContent = text; };
    if (!/^\\d{1,7}(\\.\\d{1,4})?$/.test(n)) return say('Type the number you are dividing, using digits (e.g. 428 or 45.60).');
    if (/^\\d*\\.\\d+$/.test(d)) return say('Divide by a whole number: first multiply BOTH numbers by 10, 100 ... until the divisor is whole.');
    if (!/^\\d{1,4}$/.test(d) || Number(d) < 2) return say('Type a whole number of 2 or more to divide by.');
    say('');
    document.getElementById('bs-finishHost').innerHTML = '';
    document.getElementById('bs-checkFeedback').textContent = '';
    window.bsStart({ dividend: n.replace(/^0+(?=\\d)/, ''), divisor: Number(d) });
  };
  document.getElementById('own-start').addEventListener('click', start);
  [number, by].forEach(x => x.addEventListener('keydown', e => { if (e.key === 'Enter') start(); }));
  document.getElementById('bs-resetBtn').addEventListener('click', () => { number.value = ''; by.value = ''; });
""",
}


def build_tool_html(operation):
    page = _ASSET.read_text(encoding="utf-8")
    script = f"{_HIDE}<script>(function(){{{_SETUP[operation]}}})();</script></body>"
    head, _, tail = page.rpartition("</body>")
    return head + script + tail


def _texts(question):
    for q in [question, *question.parts]:
        yield q.question_text
        yield from (str(x) for x in q.worked_solution)
        for step in q.scaffold_steps:
            yield str(step.get("prompt", ""))


def operations(question):
    """Which of "multiply" / "divide" this question involves, in that order; none if a calculator is allowed."""
    if not question.metadata.get("non_calculator"):
        return []
    text = "\n".join(_texts(question))
    own = question.metadata.get("diagram")
    return [op for op, signs in _SIGNS.items() if signs.search(text) and own != _OWN_WIDGET[op]]


def render_working_tools(question):
    wanted = operations(question)
    if not wanted:
        return
    for column, op in zip(st.columns(2), wanted):
        with column:
            show = st.toggle(TOOLS[op]["label"], key=f"tool_{op}_{question.qid}")
        if show:
            components.html(build_tool_html(op), height=TOOLS[op]["height"], scrolling=True)
