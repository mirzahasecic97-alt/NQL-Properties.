/* The year dial further down the front page, and the letter it writes.
   The weeks come from js/upcoming-data.js, which tools/events.py makes from
   data/events.json. Past weeks drop off by themselves. */
(function () {
  var DAY = 864e5, M = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"];
  function d(iso) { var p = iso.split("-"); return Date.UTC(+p[0], p[1] - 1, +p[2]); }
  var n = new Date(), today = Date.UTC(n.getFullYear(), n.getMonth(), n.getDate());
  function iso(t) { return new Date(t).toISOString().slice(0, 10); }
  function dm(t, y) { var x = new Date(t); return x.getUTCDate() + " " + M[x.getUTCMonth()] + (y ? " " + x.getUTCFullYear() : ""); }
  function short(t) { var x = new Date(t); return x.getUTCDate() + " " + M[x.getUTCMonth()].slice(0, 3); }

  // Which film or picture belongs to which week. A new week without a line
  // here gets the picture of its month.
  var SHOT = {
    "Thanksgiving ski opening": "aspen", "F1 Abu Dhabi Grand Prix": "race", "Festive season": ["film/ski", "film/yacht"],
    "St. Moritz winter: Snow Polo and White Turf": "alps2", "Carnival": "film/toast", "Super Bowl LXI": "film/villas",
    "Milan Fashion Week": "film/door", "Easter": "d-marbella", "Coachella": "film/pool", "The Masters": "film/golf",
    "Monte-Carlo Masters": "cove", "F1 Miami Grand Prix": "car", "Cannes Film Festival": "film/yacht", "Monaco Grand Prix": "film/wake",
    "Ibiza and Mykonos opening": "d-ibiza", "Wimbledon": "palazzo", "America's Cup, Naples": "amalfi", "Monterey Car Week": "polo911",
    "US Open": "dive", "Venice Film Festival": "como", "Cannes Yachting Festival": "bow", "Fashion weeks": "film/paris",
    "F1 United States Grand Prix": "table", "F1 Mexico City Grand Prix": "film/dunes", "Caribbean season opens": "maiora2"
  };
  var MONTH = ["glacier", "skirun", "aperol", "d-tuscany", "coast", "dive", "ferretti", "amalfi", "d-tuscany", "polo911", "jet", "chalet"];

  var ev = (window.NQL_EVENTS || []).map(function (e) { return { t: e.title, a: d(e.starts_on), b: d(e.ends_on || e.starts_on), p: e.places, h: e.hook, fixed: e.dates_fixed }; })
    .filter(function (e) { return e.b >= today && e.a < today + 364 * DAY; }).sort(function (x, y) { return x.a - y.a; });
  ev.forEach(function (e) { e.day = Math.max(0, (e.a - today) / DAY); });
  var year = document.querySelector(".year"), dial = year && year.querySelector(".dial");
  if (!dial || !ev.length) return;
  var $ = function (s) { return year.querySelector(s); };
  var wide = matchMedia("(min-width:900px)"), still = matchMedia("(prefers-reduced-motion: reduce)").matches;
  var svg, dots;

  function draw() {
    var o = [], R = 500, spoke = wide.matches;
    function xy(r, a) { a = a * Math.PI / 180; return [(R + r * Math.sin(a)).toFixed(1), (R - r * Math.cos(a)).toFixed(1)]; }
    var i, a, p, q;
    for (i = 0; i < 365; i += 3.5) { a = i / 365 * 360; p = xy(486, a); q = xy(i % 7 ? 474 : 464, a); o.push('<line class="t" x1="' + p[0] + '" y1="' + p[1] + '" x2="' + q[0] + '" y2="' + q[1] + '"/>'); }
    var x = new Date(today), y0 = x.getUTCFullYear(), m0 = x.getUTCMonth();
    for (i = 0; i <= 12; i++) {
      var s = Date.UTC(y0, m0 + i, 1), nx = Date.UTC(y0, m0 + i + 1, 1);
      var from = Math.max(0, (s - today) / DAY), to = Math.min(365, (nx - today) / DAY);
      if (from > 0 && from < 365) { a = from / 365 * 360; p = xy(486, a); q = xy(430, a); o.push('<line class="m" x1="' + p[0] + '" y1="' + p[1] + '" x2="' + q[0] + '" y2="' + q[1] + '"/>'); }
      if (to - from < 12) continue;
      a = (from + to) / 2 / 365 * 360; p = xy(spoke ? 430 : 408, a);
      o.push('<text x="' + p[0] + '" y="' + p[1] + '" font-size="' + (spoke ? 30 : 31) + '" ' + (spoke ? 'text-anchor="start" dominant-baseline="central" transform="rotate(' + (a + 90) + ' ' : 'text-anchor="middle" transform="rotate(' + a + ' ') + p[0] + ' ' + p[1] + ')">' + M[(m0 + i) % 12] + "</text>");
    }
    ev.forEach(function (e, k) { p = xy(452, e.day / 365 * 360); o.push('<circle class="e" data-k="' + k + '" r="6.5" cx="' + p[0] + '" cy="' + p[1] + '"/>'); });
    dial.innerHTML = '<svg viewBox="0 0 1000 1000" aria-hidden="true">' + o.join("") + "</svg>";
    svg = dial.firstChild; dots = svg.querySelectorAll(".e");
  }
  draw(); wide.addEventListener("change", function () { draw(); turn(); });

  var cur = 0, goal = 0, raf = 0, dragging = false, now = null;
  function wrap(v) { return ((v % 365) + 365) % 365; }
  // The week under the hand: an event if one is near, otherwise an open week.
  function under(day) {
    var best = null, bd = 9;
    ev.forEach(function (e, k) { var g = Math.abs(e.day - day); g = Math.min(g, 365 - g); if (g < bd) { bd = g; best = k; } });
    if (best !== null) return { k: best, day: ev[best].day };
    var w = Math.round(day / 7) * 7; return { k: -1, day: w };
  }
  function turn() {
    var off = wide.matches ? -90 : 0;
    svg.style.transform = "rotate(" + (off - cur / 365 * 360) + "deg)";
    $("[data-month]").textContent = M[new Date(today + Math.min(364, wrap(cur)) * DAY).getUTCMonth()] + ".";
  }
  function step() {
    raf = 0;
    var g = goal - cur;
    if (Math.abs(g) < 0.05) cur = goal; else cur += g * (dragging ? 0.6 : 0.11);
    if (still) cur = goal;
    turn();
    if (cur !== goal) run();
  }
  function run() { if (!raf) raf = requestAnimationFrame(step); }

  var shots = $(".shots");
  var seen = false, want = null; // no film loads before the dial is close
  function shot(name) {
    if (!seen) { want = name; return; }
    if (Array.isArray(name)) name = name[wide.matches ? 1 : 0];
    if (shots.dataset.now === name) return; shots.dataset.now = name;
    var tag = wide.matches ? "-w" : "-t", film = name.indexOf("film/") === 0, el;
    if (film && !still) { el = document.createElement("video"); el.muted = true; el.playsInline = true; el.setAttribute("playsinline", ""); el.poster = "/media/" + name + tag + ".webp"; el.src = "/media/" + name + tag + ".mp4"; }
    else { el = document.createElement("img"); el.src = "/media/" + name + (film ? tag : "") + ".webp"; }
    el.setAttribute("alt", ""); shots.appendChild(el);
    var on = function () { if (el.classList.contains("on")) return; el.classList.add("on"); if (el.play) { var p = el.play(); if (p) p.catch(function () {}); }
      setTimeout(function () { while (shots.children.length > 1 && shots.firstElementChild !== el) shots.removeChild(shots.firstElementChild); }, 1000); };
    if (el.play) { var i = new Image(); i.onload = i.onerror = on; i.src = el.poster; } else { el.onload = on; el.onerror = on; if (el.complete) on(); }
  }

  function tell(u) {
    var key = u.k + ":" + u.day; if (now && now.key === key) return;
    var a, b, title, line, where, e = ev[u.k];
    if (e) { a = e.a; b = e.b; title = e.t; line = e.h + "."; where = e.p; }
    else {
      a = today + u.day * DAY; b = a + 7 * DAY; var m = new Date(a).getUTCMonth(), quiet = m < 2;
      title = quiet ? "The quiet weeks in the mountains" : "An open week";
      line = quiet ? "The same houses, better prices, and the mountain to yourselves." : "Nothing on the calendar. Name the place and we find the house."; where = quiet ? ["Aspen, Colorado", "Vail, Colorado", "Jackson Hole, Wyoming"] : [];
    }
    now = { key: key, k: u.k, a: Math.max(a, today), b: b, title: title, where: where };
    $(".ev").textContent = title;
    $(".pl").textContent = (where.length ? where.map(function (w) { return w.split(",")[0]; }).slice(0, 4).join(", ") + ". " : "") + line;
    $("output").innerHTML = (a === b ? dm(a) : (new Date(a).getUTCMonth() === new Date(b).getUTCMonth() ? new Date(a).getUTCDate() : short(a)) + " to " + short(b)) + "<small>" + (e && !e.fixed ? "usual dates" : new Date(b).getUTCFullYear()) + "</small>";
    dots.forEach(function (c) { c.classList.toggle("on", +c.dataset.k === u.k); });
    dial.setAttribute("aria-valuenow", Math.round(u.day)); dial.setAttribute("aria-valuetext", dm(a, 1) + ", " + title);
    shot(e ? SHOT[e.t] || MONTH[new Date(a).getUTCMonth()] : MONTH[new Date(a).getUTCMonth()]);
  }
  // Go to a day the short way round.
  function go(day) { var g = day - wrap(cur); if (g > 182) g -= 365; if (g < -182) g += 365; goal = cur + g; run(); }
  function settle(day) { var u = under(wrap(day)); go(u.day); tell(u); }

  function angle(e) { var r = dial.getBoundingClientRect(); return Math.atan2(e.clientY - r.top - r.height / 2, e.clientX - r.left - r.width / 2); }
  var last, vel, moved;
  dial.addEventListener("pointerdown", function (e) { dragging = true; moved = 0; vel = 0; last = angle(e); goal = cur; dial.setPointerCapture(e.pointerId); dial.classList.add("drag"); });
  dial.addEventListener("pointermove", function (e) {
    if (!dragging) return; var a = angle(e), g = a - last; if (g > Math.PI) g -= 2 * Math.PI; if (g < -Math.PI) g += 2 * Math.PI; last = a;
    var days = -g / (2 * Math.PI) * 365; goal += days; moved += Math.abs(days); vel = vel * 0.7 + days * 0.3; run();
    var u = under(wrap(goal)); if (moved > 4) tell(u);
  });
  function up(e) {
    if (!dragging) return; dragging = false; dial.classList.remove("drag");
    if (moved < 1.5 && e.type === "pointerup") { // a tap: go to where the finger was
      var a = angle(e) + Math.PI / 2 + (wide.matches ? Math.PI / 2 : 0); if (a > Math.PI) a -= 2 * Math.PI; settle(cur + a / (2 * Math.PI) * 365); return;
    }
    settle(goal + vel * 6);
  }
  dial.addEventListener("pointerup", up); dial.addEventListener("pointercancel", up);
  function next(s) {
    var day = Math.round(wrap(goal)), k = now ? now.k : 0;
    if (k >= 0) k = (k + s + ev.length) % ev.length;
    else { var l = ev.map(function (e, i) { return i; }).filter(function (i) { return s > 0 ? ev[i].day > day : ev[i].day < day; }); k = l.length ? (s > 0 ? l[0] : l[l.length - 1]) : (s > 0 ? 0 : ev.length - 1); }
    go(ev[k].day); tell({ k: k, day: ev[k].day });
  }
  year.querySelectorAll("[data-step]").forEach(function (b) { b.addEventListener("click", function () { next(+b.dataset.step); }); });
  dial.addEventListener("keydown", function (e) { var s = { ArrowRight: 1, ArrowUp: 1, ArrowLeft: -1, ArrowDown: -1 }[e.key]; if (s) { e.preventDefault(); next(s); } });

  tell({ k: 0, day: ev[0].day });
  cur = goal = ev[0].day; turn();
  function arrive() { if (seen) return; seen = true; if (want) shot(want); if (!still) { cur = goal + 46; run(); } }
  if ("IntersectionObserver" in window) new IntersectionObserver(function (es, o) { if (es[0].isIntersecting) { o.disconnect(); arrive(); } }, { rootMargin: "0px 0px -15% 0px" }).observe(year);
  else arrive();

  /* ---------------------------------------------------------- the letter */
  var f = document.getElementById("letter"); if (!f) return;
  var el = f.elements, wa = f.querySelector("[data-wa]");
  function say() {
    f.querySelectorAll(".pick").forEach(function (p) {
      var c = p.querySelector("select,input"), b = p.querySelector("b"), t;
      if (c.type === "date") t = c.value ? dm(d(c.value)) : "a day you choose"; else t = c.options[c.selectedIndex].dataset.say || c.options[c.selectedIndex].text;
      b.textContent = t;
    });
    var x = [].slice.call(f.querySelectorAll("[name=extras]:checked")).map(function (i) { return i.dataset.say; });
    f.querySelector("[data-also]").textContent = x.length ? " Please also arrange " + (x.length > 1 ? x.slice(0, -1).join(", ") + " and " + x[x.length - 1] : x[0]) + "." : "";
    var copy = f.querySelector(".say").cloneNode(true); copy.querySelectorAll("select,input").forEach(function (n) { n.remove(); });
    var text = copy.textContent.replace(/\s+/g, " ").replace(/ ([.,])/g, "$1").trim();
    el.message.value = text; el.location_detail.value = el.place.value;
    wa.href = "https://wa.me/3548572319?text=" + encodeURIComponent(text.replace("Dear NQL,", "Hello NQL,"));
  }
  function place(p) {
    var o = [].slice.call(el.place.options), hit = o.filter(function (x) { return x.value === p; })[0] || o.filter(function (x) { return x.value.split(",")[0].replace(/^St\.? /, "St-") === p.split(",")[0].replace(/^St\.? /, "St-"); })[0];
    if (hit) el.place.value = hit.value; else el.place.selectedIndex = 0;
  }
  el.arrival.min = el.departure.min = iso(today);
  function fill() {
    el.arrival.value = iso(now.a); el.departure.value = iso(now.b > now.a ? now.b : now.a + 3 * DAY);
    if (now.where.length) place(now.where[0]); else el.place.selectedIndex = 0; say();
  }
  fill();
  f.addEventListener("change", function (e) {
    if (e.target === el.arrival && el.departure.value <= el.arrival.value && el.arrival.value) el.departure.value = iso(d(el.arrival.value) + 7 * DAY);
    if (e.target === el.departure && el.arrival.value && el.departure.value && el.departure.value <= el.arrival.value) el.departure.value = iso(d(el.arrival.value) + DAY);
    say();
  });
  f.querySelectorAll("input[type=date]").forEach(function (i) { i.addEventListener("click", function () { try { i.showPicker(); } catch (e) {} }); });
  $("[data-ask]").addEventListener("click", function () { fill(); });
})();
