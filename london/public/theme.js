/* Tema meniului: „zi” (hârtie crem) sau „seară” (lemn închis și auriu).
   Se alege înainte să apară pagina, ca să nu clipească. Ordinea:
   1. butonul soare/lună apăsat în vizita asta (ține cât e deschisă fila);
   2. telefonul pus pe modul întunecat: seară;
   3. altfel după soare, la Salonta: zi de la răsărit până la apus, seară după apus. */
(function () {
  "use strict";
  var LAT = 46.8, LNG = 21.65, KEY = "lp-tema", root = document.documentElement;
  var COLOR = { light: "#F4EEE3", dark: "#0E0C0A" };

  /* răsăritul și apusul, în minute de la miezul nopții UTC (formula NOAA, precizie de câteva minute) */
  function sun(d) {
    var rad = Math.PI / 180;
    var doy = Math.round((Date.UTC(d.getUTCFullYear(), d.getUTCMonth(), d.getUTCDate()) - Date.UTC(d.getUTCFullYear(), 0, 0)) / 864e5);
    var g = 2 * Math.PI / 365 * (doy - 1);
    var eq = 229.18 * (0.000075 + 0.001868 * Math.cos(g) - 0.032077 * Math.sin(g) - 0.014615 * Math.cos(2 * g) - 0.040849 * Math.sin(2 * g));
    var de = 0.006918 - 0.399912 * Math.cos(g) + 0.070257 * Math.sin(g) - 0.006758 * Math.cos(2 * g) + 0.000907 * Math.sin(2 * g) - 0.002697 * Math.cos(3 * g) + 0.00148 * Math.sin(3 * g);
    var c = Math.cos(90.833 * rad) / (Math.cos(LAT * rad) * Math.cos(de)) - Math.tan(LAT * rad) * Math.tan(de);
    var ha = Math.acos(Math.max(-1, Math.min(1, c))) / rad, noon = 720 - 4 * LNG - eq;
    return { rise: noon - 4 * ha, set: noon + 4 * ha };
  }
  function auto() {
    try { if (window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches) return "dark"; } catch (e) {}
    var d = new Date(), s = sun(d), now = d.getUTCHours() * 60 + d.getUTCMinutes();
    return now >= s.rise && now < s.set ? "light" : "dark";
  }
  function chosen() { try { var t = sessionStorage.getItem(KEY); return t === "light" || t === "dark" ? t : null; } catch (e) { return null; } }
  function chrome(color) { var m = document.querySelector('meta[name="theme-color"]'); if (m) m.setAttribute("content", color); }
  function apply(t) { root.setAttribute("data-theme", t); chrome(COLOR[t]); }

  apply(chosen() || auto());
  window.LondonTheme = {
    get: function () { return root.getAttribute("data-theme"); },
    auto: auto,
    chosen: chosen,
    apply: apply,
    choose: function (t) { try { sessionStorage.setItem(KEY, t); } catch (e) {} apply(t); },
    chrome: chrome,
    color: function () { return COLOR[root.getAttribute("data-theme")] || COLOR.dark; }
  };
})();
