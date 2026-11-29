/* Velvosoft – site behaviour
   - Enquiry list stored in the visitor's browser (localStorage). Nothing is sent
     anywhere until the visitor taps WhatsApp or Gmail themselves.
   - "Send" buttons open WhatsApp or the Gmail app with the message pre-filled. */
(function () {
  "use strict";

  var EMAIL = "sales@velvosoft.biz";
  var PHONES = [
    { label: "+91 91872 03048", number: "919187203048" },
    { label: "+91 76193 47362", number: "917619347362" }
  ];
  var KEY = "velvosoft_enquiry_v1";

  /* ---------- helpers ---------- */
  function $(sel, root) { return (root || document).querySelector(sel); }
  function $all(sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); }
  function enc(s) { return encodeURIComponent(s); }
  function esc(s) {
    return String(s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }
  function t(str) { return (window.VS_T && window.VS_T[str]) || str; }
  function lbase() { return document.body.getAttribute("data-lbase") || ""; }
  function clampQty(v) { v = parseInt(v, 10); return isNaN(v) || v < 1 ? 1 : Math.min(v, 100000); }

  /* ---------- enquiry storage ---------- */
  function load() {
    try { var d = JSON.parse(localStorage.getItem(KEY) || "[]"); return Array.isArray(d) ? d : []; }
    catch (e) { return []; }
  }
  function save(items) {
    try { localStorage.setItem(KEY, JSON.stringify(items)); } catch (e) {}
    updateBadges();
  }
  function addItem(p) {
    var items = load();
    var found = items.filter(function (i) { return i.id === p.id; })[0];
    if (found) { found.qty = clampQty(found.qty + p.qty); }
    else { items.push({ id: p.id, name: p.name, unit: p.unit, img: p.img, qty: clampQty(p.qty), note: "" }); }
    save(items);
  }
  function updateBadges() {
    var count = load().length;
    $all("[data-enquiry-count]").forEach(function (b) { b.textContent = count; b.setAttribute("data-count", count); });
  }

  /* ---------- device detection ---------- */
  var ua = navigator.userAgent || "";
  var isAndroid = /Android/i.test(ua);
  var isIOS = /iPhone|iPad|iPod/i.test(ua) || (navigator.platform === "MacIntel" && navigator.maxTouchPoints > 1);

  /* ---------- Gmail ---------- */
  function gmailWebUrl(subject, body) {
    return "https://mail.google.com/mail/?view=cm&fs=1&to=" + enc(EMAIL) + "&su=" + enc(subject) + "&body=" + enc(body);
  }
  function openGmail(subject, body) {
    var web = gmailWebUrl(subject, body);
    if (isAndroid) {
      // Opens the Gmail app directly; falls back to Gmail in the browser if the app is missing.
      location.href = "intent:" + EMAIL + "?subject=" + enc(subject) + "&body=" + enc(body) +
        "#Intent;scheme=mailto;package=com.google.android.gm;S.browser_fallback_url=" + enc(web) + ";end";
    } else if (isIOS) {
      var left = false;
      var onHide = function () { left = true; };
      document.addEventListener("visibilitychange", onHide, { once: true });
      location.href = "googlegmail://co?to=" + enc(EMAIL) + "&subject=" + enc(subject) + "&body=" + enc(body);
      setTimeout(function () { if (!left && !document.hidden) { location.href = web; } }, 1600);
    } else {
      var w = window.open(web, "_blank", "noopener");
      if (!w) { location.href = web; }
    }
  }

  /* ---------- WhatsApp ---------- */
  function openWhatsApp(number, text) {
    var url = "https://wa.me/" + number + (text ? "?text=" + enc(text) : "");
    var w = window.open(url, "_blank", "noopener");
    if (!w) { location.href = url; }
  }

  /* ---------- toast ---------- */
  var toastTimer;
  function toast(html) {
    var t = $(".toast");
    if (!t) { t = document.createElement("div"); t.className = "toast"; t.setAttribute("role", "status"); document.body.appendChild(t); }
    t.innerHTML = html;
    t.classList.add("show");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { t.classList.remove("show"); }, 3500);
  }

  /* ---------- nav ---------- */
  function initNav() {
    var btn = $(".nav-toggle"), nav = $(".nav");
    if (!btn || !nav) return;
    btn.addEventListener("click", function () {
      var open = nav.classList.toggle("open");
      btn.setAttribute("aria-expanded", open ? "true" : "false");
    });
  }

  /* ---------- floating WhatsApp ---------- */
  function initWaFloat() {
    var wrap = $(".wa-float");
    if (!wrap) return;
    var btn = $(".wa-btn", wrap), menu = $(".wa-menu", wrap);
    btn.addEventListener("click", function (e) {
      e.stopPropagation();
      var open = menu.classList.toggle("open");
      btn.setAttribute("aria-expanded", open ? "true" : "false");
    });
    document.addEventListener("click", function (e) { if (!wrap.contains(e.target)) menu.classList.remove("open"); });
    $all("[data-wa]", wrap).forEach(function (a) {
      a.addEventListener("click", function (e) {
        e.preventDefault();
        openWhatsApp(a.getAttribute("data-wa"), "Hello Velvosoft, I would like to know more about your tissue products.");
      });
    });
  }

  /* ---------- product cards ---------- */
  function initProducts() {
    $all(".qty").forEach(function (q) {
      var input = $("input", q);
      $all("button", q).forEach(function (b) {
        b.addEventListener("click", function () {
          var step = b.getAttribute("data-step") === "-" ? -1 : 1;
          input.value = clampQty(clampQty(input.value) + step);
        });
      });
      input.addEventListener("change", function () { input.value = clampQty(input.value); });
    });
    $all("[data-add]").forEach(function (b) {
      b.addEventListener("click", function () {
        var card = b.closest("[data-product]");
        var qtyInput = card && $(".qty input", card);
        addItem({
          id: b.getAttribute("data-add"),
          name: b.getAttribute("data-name"),
          unit: b.getAttribute("data-unit") || "cartons",
          img: b.getAttribute("data-img") || "",
          qty: qtyInput ? clampQty(qtyInput.value) : 1
        });
        toast(esc(t("Added")) + " <b>" + esc(b.getAttribute("data-name")) + "</b> " + esc(t("to your enquiry list.")) + " <a href='" + lbase() + "enquiry.html'>" + esc(t("View list →")) + "</a>");
      });
    });

    var filters = $all(".filter");
    filters.forEach(function (f) {
      f.addEventListener("click", function () {
        filters.forEach(function (x) { x.classList.remove("active"); x.setAttribute("aria-pressed", "false"); });
        f.classList.add("active"); f.setAttribute("aria-pressed", "true");
        var cat = f.getAttribute("data-filter");
        $all("[data-product]").forEach(function (p) {
          p.style.display = (cat === "all" || p.getAttribute("data-cat") === cat) ? "" : "none";
        });
      });
    });
    if (filters.length && location.hash) {
      var h = location.hash.slice(1);
      var target = $('.filter[data-filter="' + h + '"]');
      var prod = document.getElementById(h);
      if (!target && prod && prod.hasAttribute("data-product")) {
        target = $('.filter[data-filter="' + prod.getAttribute("data-cat") + '"]');
      }
      if (target) target.click();
      if (prod) setTimeout(function () { prod.scrollIntoView({ block: "center" }); prod.classList.add("in"); }, 50);
    }
  }

  /* ---------- enquiry page ---------- */
  function buildEnquiryText(details) {
    var items = load();
    var lines = ["Hello Velvosoft,", "", "I would like a quote for the following products:", ""];
    items.forEach(function (i, n) {
      lines.push((n + 1) + ". " + i.name + " – " + i.qty + " " + i.unit + (i.note ? " (" + i.note + ")" : ""));
    });
    lines.push("");
    if (details.custom) lines.push("Custom branding needed: " + details.custom);
    if (details.message) { lines.push("Additional details: " + details.message); }
    lines.push("", "My details:");
    lines.push("Name: " + details.name);
    if (details.company) lines.push("Company: " + details.company);
    lines.push("Phone: " + details.phone);
    if (details.email) lines.push("Email: " + details.email);
    if (details.city) lines.push("Delivery city: " + details.city);
    lines.push("", "Thank you.");
    return lines.join("\n");
  }

  function initEnquiryPage() {
    var list = $("#enquiry-list");
    if (!list) return;
    var base = document.body.getAttribute("data-base") || "";

    function render() {
      var items = load();
      if (!items.length) {
        list.innerHTML = "<div class='empty'><img class='mascot' src='" + base + "assets/img/mascot-sm.webp' alt='' width='140' style='width:140px;margin:0 auto 12px'><p><b>" + esc(t("Your enquiry list is empty.")) + "</b></p><p>" + esc(t("Browse our products and tap “Add to enquiry” to build your list.")) + "</p><a class='btn btn-primary' href='" + lbase() + "products.html'>" + esc(t("Browse products")) + "</a></div>";
        return;
      }
      list.innerHTML = items.map(function (i, idx) {
        return "<div class='enq-item' data-idx='" + idx + "'>" +
          (i.img ? "<img src='" + esc(base + i.img) + "' alt=''>" : "<span></span>") +
          "<div><h3>" + esc(i.name) + "</h3>" +
          "<div class='enq-controls'><div class='qty'><button type='button' data-step='-' aria-label='" + esc(t("Decrease")) + "'>−</button>" +
          "<input type='number' min='1' value='" + clampQty(i.qty) + "' aria-label='" + esc(t("Quantity")) + "'><button type='button' data-step='+' aria-label='" + esc(t("Increase")) + "'>+</button></div>" +
          "<span class='unit'>" + esc(i.unit) + "</span></div>" +
          "<input class='note-in' type='text' maxlength='160' placeholder='" + esc(t("Size, ply, or other notes (optional)")) + "' value='" + esc(i.note || "") + "'></div>" +
          "<button class='remove' type='button'>" + esc(t("Remove")) + "</button></div>";
      }).join("");

      $all(".enq-item", list).forEach(function (row) {
        var idx = parseInt(row.getAttribute("data-idx"), 10);
        var qtyIn = $(".qty input", row);
        function setQty(v) {
          var items = load(); if (!items[idx]) return;
          items[idx].qty = clampQty(v); qtyIn.value = items[idx].qty; save(items);
        }
        $all(".qty button", row).forEach(function (b) {
          b.addEventListener("click", function () { setQty(clampQty(qtyIn.value) + (b.getAttribute("data-step") === "-" ? -1 : 1)); });
        });
        qtyIn.addEventListener("change", function () { setQty(qtyIn.value); });
        $(".note-in", row).addEventListener("input", function (e) {
          var items = load(); if (!items[idx]) return; items[idx].note = e.target.value.slice(0, 160); save(items);
        });
        $(".remove", row).addEventListener("click", function () {
          var items = load(); items.splice(idx, 1); save(items); render();
        });
      });
    }
    render();

    var form = $("#enquiry-form");
    function readDetails() {
      var err = $("#enquiry-error");
      var d = {
        name: form.elements.name.value.trim(),
        company: form.elements.company.value.trim(),
        phone: form.elements.phone.value.trim(),
        email: form.elements.email.value.trim(),
        city: form.elements.city.value.trim(),
        custom: form.elements.custom.value,
        message: form.elements.message.value.trim()
      };
      var problem = "";
      if (!load().length && !d.message) problem = t("Add at least one product, or describe what you need in the message box.");
      else if (!d.name) problem = t("Please enter your name.");
      else if (!/^[+\d][\d\s-]{7,}$/.test(d.phone)) problem = t("Please enter a valid phone number.");
      if (problem) { err.textContent = problem; err.classList.add("show"); return null; }
      err.classList.remove("show");
      return d;
    }
    $all("[data-send-wa]", form).forEach(function (b) {
      b.addEventListener("click", function () {
        var d = readDetails(); if (!d) return;
        openWhatsApp(b.getAttribute("data-send-wa"), buildEnquiryText(d));
      });
    });
    var g = $("[data-send-gmail]", form);
    if (g) g.addEventListener("click", function () {
      var d = readDetails(); if (!d) return;
      openGmail("Product enquiry from " + d.name + (d.company ? " (" + d.company + ")" : ""), buildEnquiryText(d));
    });
    var clear = $("#clear-list");
    if (clear) clear.addEventListener("click", function () {
      if (confirm(t("Remove all products from your enquiry list?"))) { save([]); render(); }
    });
    form.addEventListener("submit", function (e) { e.preventDefault(); });
  }

  /* ---------- contact form ---------- */
  function initContactForm() {
    var form = $("#contact-form");
    if (!form) return;
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var err = $("#contact-error");
      var name = form.elements.name.value.trim();
      var phone = form.elements.phone.value.trim();
      var email = form.elements.email.value.trim();
      var topic = form.elements.topic.value;
      var message = form.elements.message.value.trim();
      if (!name || !message) { err.textContent = t("Please fill in your name and message."); err.classList.add("show"); return; }
      err.classList.remove("show");
      var body = "Hello Velvosoft,\n\n" + message + "\n\nName: " + name +
        (form.elements.company.value.trim() ? "\nCompany: " + form.elements.company.value.trim() : "") +
        (phone ? "\nPhone: " + phone : "") + (email ? "\nEmail: " + email : "") + "\n\nThank you.";
      openGmail(topic + " – " + name, body);
    });
  }


  /* ---------- gallery lightbox ---------- */
  function initLightbox() {
    var links = $all("[data-lightbox]");
    if (!links.length) return;
    var box = document.createElement("div");
    box.className = "lightbox"; box.setAttribute("role", "dialog"); box.setAttribute("aria-modal", "true"); box.setAttribute("aria-label", "Photo viewer");
    box.innerHTML = "<button class='lb-close' type='button' aria-label='" + esc(t("Close")) + "'>×</button><button class='lb-prev' type='button' aria-label='" + esc(t("Previous")) + "'>‹</button><img alt=''><p></p><button class='lb-next' type='button' aria-label='" + esc(t("Next")) + "'>›</button>";
    document.body.appendChild(box);
    var img = $("img", box), cap = $("p", box), cur = 0, last = null;
    function show(i) {
      cur = (i + links.length) % links.length;
      img.src = links[cur].getAttribute("href");
      img.alt = cap.textContent = links[cur].getAttribute("data-caption") || "";
    }
    function close() { box.classList.remove("open"); if (last) last.focus(); }
    links.forEach(function (a, i) {
      a.addEventListener("click", function (e) { e.preventDefault(); last = a; show(i); box.classList.add("open"); $(".lb-close", box).focus(); });
    });
    $(".lb-close", box).addEventListener("click", close);
    $(".lb-prev", box).addEventListener("click", function () { show(cur - 1); });
    $(".lb-next", box).addEventListener("click", function () { show(cur + 1); });
    box.addEventListener("click", function (e) { if (e.target === box) close(); });
    document.addEventListener("keydown", function (e) {
      if (!box.classList.contains("open")) return;
      if (e.key === "Escape") close(); else if (e.key === "ArrowLeft") show(cur - 1); else if (e.key === "ArrowRight") show(cur + 1);
    });
  }

  /* ---------- theme (light / dark) ---------- */
  function initTheme() {
    var root = document.documentElement;
    function apply(theme, save) {
      root.setAttribute("data-theme", theme);
      $all("[data-theme-toggle]").forEach(function (b) {
        b.setAttribute("aria-label", t(theme === "dark" ? "Switch to light mode" : "Switch to dark mode"));
        b.setAttribute("aria-pressed", theme === "dark" ? "true" : "false");
      });
      if (save) { try { localStorage.setItem("vs-theme", theme); } catch (e) {} }
    }
    apply(root.getAttribute("data-theme") === "dark" ? "dark" : "light", false);
    $all("[data-theme-toggle]").forEach(function (b) {
      b.addEventListener("click", function () { apply(root.getAttribute("data-theme") === "dark" ? "light" : "dark", true); });
    });
    if (window.matchMedia) {
      var mq = window.matchMedia("(prefers-color-scheme: dark)");
      var onChange = function (e) {
        var saved = null; try { saved = localStorage.getItem("vs-theme"); } catch (x) {}
        if (!saved) apply(e.matches ? "dark" : "light", false);
      };
      if (mq.addEventListener) mq.addEventListener("change", onChange);
    }
  }

  /* ---------- language switcher ---------- */
  function initLang() {
    $all("[data-lang-select]").forEach(function (sel) {
      sel.addEventListener("change", function () {
        var url = sel.value;
        if (/^(\.\.\/)*([a-z]{2}\/)?[a-z0-9\-\/]+\.html$/.test(url)) location.href = url + location.hash;
      });
    });
  }

  /* ---------- reveal on scroll ---------- */
  function initReveal() {
    var els = $all(".reveal");
    if (!("IntersectionObserver" in window)) { els.forEach(function (e) { e.classList.add("in"); }); return; }
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add("in"); io.unobserve(en.target); } });
    }, { threshold: 0.12 });
    els.forEach(function (e) { io.observe(e); });
  }

  document.addEventListener("DOMContentLoaded", function () {
    initTheme(); initLang(); initNav(); initWaFloat(); initProducts(); initEnquiryPage(); initContactForm(); initLightbox(); initReveal(); updateBadges();
    var y = $("[data-year]"); if (y) y.textContent = new Date().getFullYear();
  });
  window.addEventListener("storage", updateBadges);
})();
