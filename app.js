(function () {
  var WA = "5521984198884";

  /* ---- animacao ao rolar ---- */
  var els = document.querySelectorAll(".reveal");
  if ("IntersectionObserver" in window && els.length) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); } });
    }, { threshold: 0.12, rootMargin: "0px 0px -40px 0px" });
    els.forEach(function (el) { io.observe(el); });
  } else { els.forEach(function (el) { el.classList.add("in"); }); }

  /* ---- contadores ---- */
  var reduce = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;
  document.querySelectorAll("[data-count]").forEach(function (el) {
    var end = parseFloat(el.getAttribute("data-count")), dec = (el.getAttribute("data-dec") | 0), done = false;
    function run() {
      if (done) return; done = true;
      if (reduce) { el.textContent = end.toFixed(dec).replace(".", ","); return; }
      var t0 = null, dur = 1400;
      function f(t) {
        if (!t0) t0 = t;
        var p = Math.min((t - t0) / dur, 1), v = end * (1 - Math.pow(1 - p, 3));
        el.textContent = v.toFixed(dec).replace(".", ",");
        if (p < 1) requestAnimationFrame(f);
      }
      requestAnimationFrame(f);
    }
    if ("IntersectionObserver" in window) {
      var o = new IntersectionObserver(function (es) { if (es[0].isIntersecting) { run(); o.disconnect(); } }, { threshold: 0.4 });
      o.observe(el);
    } else run();
  });

  /* ---- videos: so carrega o Instagram ao clicar ---- */
  document.querySelectorAll(".vid button").forEach(function (b) {
    b.addEventListener("click", function () {
      var box = b.parentNode, f = document.createElement("iframe");
      f.src = "https://www.instagram.com/reel/" + b.getAttribute("data-id") + "/embed/";
      f.title = b.getAttribute("data-title") || "Vídeo do Instagram";
      f.loading = "lazy"; f.allow = "encrypted-media; fullscreen";
      var id = b.getAttribute("data-id");
      box.innerHTML = ""; box.classList.add("loading"); box.appendChild(f);
      f.addEventListener("load", function () { f.classList.add("ready"); box.classList.remove("loading"); });
      setTimeout(function () {
        if (box.classList.contains("loading")) {
          var a = document.createElement("a");
          a.className = "fallback"; a.href = "https://www.instagram.com/reel/" + id + "/";
          a.target = "_blank"; a.rel = "noopener"; a.textContent = "Não carregou? Abrir no Instagram";
          box.appendChild(a);
        }
      }, 15000);
    });
  });

  /* ---- teste ---- */
  var root = document.getElementById("quiz");
  if (!root) return;
  var Q = [
    "Nos últimos 6 meses, a pessoa caiu ou quase caiu?",
    "Tem dificuldade para levantar da cama, da cadeira ou do sofá?",
    "Anda com insegurança, arrasta os pés ou precisa de apoio (bengala, andador, parede)?",
    "Ficou internada ou fez cirurgia recentemente e perdeu força ou ritmo?",
    "Cansa ou fica sem ar em atividades simples, como caminhar pela casa?",
    "Evita sair de casa ou se movimentar por medo de cair?"
  ];
  var ans = [], i = 0;
  var body = root.querySelector(".qbody"), bar = root.querySelector(".bar i");

  function ask() {
    bar.style.width = (i / Q.length * 100) + "%";
    body.innerHTML = '<span class="step">Pergunta ' + (i + 1) + " de " + Q.length + "</span><h3>" + Q[i] +
      '</h3><div class="opts"><button class="opt" data-v="1">Sim</button><button class="opt" data-v="0">Não</button></div>';
    body.querySelectorAll(".opt").forEach(function (b) {
      b.addEventListener("click", function () { ans[i] = +b.getAttribute("data-v"); i++; i < Q.length ? ask() : done(); });
    });
  }

  function done() {
    bar.style.width = "100%";
    var n = ans.reduce(function (a, b) { return a + b; }, 0), t, d, hi = false;
    if (n === 0) { t = "Nenhum sinal de alerta agora"; d = "Que bom! Mesmo assim, a fisioterapia preventiva ajuda a manter força, equilíbrio e independência por mais tempo."; }
    else if (n <= 2) { t = "Há alguns sinais de atenção"; d = "Eles merecem uma avaliação. Quanto antes o equilíbrio e a força são trabalhados, maior a chance de evitar quedas e perda de autonomia."; }
    else { t = "Há vários sinais de alerta"; d = "Uma avaliação fisioterapêutica em casa é recomendada. Ela identifica a causa de cada dificuldade e define um plano seguro para a pessoa."; hi = true; }
    var msg = "Olá, Marcella! Fiz o teste no seu site sobre fisioterapia para idosos e marquei " + n + " de " + Q.length + " sinais de atenção:\n";
    Q.forEach(function (q, k) { msg += "• " + q + " " + (ans[k] ? "Sim" : "Não") + "\n"; });
    msg += "\nGostaria de agendar uma avaliação em casa.";
    var link = "https://wa.me/" + WA + "?text=" + encodeURIComponent(msg);
    body.innerHTML = '<div class="res"><span class="pill' + (hi ? " hi" : "") + '">' + n + " de " + Q.length + " sinais</span><h3>" + t + "</h3><p>" + d + "</p>" +
      '<a class="btn" href="' + link + '" target="_blank" rel="noopener">Enviar resultado para a Marcella</a>' +
      '<button class="again" type="button">Refazer o teste</button>' +
      "<small>Este teste não é um diagnóstico e não substitui a avaliação de um profissional de saúde. Nenhuma resposta é guardada: elas só vão para o WhatsApp se você enviar.</small></div>";
    body.querySelector(".again").addEventListener("click", function () { ans = []; i = 0; ask(); });
  }
  ask();
})();
