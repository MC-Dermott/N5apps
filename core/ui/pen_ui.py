"""Write-on-the-page pen for every page of the app (like the Kwantum site's Pen button).

The script (core/data/pen.js, a copy of s3-physics-site/site/pen.js) is injected into the Streamlit page itself from a
zero-height component, so it keeps working while the app reruns. Strokes are drawn on a canvas over the scrolling area;
nothing is saved or sent. Close the pen (or reload) to clear the writing.
"""
import json
from pathlib import Path

import streamlit.components.v1 as components

_JS = Path(__file__).resolve().parent.parent / "data" / "pen.js"

_BOOT = """
(function(){
  var P = window.parent, D = P.document;
  if (P.__pen) return;
  var s = D.createElement('script');
  s.textContent = 'window.__PEN_MANUAL = true;' + %s + `
    (function(){
      var doc = document, P_W = function(){ return window.innerWidth; };
      var main = function(){ return doc.querySelector('[data-testid="stMain"]') || doc.querySelector('section.main'); };
      penInit({win: window, scroller: main(), pdf: false, keepOnRoute: true,
        place: function(btn){
          // sit just left of Streamlit's own Deploy / menu buttons, in the top bar like the Kwantum site's Pen button
          var left = P_W();
          doc.querySelectorAll('[data-testid="stToolbarActions"],[data-testid="stMainMenu"],[data-testid="stAppDeployButton"],[data-testid="stStatusWidget"]').forEach(function(e){
            var r = e.getBoundingClientRect(); if (r.width && r.left < left) left = r.left; });
          btn.style.top = '12px'; btn.style.right = (P_W() - left + 12) + 'px';
        }});
    })();`;
  D.head.appendChild(s);
  // hide the empty block this component leaves in the page
  try { var c = window.frameElement.closest('[data-testid="stElementContainer"]'); if (c) c.style.display = 'none'; } catch (e) {}
})();
"""


def render_pen():
    components.html("<script>" + _BOOT % json.dumps(_JS.read_text(encoding="utf-8")) + "</script>", height=0)
