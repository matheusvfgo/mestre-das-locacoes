/* Marketing das Locações · site
   Menu do celular, formulário do diagnóstico (abre o WhatsApp) e medição.
   A medição só liga quando o <body> tem data-ga4 (ID do Google Analytics) e a pessoa aceita os cookies. */
(function () {
  "use strict";
  document.documentElement.classList.add("js");

  // ano do rodapé
  document.querySelectorAll("[data-ano]").forEach(function (el) { el.textContent = new Date().getFullYear(); });

  // menu do celular
  var botao = document.querySelector(".menu-botao");
  var menu = document.getElementById("menu");
  if (botao && menu) {
    botao.addEventListener("click", function () {
      var aberto = menu.classList.toggle("aberto");
      botao.setAttribute("aria-expanded", String(aberto));
      botao.querySelector(".sr").textContent = aberto ? "Fechar menu" : "Abrir menu";
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && menu.classList.contains("aberto")) { botao.click(); botao.focus(); }
    });
  }

  // ---------------------------------------------------------------- medição (Google Analytics 4 com consentimento)
  var GA4 = document.body.getAttribute("data-ga4") || "";
  var CHAVE = "mdl-cookies";
  window.dataLayer = window.dataLayer || [];
  function gtag() { window.dataLayer.push(arguments); }
  window.gtag = window.gtag || gtag;

  function carregarGA() {
    if (!GA4 || window.__gaCarregado) return;
    window.__gaCarregado = true;
    var s = document.createElement("script");
    s.async = true;
    s.src = "https://www.googletagmanager.com/gtag/js?id=" + encodeURIComponent(GA4);
    document.head.appendChild(s);
    gtag("js", new Date());
    gtag("config", GA4);
  }

  if (GA4) {
    gtag("consent", "default", { ad_storage: "denied", ad_user_data: "denied", ad_personalization: "denied", analytics_storage: "denied" });
    var escolha = null;
    try { escolha = localStorage.getItem(CHAVE); } catch (e) { /* sem localStorage */ }
    if (escolha === "aceito") {
      gtag("consent", "update", { analytics_storage: "granted" });
      carregarGA();
    } else if (escolha !== "recusado") {
      var aviso = document.createElement("div");
      aviso.className = "aviso-cookies";
      aviso.setAttribute("role", "dialog");
      aviso.setAttribute("aria-label", "Aviso de cookies");
      aviso.innerHTML = '<p>Usamos o Google Analytics para contar visitas e cliques no WhatsApp. Só se você aceitar. <a href="/privacidade.html">Privacidade</a>.</p>' +
        '<div class="botoes"><button type="button" class="botao" data-c="aceito">Aceitar</button><button type="button" class="botao botao--contorno-escuro" data-c="recusado">Recusar</button></div>';
      aviso.addEventListener("click", function (e) {
        var c = e.target.getAttribute && e.target.getAttribute("data-c");
        if (!c) return;
        try { localStorage.setItem(CHAVE, c); } catch (err) { /* sem localStorage */ }
        if (c === "aceito") { gtag("consent", "update", { analytics_storage: "granted" }); carregarGA(); }
        aviso.remove();
      });
      document.body.appendChild(aviso);
    }
  }

  function evento(nome, dados) {
    if (GA4 && window.__gaCarregado) { gtag("event", nome, dados || {}); }
  }

  // cliques no WhatsApp e no telefone
  document.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest("a[href]");
    if (!a) return;
    var href = a.getAttribute("href");
    if (href.indexOf("wa.me/") > -1 || a.getAttribute("data-evento") === "whatsapp_click") {
      evento("whatsapp_click", { link_text: (a.textContent || "").trim().slice(0, 60), page_path: location.pathname });
    } else if (href.indexOf("tel:") === 0) {
      evento("phone_click", { page_path: location.pathname });
    }
  });

  // ---------------------------------------------------------------- formulário do diagnóstico
  var form = document.getElementById("form-diagnostico");
  if (form) {
    var status = form.querySelector(".form-status");
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var obrig = ["nome", "locadora", "cidade"];
      var faltando = [];
      obrig.forEach(function (n) {
        var campo = form.elements[n];
        var vazio = !campo.value.trim();
        campo.setAttribute("aria-invalid", vazio ? "true" : "false");
        if (vazio) faltando.push(campo);
      });
      var equip = Array.prototype.slice.call(form.querySelectorAll('input[name="equipamentos"]:checked')).map(function (c) { return c.value; });
      if (faltando.length) {
        status.textContent = "Preencha nome, locadora e cidade para eu conseguir puxar os números.";
        status.className = "form-status erro";
        faltando[0].focus();
        return;
      }
      if (!equip.length) {
        status.textContent = "Marque pelo menos um equipamento que você aluga.";
        status.className = "form-status erro";
        form.querySelector('input[name="equipamentos"]').focus();
        return;
      }
      var anuncia = form.querySelector('input[name="anuncia"]:checked');
      var linhas = [
        "Olá, Matheus! Quero o diagnóstico grátis.",
        "",
        "Nome: " + form.elements.nome.value.trim(),
        "Locadora: " + form.elements.locadora.value.trim(),
        "Cidade: " + form.elements.cidade.value.trim(),
        "Alugo: " + equip.join(", "),
        "Anuncia no Google: " + (anuncia ? anuncia.value : "não informou")
      ];
      if (form.elements.site.value.trim()) linhas.push("Site/Instagram: " + form.elements.site.value.trim());
      if (form.elements.obs.value.trim()) linhas.push("", form.elements.obs.value.trim());
      var url = "https://wa.me/" + form.getAttribute("data-whatsapp") + "?text=" + encodeURIComponent(linhas.join("\n"));
      status.textContent = "Abrindo o WhatsApp com a sua mensagem…";
      status.className = "form-status";
      evento("generate_lead", { form_name: "diagnostico", equipamentos: equip.join(",") });
      setTimeout(function () { window.location.href = url; }, GA4 && window.__gaCarregado ? 350 : 0);
    });
  }
})();
