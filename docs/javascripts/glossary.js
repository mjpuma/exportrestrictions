/*
 * Definition bubbles for glossary terms. hooks/glossary.py marks terms in the
 * page text as <abbr class="cs-term" title="..." data-term="key">; the
 * interactive pages add the same markup in JavaScript, sometimes without a
 * title, in which case the definition is read from data/glossary.json.
 *
 * Desktop: hover or keyboard focus shows the bubble. Touch: tap shows it; tap
 * elsewhere, scroll or Escape hides it. The native title tooltip is removed
 * so that only one bubble appears.
 */
(function () {
  "use strict";
  var base = ".";
  try { base = JSON.parse(document.getElementById("__config").textContent).base || "."; } catch (e) { /* default */ }
  var glossaryUrl = base.replace(/\/$/, "") + "/glossary/";
  var data = null, loading = null;
  function load() {
    if (!loading) loading = fetch(base.replace(/\/$/, "") + "/data/glossary.json")
      .then(function (r) { return r.json(); }).then(function (d) { data = d; return d; })
      .catch(function () { data = {}; return data; });
    return loading;
  }

  var bubble = document.createElement("div");
  bubble.className = "cs-bubble"; bubble.id = "cs-bubble"; bubble.setAttribute("role", "tooltip");
  // Essential styles inline, so the bubble works even with an older cached stylesheet.
  Object.assign(bubble.style, { position: "fixed", zIndex: "1000", display: "none", boxSizing: "border-box",
    padding: "0.55rem 0.7rem", borderRadius: "6px", fontSize: "0.68rem", lineHeight: "1.45",
    background: "var(--md-default-bg-color, #fff)", color: "var(--md-default-fg-color, #222)",
    border: "1px solid var(--md-default-fg-color--lightest, #ddd)", boxShadow: "0 4px 16px rgba(0,0,0,0.18)" });
  var current = null, hideTimer = 0;

  function strip(el) {
    if (el.hasAttribute("title")) { el.setAttribute("data-def", el.getAttribute("title")); el.removeAttribute("title"); }
  }

  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }

  function place(el) {
    var r = el.getBoundingClientRect(), vw = document.documentElement.clientWidth, vh = window.innerHeight;
    bubble.style.maxWidth = Math.min(320, vw - 16) + "px";
    bubble.style.left = "0px"; bubble.style.top = "0px";
    var bw = bubble.offsetWidth, bh = bubble.offsetHeight;
    var left = Math.min(Math.max(8, r.left + r.width / 2 - bw / 2), vw - bw - 8);
    var top = r.bottom + 8;
    if (top + bh > vh - 8 && r.top - bh - 8 > 8) top = r.top - bh - 8;
    bubble.style.left = left + "px"; bubble.style.top = top + "px";
  }

  function render(el, term, def) {
    var key = el.getAttribute("data-term");
    bubble.innerHTML = '<div class="cs-bubble-h">' + esc(term) + "</div><div>" + esc(def) + "</div>" +
      (key ? '<a class="cs-bubble-more" href="' + glossaryUrl + "#g-" + encodeURIComponent(key) + '">Glossary</a>' : "");
    bubble.style.display = "block";
    place(el);
  }

  function show(el) {
    clearTimeout(hideTimer);
    if (!bubble.parentNode) document.body.appendChild(bubble);
    strip(el);
    if (current && current !== el) current.removeAttribute("aria-describedby");
    current = el; el.setAttribute("aria-describedby", "cs-bubble");
    var key = el.getAttribute("data-term"), def = el.getAttribute("data-def");
    var known = data && key && data[key];
    if (known) render(el, known.term, def || known.definition);
    else {
      if (def) render(el, el.textContent, def);
      load().then(function (d) { if (current === el && d[key]) render(el, d[key].term, def || d[key].definition); });
    }
  }

  function hide() {
    bubble.style.display = "none";
    if (current) current.removeAttribute("aria-describedby");
    current = null;
  }
  function hideSoon() { clearTimeout(hideTimer); hideTimer = setTimeout(hide, 180); }

  function termOf(target) { return target && target.closest ? target.closest(".cs-term") : null; }

  document.addEventListener("pointerover", function (e) {
    if (e.pointerType !== "mouse") return;
    var t = termOf(e.target);
    if (t) show(t); else if (bubble.contains(e.target)) clearTimeout(hideTimer);
  });
  document.addEventListener("pointerout", function (e) {
    if (e.pointerType !== "mouse") return;
    if (termOf(e.target) || bubble.contains(e.target)) hideSoon();
  });
  document.addEventListener("focusin", function (e) { var t = termOf(e.target); if (t) show(t); });
  document.addEventListener("focusout", function (e) { if (termOf(e.target)) hideSoon(); });
  function outside(e) { if (isOpen() && !termOf(e.target) && !bubble.contains(e.target)) hide(); }
  document.addEventListener("click", outside);
  document.addEventListener("touchstart", outside, { passive: true });
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape") hide();
    if ((e.key === "Enter" || e.key === " ") && termOf(e.target)) { e.preventDefault(); show(termOf(e.target)); }
  });
  window.addEventListener("scroll", function () { if (current) place(current); }, { passive: true });
  function isOpen() { return bubble.style.display === "block"; }
  window.addEventListener("resize", hide);

  function onTermClick(e) {
    // Inside a label, a tap would otherwise move focus to the slider.
    if (this.closest("label")) e.preventDefault();
    e.stopPropagation();
    show(this);
  }
  function bind(el) {
    if (el.__csBound) return;
    el.__csBound = true;
    strip(el);
    el.setAttribute("role", "button");
    if (!el.hasAttribute("tabindex")) el.setAttribute("tabindex", "0");
    el.style.cursor = "pointer";
    el.addEventListener("click", onTermClick);
  }
  function bindAll(root) {
    if (root.nodeType !== 1) return;
    if (root.matches && root.matches(".cs-term")) bind(root);
    root.querySelectorAll && root.querySelectorAll(".cs-term").forEach(bind);
  }
  function stripAll() {
    bindAll(document.body);
    new MutationObserver(function (muts) {
      muts.forEach(function (m) { m.addedNodes.forEach(bindAll); });
    }).observe(document.body, { childList: true, subtree: true });
    if (document.querySelector(".cs-term, #toy-explorer, #lit-explorer")) load();
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", stripAll); else stripAll();
})();
