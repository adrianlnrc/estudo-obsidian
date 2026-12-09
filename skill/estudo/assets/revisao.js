// Página do dia da skill /estudo: revisão espaçada, tempo com metas PPO, despejo falado e "Salvar resultado".
// Lê os dados de <script id="dados" type="application/json">. Guarda o progresso no navegador (localStorage)
// até você salvar; o resultado sai como estudo-resultado-AAAA-MM-DD.json na pasta Downloads.
(() => {
  const D = JSON.parse(document.getElementById("dados").textContent);
  const $ = (id) => document.getElementById(id);
  const el = (tag, cls, txt) => { const e = document.createElement(tag); if (cls) e.className = cls; if (txt != null) e.textContent = txt; return e; };
  const pad = (n) => String(n).padStart(2, "0");
  const CHAVE = "estudo-hoje-" + D.data;
  const ler = () => { try { return JSON.parse(localStorage.getItem(CHAVE)) || {}; } catch (e) { return {}; } };
  const S = Object.assign({ idx: 0, etapa: "responder", conf: 0, notas: [], resposta: "", timer: { acum: 0, inicio: null }, assunto: "", despejo: "" }, ler());
  const guardar = () => { try { localStorage.setItem(CHAVE, JSON.stringify(S)); } catch (e) {} };
  const M = D.metas, itens = D.itens || [];
  const NOMES = { piso: "Piso", previsivel: "Previsível", otimista: "Otimista" };

  $("subtitulo").textContent = itens.length
    ? `${itens.length} fichas para revisar (~${D.minutos_revisao} min) · metas de ${M.piso}, ${M.previsivel} e ${M.otimista} min`
    : `Nenhuma ficha vencida hoje · metas de ${M.piso}, ${M.previsivel} e ${M.otimista} min`;

  /* ---------- tempo com metas PPO ---------- */
  const ms = () => S.timer.acum + (S.timer.inicio ? Date.now() - S.timer.inicio : 0);
  const minutos = () => Math.round(ms() / 60000);
  const meta = (m) => (m >= M.otimista ? "otimista" : m >= M.previsivel ? "previsivel" : m >= M.piso ? "piso" : "abaixo");
  const teto = M.otimista * 1.12;
  [["piso", M.piso], ["previsivel", M.previsivel], ["otimista", M.otimista]].forEach(([k, v]) => {
    const mk = el("div", "marca"); mk.dataset.meta = k; mk.style.left = (v / teto * 100) + "%";
    mk.append(el("span", null, `${NOMES[k]} · ${v}`)); $("ppo").append(mk);
  });
  function tempo() {
    const s = Math.floor(ms() / 1000), h = Math.floor(s / 3600), m = Math.floor((s % 3600) / 60);
    $("relogio").textContent = (h ? h + ":" + pad(m) : pad(m)) + ":" + pad(s % 60);
    $("tocar").textContent = S.timer.inicio ? "Pausar" : (S.timer.acum ? "Continuar" : "Começar");
    const mm = ms() / 60000;
    $("ppoCheio").style.width = Math.min(100, mm / teto * 100) + "%";
    document.querySelectorAll("#ppo .marca").forEach((mk) => mk.classList.toggle("ok", mm >= M[mk.dataset.meta]));
    const at = meta(mm);
    $("metaTxt").textContent = at === "abaixo" ? `· faltam ${Math.ceil(M.piso - mm)} min para o Piso` : `· meta atingida: ${NOMES[at]}`;
    if (document.activeElement !== $("minutos")) $("minutos").value = Math.round(mm) || "";
    resumoSalvar();
  }
  $("tocar").addEventListener("click", () => { if (S.timer.inicio) { S.timer.acum = ms(); S.timer.inicio = null; } else S.timer.inicio = Date.now(); guardar(); tempo(); });
  $("zerar").addEventListener("click", () => { S.timer = { acum: 0, inicio: null }; guardar(); tempo(); });
  $("minutos").addEventListener("input", () => { const v = Math.max(0, +$("minutos").value || 0); S.timer = { acum: v * 60000, inicio: null }; guardar(); tempo(); });
  setInterval(() => { if (S.timer.inicio) tempo(); }, 1000);

  /* ---------- revisão ---------- */
  const ROT = { lembrei: "Lembrei", esforco: "Com esforço", branco: "Branco" };
  function revisao() {
    const tr = $("trilha"); tr.textContent = "";
    itens.forEach((it, i) => { const s = el("span"); const n = S.notas[i]; if (n) s.className = n.nota; else if (i === S.idx) s.className = "atual"; tr.append(s); });
    tr.setAttribute("aria-label", `${S.notas.length} de ${itens.length} fichas revisadas`);
    const resto = (D.total || 0) - itens.length;
    $("revDica").textContent = itens.length
      ? "Responda de memória antes de virar a ficha." + (resto > 0 ? ` Mais ${resto} vencidas ficam para os próximos dias.` : "")
      : "Nada vencido hoje. Aproveite para uma lição nova no /estudo.";
    const fim = S.idx >= itens.length;
    $("revisando").hidden = fim || !itens.length; $("revFim").hidden = !fim || !itens.length;
    if (fim) {
      const c = (t) => S.notas.filter((n) => n.nota === t).length;
      const box = $("revResumo"); box.textContent = "";
      [["lembrei", "lembrei"], ["esforco", "com esforço"], ["branco", "branco"]].forEach(([k, l]) => { const d = el("div"); d.append(el("b", null, String(c(k))), el("span", null, l)); box.append(d); });
      const certos = S.notas.filter((n) => n.nota === "branco" && n.conf === 3).length;
      $("revFimTxt").textContent = (certos ? `${certos} ${certos === 1 ? "erro" : "erros"} com "Certeza": são os que mais fixam quando corrigidos. ` : "") + "Agora: lição nova no /estudo, ou registre abaixo o que entendeu.";
      return;
    }
    const f = itens[S.idx];
    $("fTopo").textContent = `${f.assunto} · caixa ${f.caixa}` + (f.sanguessuga ? " · sanguessuga" : "");
    $("fAtraso").textContent = f.atraso ? `${f.atraso} ${f.atraso === 1 ? "dia" : "dias"} de atraso` : "vence hoje";
    $("fNome").textContent = f.conceito;
    $("fPergunta").textContent = f.pergunta;
    const nota = S.etapa === "nota";
    $("verso").hidden = !nota; $("passoResposta").hidden = nota; $("passoNota").hidden = !nota;
    $("vRotulo").textContent = f.explicacao_tipo === "sua" ? "Sua explicação guardada" : "O que a nota diz";
    $("vExpl").textContent = f.explicacao || "(a nota ainda não tem explicação)";
    $("vTravou").textContent = f.travou || "Ainda não testado.";
    $("vResp").textContent = S.resposta.trim() || "(não escreveu; vale o que respondeu em voz alta)";
    if ($("resposta").value !== S.resposta) $("resposta").value = S.resposta;
  }
  $("resposta").addEventListener("input", () => { S.resposta = $("resposta").value; guardar(); });
  document.querySelectorAll("[data-conf]").forEach((b) => b.addEventListener("click", () => { S.conf = +b.dataset.conf; S.etapa = "nota"; guardar(); revisao(); }));
  document.querySelectorAll("[data-nota]").forEach((b) => b.addEventListener("click", () => {
    const f = itens[S.idx]; if (!f) return;
    const nota = b.dataset.nota;
    S.notas[S.idx] = { conceito: f.conceito, assunto: f.assunto, caixa: f.caixa, nota, conf: S.conf, resposta: S.resposta.trim() };
    const vai = nota === "lembrei" ? `sobe para a caixa ${Math.min(6, f.caixa + 1)}` : nota === "branco" ? `volta para a caixa ${f.caixa >= 4 ? 2 : 1}` : `fica na caixa ${f.caixa}`;
    $("recado").textContent = `${f.conceito}: ${ROT[nota].toLowerCase()}, ${vai}.` +
      (nota === "branco" && S.conf === 3 ? " Você estava certo de que sabia: esse erro fixa mais quando corrigido." : nota === "lembrei" && S.conf === 1 ? " Chutou e acertou: sabe mais do que imagina." : "");
    if (!S.assunto) S.assunto = f.assunto;
    S.idx++; S.etapa = "responder"; S.conf = 0; S.resposta = "";
    guardar(); revisao(); chips(); resumoSalvar();
  }));

  /* ---------- lição do dia ---------- */
  const li = $("licoes");
  if ((D.licoes_hoje || []).length) {
    const ul = el("ul");
    D.licoes_hoje.forEach((l) => { const a = el("a", null, l.titulo); if (/^file:\/\//.test(l.url)) a.href = encodeURI(l.url); const it = el("li"); it.append(a); ul.append(it); });
    li.append(ul);
  } else {
    li.append(el("p", "callout", "Ainda não há lição hoje. Rode /estudo no Claude: depois da lição, esta página é refeita com o link (recarregue a aba)."));
  }
  const andamento = (D.assuntos || []).filter((a) => a.em_andamento);
  if (andamento.length) {
    li.append(el("p", "dica", "Para retomar:"));
    const ul = el("ul"); andamento.forEach((a) => { const it = el("li"); it.append(el("b", null, a.nome + ": "), document.createTextNode(a.em_andamento)); ul.append(it); }); li.append(ul);
  }

  /* ---------- o que eu entendi ---------- */
  function chips() {
    const box = $("chips"); box.textContent = "";
    const nomes = (D.assuntos || []).map((a) => a.nome);
    if (S.assunto && !nomes.includes(S.assunto)) nomes.unshift(S.assunto);
    if (!S.assunto) {
      const conta = {}; itens.forEach((i) => { conta[i.assunto] = (conta[i.assunto] || 0) + 1; });
      const daFila = Object.keys(conta).sort((a, b) => conta[b] - conta[a])[0];
      const retomar = (D.assuntos || []).find((a) => a.em_andamento);
      S.assunto = daFila || (retomar && retomar.nome) || nomes[0] || "";
    }
    nomes.forEach((n) => { const b = el("button", null, n); b.type = "button"; b.setAttribute("aria-pressed", String(n === S.assunto)); b.addEventListener("click", () => { S.assunto = n; guardar(); chips(); resumoSalvar(); }); box.append(b); });
  }
  $("despejo").value = S.despejo;
  const palavras = () => (S.despejo.trim() ? S.despejo.trim().split(/\s+/).length : 0);
  $("despejo").addEventListener("input", () => { S.despejo = $("despejo").value; guardar(); $("palavras").textContent = palavras() + (palavras() === 1 ? " palavra" : " palavras"); resumoSalvar(); });
  $("palavras").textContent = palavras() + (palavras() === 1 ? " palavra" : " palavras");

  /* ---------- fala (segure para falar) ---------- */
  const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
  const AVISO = "Ditado do navegador indisponível aqui. Use o ditado do macOS: com o cursor no campo, aperte a tecla de microfone (🎤) ou Fn duas vezes.";
  document.querySelectorAll(".falar").forEach((bt) => {
    const alvo = $(bt.dataset.alvo), vivo = document.querySelector(`[data-ao-vivo="${bt.dataset.alvo}"]`);
    const semFala = () => { bt.hidden = true; const p = el("p", "dica", AVISO); bt.after(p); };
    if (!SR) { semFala(); return; }
    let rec = null, segurando = false;
    const titulo = bt.querySelector(".t"), padrao = titulo.textContent;
    const comecar = () => {
      if (segurando) return; segurando = true;
      rec = new SR(); rec.lang = (D.idioma || "pt-BR").replace(/^PT-BR$/i, "pt-BR"); rec.continuous = true; rec.interimResults = true;
      rec.onresult = (ev) => {
        let parcial = "";
        for (let i = ev.resultIndex; i < ev.results.length; i++) {
          const t = ev.results[i][0].transcript;
          if (ev.results[i].isFinal) { alvo.value = (alvo.value && !/\s$/.test(alvo.value) ? alvo.value + " " : alvo.value) + t.trim(); alvo.dispatchEvent(new Event("input")); }
          else parcial += t;
        }
        vivo.textContent = parcial;
      };
      rec.onerror = (ev) => { if (ev.error === "not-allowed" || ev.error === "service-not-allowed") semFala(); };
      rec.onend = () => { segurando = false; bt.classList.remove("ouvindo"); titulo.textContent = padrao; vivo.textContent = ""; };
      try { rec.start(); bt.classList.add("ouvindo"); titulo.textContent = "Ouvindo… solte para parar"; } catch (e) { segurando = false; }
    };
    const parar = () => { if (rec && segurando) { try { rec.stop(); } catch (e) {} } };
    bt.addEventListener("pointerdown", (e) => { e.preventDefault(); comecar(); });
    ["pointerup", "pointerleave", "pointercancel"].forEach((t) => bt.addEventListener(t, parar));
    bt.addEventListener("keydown", (e) => { if ((e.key === " " || e.key === "Enter") && !e.repeat) { e.preventDefault(); comecar(); } });
    bt.addEventListener("keyup", (e) => { if (e.key === " " || e.key === "Enter") { e.preventDefault(); parar(); } });
  });

  /* ---------- salvar resultado ---------- */
  function resumoSalvar() {
    const m = minutos(), at = meta(m);
    $("salvarResumo").textContent = `${S.notas.length} de ${itens.length} fichas · ${m} min (${at === "abaixo" ? "abaixo do Piso" : NOMES[at]}) · ${S.assunto || "sem assunto"} · ${palavras()} palavras`;
  }
  $("salvar").addEventListener("click", () => {
    if (S.timer.inicio) { S.timer.acum = ms(); S.timer.inicio = null; guardar(); tempo(); }
    const m = minutos();
    if (!S.notas.length && !S.despejo.trim() && !m) { $("salvarRecado").textContent = "Nada para salvar ainda: revise uma ficha, marque o tempo ou escreva o que entendeu."; return; }
    const agora = new Date();
    const r = {
      formato: "estudo-obsidian/resultado@1", data: D.data,
      salvo_em: `${agora.getFullYear()}-${pad(agora.getMonth() + 1)}-${pad(agora.getDate())}T${pad(agora.getHours())}:${pad(agora.getMinutes())}`,
      minutos: m, meta: meta(m), assunto: S.assunto, despejo: S.despejo.trim(),
      revisoes: S.notas.filter(Boolean),
    };
    const url = URL.createObjectURL(new Blob([JSON.stringify(r, null, 2)], { type: "application/json" }));
    const a = el("a"); a.href = url; a.download = `estudo-resultado-${D.data}.json`; document.body.append(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 2000);
    $("salvarRecado").textContent = "Salvo na pasta Downloads. Ele vai para o Obsidian na próxima tarefa ou no próximo /estudo.";
  });

  chips(); revisao(); tempo();
})();
