"""Anonym besøgstælling med GoatCounter (ingen cookies, ingen IP-adresser gemt).

Hvert sidebesøg sendes som en lille GET til GoatCounters tælle-endpoint, en gang pr. side pr. browserfane
(session_state på serveren, sessionStorage i browseren), så klik i widgets og omtegninger ikke tæller med.
Vores egen vågen-bot (.github/hold_vaagen.py) tælles ikke: en browser styret af Playwright o.l. har
navigator.webdriver sat (og "Headless" i user agent).
Tallene ses på https://lakselus.goatcounter.com (kræver login).
"""

import json

import streamlit as st

GOATCOUNTER = "https://lakselus.goatcounter.com/count"

_JS = """
<script>
(function () {
  try {
    if (navigator.webdriver || /headless/i.test(navigator.userAgent)) return;
    var noegle = "talt:" + %(sti)s;  // Streamlit kan køre scriptet igen, når siden tegnes om
    if (sessionStorage.getItem(noegle)) return;
    sessionStorage.setItem(noegle, "1");
    var top_ = window;
    try { top_ = window.top; void top_.document.referrer; } catch (e) { top_ = window; }
    var q = new URLSearchParams({
      p: %(sti)s,
      t: %(titel)s,
      r: top_.document.referrer || "",
      s: screen.width + "," + screen.height + "," + (window.devicePixelRatio || 1),
      rnd: Math.random().toString(36).slice(2)
    });
    new Image().src = %(url)s + "?" + q.toString();
  } catch (e) {}
})();
</script>
"""


def tael_besoeg(url_sti: str, titel: str) -> None:
    """Tæller et besøg på siden `url_sti` ("" = forsiden), højst én gang pr. session."""
    talt = st.session_state.setdefault("_talte_sider", set())
    if url_sti in talt:
        return
    talt.add(url_sti)
    st.html(
        _JS % {"sti": json.dumps("/" + url_sti), "titel": json.dumps(titel), "url": json.dumps(GOATCOUNTER)},
        unsafe_allow_javascript=True,
    )
