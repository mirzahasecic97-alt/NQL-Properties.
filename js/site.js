/* Menu, films that play when seen, the gallery, the WhatsApp button. */
(function () {
  var sheet = document.querySelector(".q-sheet");
  document.querySelectorAll("[data-menu]").forEach(function (b) {
    b.addEventListener("click", function () {
      var on = sheet.classList.toggle("on");
      sheet.inert = !on;
      document.documentElement.style.overflow = on ? "hidden" : "";
      (sheet.querySelector("[data-menu]")).focus({ preventScroll: true });
      if (!on) document.querySelector(".q-head [data-menu]").focus({ preventScroll: true });
    });
  });
  document.addEventListener("keydown", function (e) { if (e.key === "Escape" && sheet.classList.contains("on")) sheet.querySelector("[data-menu]").click(); });

  // The film at the top loops. The still is its first frame, so the change is
  // not seen, and it stays where a film should not load or may not play.
  var hero = document.querySelector("video[data-hero]"), net = navigator.connection || {};
  if (hero && !matchMedia("(prefers-reduced-motion: reduce)").matches && !net.saveData && !/^(slow-)?2g$/.test(net.effectiveType || "")) {
    var start = function () {
      hero.muted = true; hero.src = net.effectiveType === "3g" ? "/video/hero-small.mp4" : "/video/hero.mp4";
      hero.addEventListener("playing", function () { hero.classList.add("on"); }, { once: true });
      var p = hero.play(); if (p) p.catch(function () {});
    };
    if (document.hidden) document.addEventListener("visibilitychange", function on() { if (document.hidden) return; document.removeEventListener("visibilitychange", on); start(); });
    else start();
  }

  // A film plays once when it comes into view and rests on its last frame.
  var still = matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (!still && "IntersectionObserver" in window) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        var v = e.target;
        if (!e.isIntersecting) return;
        if (!v.src) v.src = v.dataset.film;
        v.currentTime = 0; var p = v.play(); if (p) p.catch(function () {});
      });
    }, { threshold: 0.45 });
    document.querySelectorAll("video[data-film]").forEach(function (v) { io.observe(v); });
  }

  var wa = document.querySelector(".wabtn");
  if (wa) {
    var form = document.querySelector("main form"), foot = document.querySelector(".q-foot"), year = document.querySelector(".year");
    var see = function () {
      var h = innerHeight, near = [form, foot, year].some(function (n) { if (!n) return false; var r = n.getBoundingClientRect(); return r.top < h - 60 && r.bottom > 60; });
      wa.classList.toggle("on", scrollY > h * 0.8 && !near);
    };
    addEventListener("scroll", see, { passive: true }); see();
  }

  document.querySelectorAll("[data-strip]").forEach(function (box) {
    var s = box.querySelector(".strip"), n = box.querySelector("[data-n]"), im = [].slice.call(s.children);
    function at() { var c = s.scrollLeft + s.clientWidth / 2, b = 0, d = 1e9; im.forEach(function (x, i) { var m = Math.abs(x.offsetLeft - s.offsetLeft + x.offsetWidth / 2 - c); if (m < d) { d = m; b = i; } }); return s.scrollLeft < 4 ? 0 : b; }
    function show() { n.textContent = at() + 1 + " of " + im.length; }
    s.addEventListener("scroll", show, { passive: true }); show();
    box.querySelectorAll("[data-go]").forEach(function (b) {
      b.addEventListener("click", function () {
        var i = (at() + +b.dataset.go + im.length) % im.length, x = im[i];
        s.scrollTo({ left: x.offsetLeft - s.offsetLeft - (s.clientWidth - x.offsetWidth) / 2, behavior: still ? "auto" : "smooth" });
      });
    });
    var d = document.querySelector("dialog.zoom");
    s.addEventListener("click", function (e) { if (e.target.tagName === "IMG" && d) { d.querySelector("img").src = e.target.src; d.querySelector("img").alt = e.target.alt; d.showModal(); } });
    if (d) d.addEventListener("click", function () { d.close(); });
  });

  // Search in a list of names.
  document.querySelectorAll("[data-find]").forEach(function (box) {
    var q = box.querySelector("input[type=search]"), li = [].slice.call(box.querySelectorAll(".names li")), none = box.querySelector(".none"), btn = [].slice.call(box.querySelectorAll("[data-reg]")), reg = "";
    var few = box.dataset.find === "few";
    function plain(t) { return t.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/\bsaint\b/g, "st").replace(/[^a-z0-9 ]/g, " ").replace(/ +/g, " ").trim(); }
    li.forEach(function (l) { l.k = plain(l.textContent); });
    function go() {
      var t = plain(q.value), c = 0;
      li.forEach(function (l) { var ok = (!reg || l.dataset.r === reg) && (!t || l.k.indexOf(t) >= 0) && (!few || t || l.hasAttribute("data-top")); l.hidden = !ok || (few && c >= 12); if (ok) c++; });
      none.hidden = c > 0;
      if (!c) { var a = none.querySelector("a"); a.href = "/contact?about=rent&place=" + encodeURIComponent(q.value); none.querySelector("b").textContent = q.value; }
    }
    q.addEventListener("input", go);
    btn.forEach(function (b) { b.addEventListener("click", function () { reg = reg === b.dataset.reg ? "" : b.dataset.reg; btn.forEach(function (x) { x.setAttribute("aria-pressed", x.dataset.reg === reg); }); go(); }); });
    var h = decodeURIComponent(location.hash.slice(1)); btn.forEach(function (b) { if (b.dataset.slug === h) b.click(); });
    go();
  });

  // Homes: filter and sort.
  var grid = document.querySelector("[data-homes]");
  if (grid) {
    var cards = [].slice.call(grid.children), count = document.querySelector("[data-count]"), sel = {};
    document.querySelectorAll("[data-by]").forEach(function (s) { sel[s.dataset.by] = s; s.addEventListener("change", run); });
    function run() {
      var c = 0, max = +sel.max.value || 1e12;
      cards.forEach(function (a) {
        var p = +a.dataset.price, ok = (!sel.region.value || a.dataset.region === sel.region.value) && (!sel.type.value || a.dataset.type === sel.type.value) && (max === 1e12 || (p && p <= max));
        a.hidden = !ok; if (ok) c++;
      });
      var o = sel.sort.value;
      cards.slice().sort(function (a, b) { if (!o) return a.dataset.i - b.dataset.i; var x = +a.dataset.price || 1e12, y = +b.dataset.price || 1e12; return o === "up" ? x - y : (y === 1e12 ? 0 : y) - (x === 1e12 ? 0 : x); }).forEach(function (a) { grid.appendChild(a); });
      count.textContent = c === 1 ? "1 home" : c + " homes";
      document.querySelector("[data-nohome]").hidden = c > 0;
    }
    run();
  }

  // The language panel and modals on older pages keep their own scripts.
})();
