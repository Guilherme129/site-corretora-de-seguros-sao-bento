/* =========================================================
   Formulário de cotação — encaminhamento ao WhatsApp
   Sem backend autorizado: os dados NÃO são enviados a nenhum servidor.
   O formulário monta a mensagem e abre o WhatsApp oficial; o envio só
   acontece quando o próprio visitante toca em "enviar" no WhatsApp.
   ========================================================= */
(function () {
  "use strict";
  var forms = document.querySelectorAll("form[data-quote-form]");
  if (!forms.length) return;

  function onlyDigits(v) { return (v || "").replace(/\D+/g, ""); }
  function maskPhone(v) {
    var d = onlyDigits(v).slice(0, 11);
    if (d.length <= 2) return d.length ? "(" + d : "";
    if (d.length <= 6) return "(" + d.slice(0, 2) + ") " + d.slice(2);
    if (d.length <= 10) return "(" + d.slice(0, 2) + ") " + d.slice(2, 6) + "-" + d.slice(6);
    return "(" + d.slice(0, 2) + ") " + d.slice(2, 7) + "-" + d.slice(7);
  }
  function clean(v, max) { return String(v || "").replace(/[<>]/g, "").replace(/\s+/g, " ").trim().slice(0, max || 200); }

  forms.forEach(function (form) {
    var started = false;
    var loadedAt = Date.now();
    var lastSubmit = 0;
    var status = form.querySelector(".form-status");
    var phone = form.querySelector("[name='telefone']");
    var pjBlock = form.querySelectorAll(".pj-only");

    // Pré-seleção do produto a partir do link (?produto=slug)
    try {
      var slug = new URLSearchParams(location.search).get("produto");
      var sel = form.querySelector("[name='produto']");
      if (slug && sel) {
        var opt = sel.querySelector("option[data-slug='" + slug.replace(/[^a-z0-9-]/g, "") + "']");
        if (opt) opt.selected = true;
      }
    } catch (e) {}

    if (phone) phone.addEventListener("input", function () { phone.value = maskPhone(phone.value); });

    form.addEventListener("focusin", function () {
      if (!started) { started = true; if (window.SBTrack) window.SBTrack("quote_start", { form_id: form.id }); }
    });

    function updatePJ() {
      var t = form.querySelector("[name='tipo']:checked");
      var isPJ = t && t.value === "Pessoa jurídica";
      pjBlock.forEach(function (b) {
        b.hidden = !isPJ;
        b.querySelectorAll("input, select").forEach(function (i) { i.required = isPJ && i.hasAttribute("data-pj-required"); });
      });
    }
    form.querySelectorAll("[name='tipo']").forEach(function (r) { r.addEventListener("change", updatePJ); });
    updatePJ();

    function setError(field, msg) {
      var box = form.querySelector("#" + field.id + "-erro");
      field.setAttribute("aria-invalid", msg ? "true" : "false");
      if (box) box.textContent = msg || "";
    }

    function validate() {
      var ok = true, first = null;
      function check(name, test, msg) {
        var f = form.querySelector("[name='" + name + "']");
        if (!f || f.closest("[hidden]")) return;
        var bad = !test(f);
        setError(f, bad ? msg : "");
        if (bad) { ok = false; if (!first) first = f; }
      }
      check("nome", function (f) { return clean(f.value).length >= 3; }, "Informe seu nome (mínimo de 3 letras).");
      check("telefone", function (f) { var d = onlyDigits(f.value); return d.length === 10 || d.length === 11; }, "Informe um telefone com DDD, por exemplo (15) 98153-9441.");
      check("email", function (f) { return /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(f.value.trim()); }, "Informe um e-mail válido.");
      check("cidade", function (f) { return clean(f.value).length >= 2; }, "Informe sua cidade.");
      check("uf", function (f) { return !!f.value; }, "Selecione o estado.");
      check("produto", function (f) { return !!f.value; }, "Selecione o produto de interesse.");
      check("empresa", function (f) { return !f.required || clean(f.value).length >= 2; }, "Informe o nome da empresa.");
      var tipo = form.querySelector("[name='tipo']:checked");
      var tipoErr = form.querySelector("#" + form.id + "-tipo-erro");
      if (!tipo) { ok = false; if (tipoErr) tipoErr.textContent = "Selecione pessoa física ou jurídica."; if (!first) first = form.querySelector("[name='tipo']"); }
      else if (tipoErr) tipoErr.textContent = "";
      var lgpd = form.querySelector("[name='lgpd']");
      var lgpdErr = form.querySelector("#" + form.id + "-lgpd-erro");
      if (lgpd && !lgpd.checked) { ok = false; if (lgpdErr) lgpdErr.textContent = "É necessário concordar com o uso dos dados para este atendimento."; if (!first) first = lgpd; }
      else if (lgpdErr) lgpdErr.textContent = "";
      if (first) first.focus();
      return ok;
    }

    form.addEventListener("submit", function (e) {
      e.preventDefault();
      status.className = "form-status";
      status.textContent = "";

      // Proteção contra spam: campo-isca, tempo mínimo de preenchimento e intervalo entre envios
      var hp = form.querySelector("[name='website']");
      if (hp && hp.value) return;
      if (Date.now() - loadedAt < 3000) { status.className = "form-status is-error"; status.textContent = "Aguarde alguns segundos e tente novamente."; return; }
      if (Date.now() - lastSubmit < 15000) { status.className = "form-status is-error"; status.textContent = "Você acabou de gerar uma mensagem. Aguarde alguns segundos para gerar outra."; return; }

      if (!validate()) { status.className = "form-status is-error"; status.textContent = "Revise os campos destacados."; return; }
      lastSubmit = Date.now();

      var v = function (n) { var f = form.querySelector("[name='" + n + "']"); return f && !f.closest("[hidden]") ? clean(f.value, n === "mensagem" ? 600 : 120) : ""; };
      var tipo = form.querySelector("[name='tipo']:checked").value;
      var lines = [
        "Olá! Gostaria de solicitar uma cotação.",
        "",
        "Nome: " + v("nome"),
        "Telefone/WhatsApp: " + v("telefone"),
        "E-mail: " + v("email"),
        "Cidade/UF: " + v("cidade") + " - " + v("uf"),
        "Perfil: " + tipo,
        "Produto de interesse: " + v("produto")
      ];
      if (tipo === "Pessoa jurídica") {
        if (v("empresa")) lines.push("Empresa: " + v("empresa"));
        if (v("segmento")) lines.push("Segmento: " + v("segmento"));
      }
      if (v("mensagem")) lines.push("Mensagem: " + v("mensagem"));

      var url = window.SBWaLink ? window.SBWaLink(lines.join("\n")) : "https://wa.me/5515981539441?text=" + encodeURIComponent(lines.join("\n"));
      if (window.SBTrack) window.SBTrack("quote_whatsapp_opened", { form_id: form.id, product_name: v("produto"), customer_type: tipo });
      var win = window.open(url, "_blank", "noopener");
      status.className = "form-status is-ok";
      status.innerHTML = "";
      var p = document.createElement("span");
      p.textContent = "Sua mensagem foi preparada no WhatsApp. O envio só é concluído quando você tocar em “enviar” no aplicativo. ";
      status.appendChild(p);
      if (!win) {
        var a = document.createElement("a");
        a.href = url; a.target = "_blank"; a.rel = "noopener";
        a.textContent = "Se o WhatsApp não abriu, toque aqui.";
        status.appendChild(a);
      }
    });
  });
})();
