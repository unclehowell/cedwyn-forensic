/* Forensic Assessments v1.5.0 — gauge dashboard: each card opens its full record in a modal. */
(function () {
  "use strict";
  var grid = document.getElementById("fg-cards");
  var dlg = document.getElementById("fg-modal");
  if (!grid || !dlg || typeof dlg.showModal !== "function") return;
  var titleEl = document.getElementById("fg-modal-title");
  var metaEl = document.getElementById("fg-modal-meta");
  var bodyEl = document.getElementById("fg-modal-body");
  var linksEl = document.getElementById("fg-modal-links");
  var closeBtn = document.getElementById("fg-modal-close");
  var cards = Array.prototype.slice.call(grid.querySelectorAll(".fg-card"));
  var measures = Array.prototype.slice.call(document.querySelectorAll("[data-fg-measure]"));
  var cache = {}, lastFocus = null, currentKey = null, hashOwned = false;

  function setHash(id) {
    try { history.replaceState(null, "", location.pathname + location.search + "#" + id); hashOwned = true; } catch (e) {}
  }
  function clearHash() {
    if (!hashOwned) return;
    try { history.replaceState(null, "", location.pathname + location.search); } catch (e) {}
    hashOwned = false;
  }
  function makeLink(href, label) {
    var a = document.createElement("a");
    a.href = href;
    a.textContent = label;
    return a;
  }
  function fillLinks(nodes) {
    linksEl.textContent = "";
    nodes.forEach(function (n) { linksEl.appendChild(n); });
  }
  function extract(html, baseUrl) {
    var doc = new DOMParser().parseFromString(html, "text/html");
    var main = doc.querySelector("main.faw");
    var root = main || doc.body;
    if (main) {
      var drop = main.querySelectorAll(".fa-parcel,.fa-crumb,h1,.fa-tp,footer.fa-foot,.fa-catalogue-ref,#journal,#fj-link,script,noscript");
      for (var i = 0; i < drop.length; i++) drop[i].remove();
    } else {
      var s = doc.querySelectorAll("script,noscript");
      for (var j = 0; j < s.length; j++) s[j].remove();
    }
    var links = root.querySelectorAll("a[href]");
    for (var k = 0; k < links.length; k++) {
      var raw = links[k].getAttribute("href");
      if (!raw || raw.charAt(0) === "#") continue;
      try {
        var abs = new URL(raw, baseUrl).href;
        links[k].setAttribute("href", abs);
        if (!links[k].target) links[k].setAttribute("rel", "noopener");
      } catch (e) {}
    }
    return root.innerHTML;
  }
  function loadRecord(card) {
    var slug = card.dataset.slug;
    if (window.__FG_EMBED && window.__FG_EMBED[slug]) return Promise.resolve(window.__FG_EMBED[slug]);
    if (cache[slug]) return cache[slug];
    var href = card.getAttribute("href");
    var pageUrl = new URL(href, location.href).href;
    cache[slug] = fetch(href, { credentials: "same-origin" })
      .then(function (r) { if (!r.ok) throw new Error("HTTP " + r.status); return r.text(); })
      .then(function (html) { return extract(html, pageUrl); });
    return cache[slug];
  }
  function prefetch(card) {
    var slug = card.dataset.slug;
    if (window.__FG_EMBED || cache[slug]) return;
    if (window.requestIdleCallback) requestIdleCallback(function () { loadRecord(card).catch(function () {}); }, { timeout: 1200 });
    else loadRecord(card).catch(function () {});
  }
  function openRecord(card) {
    var slug = card.dataset.slug, kind = card.dataset.kind;
    lastFocus = card;
    currentKey = slug;
    titleEl.textContent = card.dataset.name || (card.querySelector(".fg-name") || {}).textContent || "";
    if (kind === "assessed") {
      metaEl.textContent = "Catalogue record " + (card.dataset.cat || "") + " \u00b7 v" + (card.dataset.version || "");
    } else {
      metaEl.textContent = "Not yet assessed \u00b7 correspondence logged";
    }
    var linkNodes = [makeLink(card.getAttribute("href"), "Open full page")];
    if (card.dataset.cat && card.dataset.caturl) linkNodes.push(makeLink(card.dataset.caturl, "Catalogue " + card.dataset.cat));
    linkNodes.push(makeLink("journal/" + slug + "/", "Activity journal"));
    fillLinks(linkNodes);
    bodyEl.innerHTML = '<p class="fg-loading">Loading the record\u2026</p>';
    if (!dlg.open) dlg.showModal();
    document.documentElement.classList.add("fg-modal-open");
    setHash(slug);
    loadRecord(card).then(function (html) {
      if (currentKey !== slug) return;
      bodyEl.innerHTML = html;
    }).catch(function () {
      if (currentKey !== slug) return;
      bodyEl.innerHTML = '<p class="fg-loading">The full record could not be loaded here. Open the full page link below.</p>';
    });
  }
  function openMeasure(btn) {
    var id = btn.dataset.fgMeasure;
    var tpl = document.getElementById("fg-measure-" + id);
    if (!tpl) return;
    lastFocus = btn;
    currentKey = "measure-" + id;
    titleEl.textContent = btn.dataset.title || "";
    metaEl.textContent = btn.dataset.meta || "";
    fillLinks([]);
    bodyEl.textContent = "";
    bodyEl.appendChild(tpl.content.cloneNode(true));
    if (!dlg.open) dlg.showModal();
    document.documentElement.classList.add("fg-modal-open");
    setHash("measure-" + id);
  }
  function closeModal() {
    if (dlg.open) dlg.close();
  }
  cards.forEach(function (card) {
    card.addEventListener("click", function (ev) {
      if (ev.button !== 0 || ev.metaKey || ev.ctrlKey || ev.shiftKey || ev.altKey) return;
      ev.preventDefault();
      openRecord(card);
    });
    card.addEventListener("pointerenter", function () { prefetch(card); });
    card.addEventListener("focus", function () { prefetch(card); });
  });
  measures.forEach(function (btn) {
    btn.addEventListener("click", function () { openMeasure(btn); });
  });
  if (closeBtn) closeBtn.addEventListener("click", closeModal);
  dlg.addEventListener("click", function (ev) {
    if (ev.target === dlg) closeModal();
  });
  dlg.addEventListener("close", function () {
    document.documentElement.classList.remove("fg-modal-open");
    currentKey = null;
    clearHash();
    if (lastFocus && typeof lastFocus.focus === "function") {
      try { lastFocus.focus({ preventScroll: true }); } catch (e) { lastFocus.focus(); }
    }
  });
  function fromHash() {
    var h = decodeURIComponent((location.hash || "").replace(/^#/, ""));
    if (!h) return;
    if (h.indexOf("measure-") === 0) {
      var id = h.slice(8);
      var btn = measures.filter(function (b) { return b.dataset.fgMeasure === id; })[0];
      if (btn) { openMeasure(btn); }
      return;
    }
    var card = cards.filter(function (c) { return c.dataset.slug === h; })[0];
    if (card) openRecord(card);
  }
  fromHash();
})();
