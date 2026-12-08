/* =========================================================
   São Bento Corretora — scripts gerais (menu, WhatsApp, cookies, eventos)
   JavaScript puro, sem bibliotecas externas.
   ========================================================= */
(function () {
  "use strict";
  var CFG = window.SB_CONFIG || {};
  var CONSENT_KEY = "sb_cookie_consent";

  /* ---------- Consentimento de cookies ---------- */
  function readConsent() {
    try {
      var c = JSON.parse(localStorage.getItem(CONSENT_KEY) || "null");
      if (c && c.v === CFG.consentVersion) return c;
    } catch (e) {}
    return null;
  }
  function saveConsent(analytics) {
    var c = { v: CFG.consentVersion, analytics: !!analytics, ts: new Date().toISOString() };
    try { localStorage.setItem(CONSENT_KEY, JSON.stringify(c)); } catch (e) {}
    return c;
  }
  var analyticsLoaded = false;
  function loadAnalytics() {
    if (analyticsLoaded) return;
    var c = readConsent();
    if (!c || !c.analytics) return;
    if (!CFG.gtmId && !CFG.ga4Id) return; // sem IDs reais, nada é carregado
    analyticsLoaded = true;
    window.dataLayer = window.dataLayer || [];
    if (CFG.gtmId) {
      window.dataLayer.push({ "gtm.start": Date.now(), event: "gtm.js" });
      var s = document.createElement("script");
      s.async = true;
      s.src = "https://www.googletagmanager.com/gtm.js?id=" + encodeURIComponent(CFG.gtmId);
      document.head.appendChild(s);
    } else if (CFG.ga4Id) {
      window.gtag = function () { window.dataLayer.push(arguments); };
      window.gtag("js", new Date());
      window.gtag("config", CFG.ga4Id, { anonymize_ip: true });
      var g = document.createElement("script");
      g.async = true;
      g.src = "https://www.googletagmanager.com/gtag/js?id=" + encodeURIComponent(CFG.ga4Id);
      document.head.appendChild(g);
    }
    track("page_context", utmParams());
  }

  /* ---------- Eventos (nunca enviar nome, telefone, e-mail ou dados pessoais) ---------- */
  function track(eventName, params) {
    var c = readConsent();
    if (!c || !c.analytics || !analyticsLoaded) return;
    var data = Object.assign({ page_path: location.pathname }, params || {});
    if (CFG.gtmId) {
      window.dataLayer.push(Object.assign({ event: eventName }, data));
    } else if (window.gtag) {
      window.gtag("event", eventName, data);
    }
  }
  window.SBTrack = track;

  /* ---------- Parâmetros UTM (guardados na sessão para campanhas futuras) ---------- */
  function utmParams() {
    var keys = ["utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content"];
    var out = {};
    try {
      var q = new URLSearchParams(location.search);
      keys.forEach(function (k) {
        var v = q.get(k);
        if (v) { sessionStorage.setItem(k, v.slice(0, 100)); }
        var saved = sessionStorage.getItem(k);
        if (saved) out[k] = saved;
      });
    } catch (e) {}
    return out;
  }
  utmParams();

  /* ---------- Banner de cookies ---------- */
  var banner = document.getElementById("cookie-banner");
  var prefs = document.getElementById("cookie-prefs");
  var chk = document.getElementById("cookie-analytics");
  function openBanner(showPrefs) {
    if (!banner) return;
    var c = readConsent();
    if (chk) chk.checked = !!(c && c.analytics);
    banner.hidden = false;
    if (prefs) prefs.hidden = !showPrefs;
  }
  function closeBanner() { if (banner) banner.hidden = true; }
  if (banner) {
    banner.addEventListener("click", function (e) {
      var a = e.target.closest("[data-cookie]");
      if (!a) return;
      var act = a.getAttribute("data-cookie");
      if (act === "accept") { saveConsent(true); closeBanner(); loadAnalytics(); }
      if (act === "reject") { saveConsent(false); closeBanner(); }
      if (act === "prefs") { if (prefs) prefs.hidden = !prefs.hidden; }
      if (act === "save") { saveConsent(chk && chk.checked); closeBanner(); loadAnalytics(); }
    });
    if (!readConsent()) openBanner(false);
  }
  document.querySelectorAll("[data-open-cookies]").forEach(function (b) {
    b.addEventListener("click", function () { openBanner(true); });
  });
  loadAnalytics();

  /* ---------- Menu mobile acessível ---------- */
  var toggle = document.querySelector(".nav-toggle");
  var nav = document.getElementById("main-nav");
  if (toggle && nav) {
    toggle.addEventListener("click", function () {
      var open = toggle.getAttribute("aria-expanded") === "true";
      toggle.setAttribute("aria-expanded", String(!open));
      nav.classList.toggle("is-open", !open);
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && nav.classList.contains("is-open")) {
        nav.classList.remove("is-open");
        toggle.setAttribute("aria-expanded", "false");
        toggle.focus();
      }
    });
  }

  /* ---------- WhatsApp com mensagem por página ---------- */
  function waLink(msg) {
    return "https://wa.me/" + (CFG.whatsappNumber || "5515981539441") + "?text=" + encodeURIComponent(msg || CFG.defaultWhatsappMessage || "");
  }
  window.SBWaLink = waLink;
  var pageMsg = document.body.getAttribute("data-wa-msg") || CFG.defaultWhatsappMessage;
  document.querySelectorAll("a[data-wa]").forEach(function (a) {
    a.href = waLink(a.getAttribute("data-wa") || pageMsg);
  });

  /* ---------- Rastreamento de cliques ---------- */
  document.addEventListener("click", function (e) {
    var a = e.target.closest("a, button");
    if (!a) return;
    var href = a.getAttribute("href") || "";
    var label = a.getAttribute("data-cta") || (a.textContent || "").trim().slice(0, 60);
    if (href.indexOf("wa.me") > -1 || href.indexOf("api.whatsapp.com") > -1) track("whatsapp_click", { cta_label: label });
    else if (href.indexOf("tel:") === 0) track("phone_click", { cta_label: label });
    else if (href.indexOf("mailto:") === 0) track("email_click", { cta_label: label });
    else if (href.indexOf("aggilizador") > -1) track("external_quoter_click", { cta_label: label });
    else if (a.hasAttribute("data-cta")) track("cta_click", { cta_label: label });
  });

  /* ---------- Visualização de produto ---------- */
  var product = document.body.getAttribute("data-product");
  if (product) track("product_view", { product_name: product });

  /* ---------- Soluções por perfil (abas acessíveis) ---------- */
  var tablist = document.querySelector("[data-profile-tabs]");
  if (tablist) {
    var tabs = Array.prototype.slice.call(tablist.querySelectorAll("[role='tab']"));
    function select(tab, focus) {
      tabs.forEach(function (t) {
        var on = t === tab;
        t.setAttribute("aria-selected", String(on));
        t.tabIndex = on ? 0 : -1;
        var p = document.getElementById(t.getAttribute("aria-controls"));
        if (p) p.hidden = !on;
      });
      if (focus) tab.focus();
    }
    tabs.forEach(function (t, i) {
      t.addEventListener("click", function () { select(t, false); });
      t.addEventListener("keydown", function (e) {
        var n = null;
        if (e.key === "ArrowRight" || e.key === "ArrowDown") n = tabs[(i + 1) % tabs.length];
        if (e.key === "ArrowLeft" || e.key === "ArrowUp") n = tabs[(i - 1 + tabs.length) % tabs.length];
        if (e.key === "Home") n = tabs[0];
        if (e.key === "End") n = tabs[tabs.length - 1];
        if (n) { e.preventDefault(); select(n, true); }
      });
    });
    select(tabs[0], false);
  }

  /* ---------- Ano no rodapé ---------- */
  document.querySelectorAll("[data-year]").forEach(function (el) { el.textContent = new Date().getFullYear(); });
})();
