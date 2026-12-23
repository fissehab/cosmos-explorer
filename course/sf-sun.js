/* sf-sun.js: the date tool of lesson sf-l5-birth-chart. Which constellation was the Sun really in front of on a date,
   and which sign do the tables give? Names only, never meanings. Nothing is stored or sent: the date stays in the page,
   and the only request is ../data/figures.json (the constellation borders on the Sun's path).
   Method ported from the explorer (index.html: elemsAt, kepler, sunLon, zodAt):
   - Earth's orbit from JPL's approximate elements (Standish, table 1), in the J2000 ecliptic frame, so sunLon is a J2000 longitude,
     the frame of the constellation borders (figures.json "zod": where the ecliptic enters each IAU constellation).
   - The tables' sign uses the ecliptic of date ("tropical"): add the general precession in longitude (IAU 2006, Capitaine et al. 2003),
     plus aberration and the main nutation term, then cut into twelve 30-degree slices from the March equinox. */
(function () {
  "use strict";
  var D2R = Math.PI / 180, J2000 = Date.UTC(2000, 0, 1, 12), DAY = 864e5;
  // Earth-Moon barycentre: [a, e, I, L, long. perihelion, long. node] and rates per Julian century (the same numbers as the explorer)
  var EL = [1.00000261, .01671123, -1.531e-5, 100.46457166, 102.93768193, 0, 5.62e-6, -4.392e-5, -.01294668, 35999.37244981, .32327364, 0];
  var SIGNS = ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo", "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"];
  var NAMES = { Psc: "Pisces", Ari: "Aries", Tau: "Taurus", Gem: "Gemini", Cnc: "Cancer", Leo: "Leo", Vir: "Virgo", Lib: "Libra",
    Sco: "Scorpius", Oph: "Ophiuchus", Sgr: "Sagittarius", Cap: "Capricornus", Aqr: "Aquarius" };
  var zod = null;

  function kepler(a, e, i, O, w, M) {
    M = ((M + Math.PI) % (2 * Math.PI) + 2 * Math.PI) % (2 * Math.PI) - Math.PI;
    var E = M;
    for (var k = 0; k < 60; k++) { var d = (E - e * Math.sin(E) - M) / (1 - e * Math.cos(E)); E -= d; if (Math.abs(d) < 1e-12) break; }
    var xp = a * (Math.cos(E) - e), yp = a * Math.sqrt(1 - e * e) * Math.sin(E);
    var cw = Math.cos(w), sw = Math.sin(w), cO = Math.cos(O), sO = Math.sin(O), ci = Math.cos(i);
    return [(cw * cO - sw * sO * ci) * xp + (-sw * cO - cw * sO * ci) * yp, (cw * sO + sw * cO * ci) * xp + (-sw * sO + cw * cO * ci) * yp];
  }
  // the Sun's longitude seen from Earth, J2000 ecliptic, degrees (the explorer's sunLon)
  function sunLon(ms) {
    var T = (ms - J2000) / DAY / 36525, k = function (n) { return EL[n] + EL[n + 6] * T; };
    var lp = k(4) * D2R, O = k(5) * D2R, p = kepler(k(0), k(1), k(2) * D2R, O, lp - O, k(3) * D2R - lp);
    return ((Math.atan2(-p[1], -p[0]) / D2R) + 360) % 360;
  }
  // the same direction measured from the March equinox of the date, as the sign tables do
  function sunLonOfDate(ms) {
    var T = (ms - J2000) / DAY / 36525;
    var prec = (5028.796195 * T + 1.1054348 * T * T) / 3600;          // general precession in longitude, degrees
    var Om = (125.04452 - 1934.136261 * T) * D2R;                         // the Moon's node, for the main nutation term
    var nut = -17.2 / 3600 * Math.sin(Om), aber = -20.4898 / 3600;        // degrees
    return ((sunLon(ms) + prec + nut + aber) % 360 + 360) % 360;
  }
  function zodAt(l) { var c = zod[0][1]; for (var j = 0; j < zod.length; j++) if (zod[j][0] <= l) c = zod[j][1]; return c; }
  function signAt(l) { return SIGNS[Math.floor(l / 30) % 12]; }
  // what the sky and the tables say over one UTC day; when either changes during the day, give both names
  function look(y, m, d) {
    var t0 = Date.UTC(y, m - 1, d), t1 = t0 + DAY;
    var c0 = NAMES[zodAt(sunLon(t0))], c1 = NAMES[zodAt(sunLon(t1))];
    var s0 = signAt(sunLonOfDate(t0)), s1 = signAt(sunLonOfDate(t1));
    return { con: [c0, c1], sign: [s0, s1], lon: sunLon(t0 + DAY / 2), tlon: sunLonOfDate(t0 + DAY / 2) };
  }
  function load() {
    if (zod) return Promise.resolve();
    return fetch("../data/figures.json").then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
      .then(function (F) { zod = F.zod; });
  }
  var MON = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"];
  function say(out, html) { out.innerHTML = html; }
  function init() {
    var f = document.getElementById("sun-form"), inp = document.getElementById("sun-date"), out = document.getElementById("sun-out");
    if (!f || !inp || !out) return;
    f.hidden = false; /* shown only when the script runs: without it, a submit would put the date in the URL */
    f.addEventListener("submit", function (ev) {
      ev.preventDefault();
      var m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(inp.value || "");
      if (!m) { say(out, "Please choose a date first."); return; }
      var y = +m[1], mo = +m[2], d = +m[3];
      if (y < 1900 || y > 2100) { say(out, "Please choose a date between 1900 and 2100. The tool is checked only for those years."); return; }
      load().then(function () {
        var r = look(y, mo, d), when = d + " " + MON[mo - 1] + " " + y;
        var con = r.con[0] === r.con[1] ? "the Sun was in front of <strong>" + r.con[0] + "</strong>."
          : "the Sun moved from <strong>" + r.con[0] + "</strong> into <strong>" + r.con[1] + "</strong> during the day.";
        var sign = r.sign[0] === r.sign[1] ? "The sign tables give <strong>" + r.sign[0] + "</strong>."
          : "The sign tables change from <strong>" + r.sign[0] + "</strong> to <strong>" + r.sign[1] + "</strong> during the day, so the hour matters.";
        var same = r.con[0] === r.con[1] && r.sign[0] === r.sign[1] && r.con[0].slice(0, 6) === r.sign[0].slice(0, 6);
        say(out, "<p>On " + when + ", " + con + " " + sign + (same ? " This time the sky and the tables agree." : "") + "</p>" +
          "<p>At midday the Sun was " + r.tlon.toFixed(1) + "° past that year's March equinox: the tables count from there. " +
          "Measured against the stars instead, as star maps did in the year 2000, it was at " + r.lon.toFixed(1) + "°. Days run from midnight to midnight, Universal Time.</p>");
      }).catch(function () { say(out, "Sorry, the constellation borders could not be loaded. Please reload the page and try again."); });
    });
  }
  // test hook for the lesson's checks; computes only, stores nothing
  window.SFSUN = { sunLon: sunLon, sunLonOfDate: sunLonOfDate, look: function (y, m, d) { return load().then(function () { return look(y, m, d); }); } };
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init); else init();
})();
