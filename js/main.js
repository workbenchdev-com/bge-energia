/* BGE Energia — interações do site */
(function () {
  "use strict";
  document.documentElement.classList.add("js");

  /* ------------------------------------------------------------------
     CONFIGURAÇÃO
     Ajuste aqui os parâmetros do simulador e os IDs de métricas.
  ------------------------------------------------------------------ */
  var CONFIG = {
    // Simulador (confirmar com o cliente: tarifa média da região e R$/kWp usado nas propostas)
    tarifa: 0.92,            // R$ por kWh, com impostos
    geracaoPorKwp: 118,      // kWh gerados por mês por kWp instalado (noroeste do PR)
    potenciaModulo: 610,     // Wp de cada módulo
    areaPorModulo: 2.7,      // m² de telhado por módulo (com espaçamento)
    fatorCompensacao: 0.88,  // parte do consumo compensada (Lei 14.300 / Fio B)
    minimoKwh: { residencial: 50, comercial: 100, rural: 50 },  // custo de disponibilidade
    custoKwp: { residencial: 4000, comercial: 3800, rural: 3700 }, // R$/kWp em sistemas pequenos
    // Métricas: só carregam depois que a pessoa aceita os cookies
    ga4: "",        // ex.: "G-XXXXXXXXXX"
    metaPixel: ""   // ex.: "1234567890"
  };

  var WA = (window.BGE && window.BGE.whatsapp) || "5544998369907";
  var $ = function (s, el) { return (el || document).querySelector(s); };
  var $$ = function (s, el) { return Array.prototype.slice.call((el || document).querySelectorAll(s)); };
  var brl = function (v, dec) {
    return v.toLocaleString("pt-BR", { style: "currency", currency: "BRL", maximumFractionDigits: dec || 0, minimumFractionDigits: dec || 0 });
  };
  var num = function (v, dec) { return v.toLocaleString("pt-BR", { maximumFractionDigits: dec || 0, minimumFractionDigits: dec || 0 }); };

  /* ---------- eventos de conversão */
  function track(evento, dados) {
    dados = dados || {};
    window.dataLayer = window.dataLayer || [];
    window.dataLayer.push(Object.assign({ event: evento }, dados));
    if (typeof window.gtag === "function") window.gtag("event", evento, dados);
    if (typeof window.fbq === "function" && /whatsapp|formulario/.test(evento)) window.fbq("track", "Contact", { content_name: evento });
  }

  /* ---------- WhatsApp */
  function waUrl(msg) { return "https://wa.me/" + WA + "?text=" + encodeURIComponent(msg); }
  var msgPadrao = document.body.getAttribute("data-wa") || "Olá! Vim pelo site da BGE.";
  $$("[data-wa-link]").forEach(function (a) {
    a.href = waUrl(a.getAttribute("data-wa-msg") || msgPadrao);
    a.target = "_blank";
    a.rel = "noopener";
  });
  document.addEventListener("click", function (e) {
    var a = e.target.closest("[data-track]");
    if (a) track(a.getAttribute("data-track"), { pagina: location.pathname });
  });

  /* ---------- topo */
  var topo = $("#topo");
  var aoRolar = function () { topo.classList.toggle("rolou", window.scrollY > 8); };
  window.addEventListener("scroll", aoRolar, { passive: true });
  aoRolar();

  /* ---------- menu */
  var hamb = $("#hamb"), menu = $("#menu");
  function fecharMenuMobile() {
    hamb.setAttribute("aria-expanded", "false");
    menu.classList.remove("aberto");
    document.documentElement.classList.remove("menu-aberto");
  }
  hamb.addEventListener("click", function () {
    var abrir = hamb.getAttribute("aria-expanded") !== "true";
    hamb.setAttribute("aria-expanded", String(abrir));
    menu.classList.toggle("aberto", abrir);
    document.documentElement.classList.toggle("menu-aberto", abrir);
  });
  var desktop = window.matchMedia("(min-width: 961px)");
  function fecharSubs(exceto) {
    $$(".has-sub").forEach(function (li) {
      if (li === exceto) return;
      li.classList.remove("aberto");
      $(".menu-btn", li).setAttribute("aria-expanded", "false");
    });
  }
  $$(".has-sub").forEach(function (li) {
    var btn = $(".menu-btn", li);
    var timer;
    btn.addEventListener("click", function () {
      var abrir = !li.classList.contains("aberto");
      fecharSubs(li);
      li.classList.toggle("aberto", abrir);
      btn.setAttribute("aria-expanded", String(abrir));
    });
    li.addEventListener("mouseenter", function () {
      if (!desktop.matches) return;
      clearTimeout(timer); fecharSubs(li);
      li.classList.add("aberto"); btn.setAttribute("aria-expanded", "true");
    });
    li.addEventListener("mouseleave", function () {
      if (!desktop.matches) return;
      timer = setTimeout(function () { li.classList.remove("aberto"); btn.setAttribute("aria-expanded", "false"); }, 180);
    });
  });
  document.addEventListener("click", function (e) {
    if (!e.target.closest(".has-sub")) fecharSubs();
    if (e.target.closest(".menu a")) fecharMenuMobile();
  });
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape") { fecharSubs(); fecharMenuMobile(); }
  });
  // link ativo
  $$(".menu a").forEach(function (a) {
    var href = a.getAttribute("href");
    if (href && href.indexOf("#") === -1 && location.pathname.replace(/\.html$/, "").indexOf(href) === 0 && href !== "/") a.setAttribute("aria-current", "page");
  });

  /* ---------- animação de entrada + contadores */
  var revelaveis = $$(".titulo-secao, .publico, .etapa, .destaque, .case-card, .serv, .card-serv, .faq-item, .aval-nota, .aval-temas li, .unidades-lista li, .mapa-box, .conta, .mvv article, .sim");
  revelaveis.forEach(function (el, i) { el.classList.add("revela"); el.style.transitionDelay = (i % 4) * 70 + "ms"; });

  function animarNumero(el) {
    var alvo = parseFloat(el.getAttribute("data-conta"));
    var decimal = el.hasAttribute("data-decimal");
    var milhar = el.hasAttribute("data-milhar");
    var ini = performance.now(), dur = 1600;
    function passo(t) {
      var p = Math.min(1, (t - ini) / dur);
      var e = 1 - Math.pow(1 - p, 3);
      var v = alvo * e;
      el.textContent = decimal ? num(v, 1) : milhar ? num(Math.round(v)) : Math.round(v);
      if (p < 1) requestAnimationFrame(passo);
    }
    requestAnimationFrame(passo);
  }

  if ("IntersectionObserver" in window) {
    var io = new IntersectionObserver(function (entradas) {
      entradas.forEach(function (en) {
        if (!en.isIntersecting) return;
        en.target.classList.add("visivel");
        if (en.target.hasAttribute("data-conta")) animarNumero(en.target);
        io.unobserve(en.target);
      });
    }, { rootMargin: "0px 0px -8% 0px", threshold: 0.12 });
    revelaveis.forEach(function (el) { io.observe(el); });
    if (!window.matchMedia("(prefers-reduced-motion: reduce)").matches) $$("[data-conta]").forEach(function (el) { io.observe(el); });
  } else {
    revelaveis.forEach(function (el) { el.classList.add("visivel"); });
  }

  /* ---------- clientes: duplica a faixa para o loop contínuo */
  $$(".marquee-trilho").forEach(function (ul) {
    $$("li", ul).forEach(function (li) {
      var c = li.cloneNode(true); c.setAttribute("aria-hidden", "true"); ul.appendChild(c);
    });
  });

  /* ---------- simulador */
  var sim = $("#sim");
  if (sim) {
    var campo = $("#sim-conta"), range = $("#sim-range"), btn = $("#sim-wa");
    var res = function (k) { return $('[data-res="' + k + '"]', sim); };
    var ultimo = {};

    function lerConta() {
      var v = parseInt(String(campo.value).replace(/\D/g, ""), 10);
      return isNaN(v) ? 0 : v;
    }
    function calcular() {
      var tipo = ($('input[name="tipo"]:checked', sim) || {}).value || "residencial";
      var conta = lerConta();
      var consumo = conta / CONFIG.tarifa;
      var minimo = CONFIG.minimoKwh[tipo];
      var compensavel = Math.max(0, consumo - minimo);
      var kwp = compensavel / CONFIG.geracaoPorKwp;
      var economia = compensavel * CONFIG.tarifa * CONFIG.fatorCompensacao;
      var escala = kwp < 5 ? 1 : kwp < 15 ? 0.92 : kwp < 50 ? 0.85 : kwp < 150 ? 0.78 : 0.72;
      var investimento = kwp * CONFIG.custoKwp[tipo] * escala;
      var payback = economia > 0 ? investimento / (economia * 12) : 0;
      var modulos = Math.ceil(kwp * 1000 / CONFIG.potenciaModulo);
      var valido = conta >= 100 && kwp > 0.5;

      res("mensal").textContent = valido ? brl(economia) : "R$ –";
      res("anual").textContent = valido ? brl(economia * 12) : "R$ –";
      res("25anos").textContent = valido ? brl(economia * 12 * 25) : "R$ –";
      res("kwp").textContent = valido ? num(kwp, 1) + " kWp" : "–";
      res("modulos").textContent = valido ? modulos + " módulos" : "–";
      res("area").textContent = valido ? "≈ " + num(Math.ceil(modulos * CONFIG.areaPorModulo)) + " m²" : "–";
      res("payback").textContent = valido ? "≈ " + num(Math.max(payback, 1.5), 1) + " anos" : "–";

      var nomes = { residencial: "residência", comercial: "empresa", rural: "propriedade rural" };
      ultimo = { tipo: tipo, conta: conta, kwp: kwp, economia: economia };
      var msg = valido
        ? "Olá! Fiz a simulação no site da BGE para " + nomes[tipo] + ": conta média de " + brl(conta) +
          ". Estimativa: sistema de " + num(kwp, 1) + " kWp e economia de cerca de " + brl(economia) + " por mês. Quero receber uma proposta."
        : "Olá! Quero fazer uma simulação de energia solar com a BGE.";
      btn.href = waUrl(msg);
      btn.target = "_blank"; btn.rel = "noopener";
    }
    function formatarCampo() {
      var v = lerConta();
      campo.value = v ? num(v) : "";
    }
    campo.addEventListener("input", function () {
      formatarCampo();
      var v = lerConta();
      range.value = Math.min(Math.max(v, +range.min), +range.max);
      calcular();
    });
    campo.addEventListener("focus", function () { campo.select(); });
    range.addEventListener("input", function () { campo.value = num(+range.value); calcular(); });
    $$('input[name="tipo"]', sim).forEach(function (r) { r.addEventListener("change", calcular); });
    sim.addEventListener("submit", function (e) { e.preventDefault(); });
    btn.addEventListener("click", function () { track("simulador_whatsapp", { conta: ultimo.conta, tipo: ultimo.tipo, kwp: Math.round(ultimo.kwp * 10) / 10 }); });
    var usouSim = false;
    sim.addEventListener("input", function () { if (!usouSim) { usouSim = true; track("simulador_uso"); } });

    // cards "para quem é" pré-selecionam o tipo no simulador (com ?tipo=)
    var tipoUrl = new URLSearchParams(location.search).get("tipo");
    if (tipoUrl) { var r = $('input[name="tipo"][value="' + tipoUrl + '"]', sim); if (r) r.checked = true; }
    formatarCampo();
    calcular();
  }

  /* ---------- filtro de cases */
  var grid = $("[data-cases]");
  var filtros = $(".filtros");
  if (grid && filtros) {
    var chips = $$("[data-filtro-tipo]"), sel = $("[data-filtro-cidade]"), cont = $("[data-contagem]"), vazio = $("[data-vazio]");
    var params = new URLSearchParams(location.search);
    var estado = { tipo: params.get("tipo") || "todos", cidade: params.get("cidade") || "" };
    function aplicar() {
      var n = 0;
      $$(".case-card", grid).forEach(function (c) {
        var ok = (estado.tipo === "todos" || c.getAttribute("data-tipo") === estado.tipo) &&
                 (!estado.cidade || c.getAttribute("data-cidade") === estado.cidade);
        c.hidden = !ok;
        if (ok) { n++; c.classList.add("visivel"); }
      });
      chips.forEach(function (ch) { ch.setAttribute("aria-pressed", String(ch.getAttribute("data-filtro-tipo") === estado.tipo)); });
      sel.value = estado.cidade;
      cont.textContent = n + (n === 1 ? " projeto" : " projetos");
      if (vazio) vazio.hidden = n > 0;
      var q = new URLSearchParams();
      if (estado.tipo !== "todos") q.set("tipo", estado.tipo);
      if (estado.cidade) q.set("cidade", estado.cidade);
      history.replaceState(null, "", location.pathname + (q.toString() ? "?" + q : ""));
    }
    chips.forEach(function (ch) { ch.addEventListener("click", function () { estado.tipo = ch.getAttribute("data-filtro-tipo"); aplicar(); track("filtro_cases", estado); }); });
    sel.addEventListener("change", function () { estado.cidade = sel.value; aplicar(); track("filtro_cases", estado); });
    aplicar();
  }

  /* ---------- YouTube leve: só carrega o player ao clicar */
  document.addEventListener("click", function (e) {
    var b = e.target.closest(".yt[data-yt]");
    if (!b) return;
    var id = b.getAttribute("data-yt");
    var f = document.createElement("iframe");
    f.src = "https://www.youtube-nocookie.com/embed/" + id + "?autoplay=1&rel=0";
    f.title = b.getAttribute("aria-label") || "Vídeo";
    f.allow = "accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture";
    f.allowFullscreen = true;
    b.replaceWith(f);
    track("video_play", { video: id });
  });

  /* ---------- mapa (Google Maps só ao clicar) */
  var mapaBtn = $("[data-mapa-btn]");
  if (mapaBtn) mapaBtn.addEventListener("click", function () {
    var f = document.createElement("iframe");
    f.src = "https://www.google.com/maps?q=BGE+Energia,+Av.+Dr.+Alexandre+Rasgulaeff,+5525,+Maring%C3%A1+-+PR&output=embed";
    f.title = "Mapa: sede da BGE Energia em Maringá";
    f.loading = "lazy";
    f.referrerPolicy = "no-referrer-when-downgrade";
    $("[data-mapa]").replaceChildren(f);
  });

  /* ---------- formulário de orçamento -> WhatsApp */
  var form = $("#form-orcamento");
  if (form) {
    var erro = $("[data-form-erro]", form);
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var faltando = [];
      $$("[required]", form).forEach(function (inp) {
        var ok = inp.type === "checkbox" ? inp.checked : inp.value.trim().length > 1;
        inp.setAttribute("aria-invalid", String(!ok));
        if (!ok) faltando.push(inp);
      });
      if (faltando.length) {
        erro.textContent = faltando.some(function (i) { return i.name === "lgpd"; }) && faltando.length === 1
          ? "Marque a caixa de concordância para enviar."
          : "Preencha nome, WhatsApp e cidade para enviar.";
        erro.hidden = false;
        faltando[0].focus();
        return;
      }
      erro.hidden = true;
      var d = new FormData(form);
      var linhas = [
        "Olá! Quero um orçamento (formulário do site).",
        "Nome: " + d.get("nome"),
        "WhatsApp: " + d.get("telefone"),
        "Tipo: " + d.get("tipo"),
        "Cidade: " + d.get("cidade")
      ];
      if (d.get("conta")) linhas.push("Conta média: R$ " + d.get("conta"));
      if (String(d.get("mensagem")).trim()) linhas.push("Mensagem: " + d.get("mensagem"));
      track("formulario_envio", { tipo: d.get("tipo"), cidade: d.get("cidade") });
      window.open(waUrl(linhas.join("\n")), "_blank", "noopener");
    });
  }

  /* ---------- WhatsApp flutuante: balão aparece uma vez */
  var waF = $(".wa-flutuante");
  if (waF && !sessionStorage.getItem("bge-balao")) {
    setTimeout(function () {
      waF.classList.add("mostra");
      sessionStorage.setItem("bge-balao", "1");
      setTimeout(function () { waF.classList.remove("mostra"); }, 5000);
    }, 9000);
  }

  /* ---------- cookies / LGPD */
  var CHAVE = "bge-cookies";
  var aviso = $("#cookie");
  function carregarMetricas() {
    if (CONFIG.ga4 && !window.gtag) {
      var s = document.createElement("script");
      s.async = true; s.src = "https://www.googletagmanager.com/gtag/js?id=" + CONFIG.ga4;
      document.head.appendChild(s);
      window.dataLayer = window.dataLayer || [];
      window.gtag = function () { window.dataLayer.push(arguments); };
      window.gtag("js", new Date()); window.gtag("config", CONFIG.ga4);
    }
    if (CONFIG.metaPixel && !window.fbq) {
      /* eslint-disable */
      !function(f,b,e,v,n,t,s){if(f.fbq)return;n=f.fbq=function(){n.callMethod?n.callMethod.apply(n,arguments):n.queue.push(arguments)};if(!f._fbq)f._fbq=n;n.push=n;n.loaded=!0;n.version="2.0";n.queue=[];t=b.createElement(e);t.async=!0;t.src=v;s=b.getElementsByTagName(e)[0];s.parentNode.insertBefore(t,s)}(window,document,"script","https://connect.facebook.net/en_US/fbevents.js");
      /* eslint-enable */
      window.fbq("init", CONFIG.metaPixel); window.fbq("track", "PageView");
    }
  }
  var escolha = null;
  try { escolha = localStorage.getItem(CHAVE); } catch (e) {}
  if (escolha === "aceito") carregarMetricas();
  else if (!escolha) aviso.hidden = false;
  $$("[data-cookie]").forEach(function (b) {
    b.addEventListener("click", function () {
      var v = b.getAttribute("data-cookie") === "aceitar" ? "aceito" : "recusado";
      try { localStorage.setItem(CHAVE, v); } catch (e) {}
      aviso.hidden = true;
      if (v === "aceito") carregarMetricas();
    });
  });
  $$("[data-cookie-reabrir]").forEach(function (b) { b.addEventListener("click", function () { aviso.hidden = false; }); });

  /* ---------- ano no rodapé */
  $$("[data-ano]").forEach(function (el) { el.textContent = new Date().getFullYear(); });
})();
