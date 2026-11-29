/* ReCCoS site script. The pages work without it; it adds the countdown, paper search,
   the photo viewer, citation tabs and copying, and remembers the reader's language. */
(function () {
  "use strict";
  var KEY = "reccos-lang";
  var root = document.documentElement;
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  function getLang() { try { return localStorage.getItem(KEY); } catch (e) { return null; } }
  function setLang(l) { try { localStorage.setItem(KEY, l); } catch (e) {} }
  function uiLang() { return root.getAttribute("data-ui") || root.lang || "en"; }

  /* Language. Pages that exist in both languages: remember the one being read.
     Paper pages exist once, in English: the EN/BM buttons swap their labels. */
  if (!root.hasAttribute("data-labels")) {
    if (root.lang === "en" || root.lang === "ms") setLang(root.lang);
    $$("[data-setlang]").forEach(function (a) {
      a.addEventListener("click", function () { setLang(a.getAttribute("data-setlang")); });
    });
  } else {
    var applyLabels = function (l) {
      $$("[data-ms]").forEach(function (el) {
        if (!el.hasAttribute("data-en")) el.setAttribute("data-en", el.textContent);
        el.textContent = l === "ms" ? el.getAttribute("data-ms") : el.getAttribute("data-en");
        el.lang = l;
      });
      $$("[data-ms-href]").forEach(function (el) {
        if (!el.hasAttribute("data-en-href")) el.setAttribute("data-en-href", el.getAttribute("href"));
        el.setAttribute("href", l === "ms" ? el.getAttribute("data-ms-href") : el.getAttribute("data-en-href"));
      });
      $$("[data-uilang]").forEach(function (b) { b.setAttribute("aria-pressed", b.getAttribute("data-uilang") === l ? "true" : "false"); });
      root.setAttribute("data-ui", l);
    };
    if (getLang() === "ms") applyLabels("ms");
    $$("[data-uilang]").forEach(function (b) {
      b.addEventListener("click", function () { var l = b.getAttribute("data-uilang"); setLang(l); applyLabels(l); });
    });
  }

  /* Countdown to an upcoming edition. */
  $$("[data-countdown]").forEach(function (el) {
    var start = Date.parse(el.getAttribute("data-countdown"));
    if (isNaN(start)) return;
    var d = Math.ceil((start - Date.now()) / 86400000);
    var text = d > 1 ? el.getAttribute("data-t-days").replace("%d", d)
      : d === 1 ? el.getAttribute("data-t-tomorrow")
      : d === 0 ? el.getAttribute("data-t-today")
      : el.getAttribute("data-t-held");
    el.querySelector("span").textContent = text;
    el.hidden = false;
  });

  /* Search and sort on a proceedings volume page. */
  var q = document.getElementById("q"), list = document.getElementById("plist");
  if (q && list) {
    var rows = $$("li", list), sortSel = document.getElementById("sort");
    var count = document.getElementById("count"), empty = document.getElementById("empty");
    var allText = count.textContent;
    var run = function () {
      var words = q.value.trim().toLowerCase().split(/\s+/).filter(Boolean), n = 0;
      rows.forEach(function (li) {
        var hay = li.getAttribute("data-q");
        var hit = words.every(function (w) { return hay.indexOf(w) !== -1; });
        li.hidden = !hit;
        if (hit) n++;
      });
      count.textContent = words.length ? count.getAttribute("data-t-some").replace("%d", n).replace("%t", rows.length) : allText;
      empty.hidden = n !== 0;
    };
    var sort = function () {
      var byTitle = sortSel.value === "title";
      rows.slice().sort(function (a, b) {
        return byTitle ? a.getAttribute("data-title").localeCompare(b.getAttribute("data-title"))
          : a.getAttribute("data-order") - b.getAttribute("data-order");
      }).forEach(function (li) { list.appendChild(li); });
    };
    q.addEventListener("input", run);
    sortSel.addEventListener("change", sort);
    if (q.value) run();
  }

  /* Photo viewer for an edition's gallery. Without the script, tiles open the full photo. */
  var lb = document.getElementById("lb");
  var tiles = $$("[data-lb]");
  if (lb && tiles.length) {
    var img = lb.querySelector("img"), cap = lb.querySelector(".lb-cap"), num = lb.querySelector(".lb-n");
    var paper = lb.querySelector(".lb-paper"), idx = 0, back = null;
    var show = function (i) {
      idx = (i + tiles.length) % tiles.length;
      var t = tiles[idx], c = t.getAttribute("data-caption"), p = t.getAttribute("data-paper");
      img.src = t.getAttribute("href");
      img.alt = c;
      cap.textContent = c;
      num.textContent = (idx + 1) + " " + lb.getAttribute("data-t-of") + " " + tiles.length;
      if (p) { paper.hidden = false; paper.href = p; paper.textContent = lb.getAttribute("data-t-read") + " · " + t.getAttribute("data-paper-id"); }
      else { paper.hidden = true; }
    };
    var open = function (i, from) {
      back = from; show(i); lb.hidden = false;
      root.style.overflow = "hidden";
      lb.querySelector(".lb-close").focus();
    };
    var close = function () {
      lb.hidden = true; root.style.overflow = "";
      if (back) back.focus();
    };
    tiles.forEach(function (t, i) {
      t.addEventListener("click", function (e) {
        if (e.metaKey || e.ctrlKey || e.shiftKey || e.button === 1) return;
        e.preventDefault(); open(i, t);
      });
    });
    lb.querySelector(".lb-close").addEventListener("click", close);
    lb.querySelector(".lb-prev").addEventListener("click", function () { show(idx - 1); });
    lb.querySelector(".lb-next").addEventListener("click", function () { show(idx + 1); });
    lb.addEventListener("click", function (e) { if (e.target === lb) close(); });
    document.addEventListener("keydown", function (e) {
      if (lb.hidden) return;
      if (e.key === "Escape") { close(); }
      else if (e.key === "ArrowLeft") { show(idx - 1); }
      else if (e.key === "ArrowRight") { show(idx + 1); }
      else if (e.key === "Tab") {
        var f = $$("button, a:not([hidden])", lb), first = f[0], last = f[f.length - 1];
        if (e.shiftKey && document.activeElement === first) { last.focus(); e.preventDefault(); }
        else if (!e.shiftKey && document.activeElement === last) { first.focus(); e.preventDefault(); }
        return;
      } else { return; }
      e.preventDefault();
    });
  }

  /* Citation formats and copying on a paper page. */
  $$(".cite").forEach(function (box) {
    var pres = $$("pre[data-fmt]", box), btns = $$("button[data-fmt]", box);
    var status = box.querySelector(".status");
    var say = function (key) {
      status.textContent = status.getAttribute((uiLang() === "ms" ? "data-ms-" : "data-t-") + key);
    };
    btns.forEach(function (b) {
      b.addEventListener("click", function () {
        btns.forEach(function (x) { x.setAttribute("aria-pressed", x === b ? "true" : "false"); });
        pres.forEach(function (p) { p.hidden = p.getAttribute("data-fmt") !== b.getAttribute("data-fmt"); });
        status.textContent = "";
      });
    });
    box.querySelector(".copy").addEventListener("click", function () {
      var pre = pres.filter(function (p) { return !p.hidden; })[0];
      var select = function () {
        var r = document.createRange(); r.selectNodeContents(pre);
        var s = window.getSelection(); s.removeAllRanges(); s.addRange(r);
        say("select");
      };
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(pre.textContent).then(function () { say("copied"); }, select);
      } else { select(); }
    });
  });
})();
