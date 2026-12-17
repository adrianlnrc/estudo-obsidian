#!/usr/bin/env python3
"""Fila de revisão do dia, em JSON.

Conceitos com `proxima` <= hoje em toda a pasta de estudo, ordenados por atraso e caixa, até `max_fila`.
Cada item traz a pergunta no nível da caixa, a explicação (a "Minha explicação" ou o resumo da nota)
e o último "onde travou". Traz também os assuntos, as metas PPO e as lições criadas hoje.

Uso: python3 fila.py [--data AAAA-MM-DD] [--tudo]   (--tudo ignora `max_fila`)
"""
import os, sys, json, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import config, notas


def pergunta(nome, caixa):
    if caixa <= 2:
        return f"Explique com as suas palavras: o que é {nome}?"
    if caixa <= 4:
        return f"Aplique: onde {nome} aparece num projeto seu, e como você usaria?"
    return f"Compare: em que {nome} se parece ou difere de algo que você já domina?"


def montar(c, hoje=None):
    hoje = hoje or datetime.date.today()
    itens, licoes = [], []
    for p in notas.notas_md(c["dir_estudo"], pular=[c["dir_revisoes"]]):
        cab, corpo = notas.ler(p)
        tipo = notas.prop(cab, "tipo")
        nome = os.path.basename(p)[:-3]
        if tipo == "licao" and notas.prop(cab, "data")[:10] == hoje.isoformat():
            arq = notas.prop(cab, "arquivo")
            if arq:
                licoes.append({"titulo": nome, "url": "file://" + os.path.join(os.path.dirname(p), arq)})
            continue
        if tipo != "conceito":
            continue
        try:
            px = datetime.date.fromisoformat(notas.prop(cab, "proxima")[:10])
        except ValueError:
            continue
        if px > hoje:
            continue
        cx = int(notas.prop(cab, "caixa", "1") or 1)
        minha = notas.sem_link(notas.secao(corpo, "Minha explicação"))
        if minha.startswith("(ainda não"):
            minha = ""
        topo = corpo.split("\n## ")[0]
        resumo = notas.sem_link(" ".join(
            l for l in topo.splitlines()
            if l.strip() and not l.strip().startswith(("Assunto:", "Ligado a:", "Lição:", "Origem:", "![[", "<!--"))))
        assunto = notas.sem_link(notas.prop(cab, "assunto")).replace(" (estudo)", "")
        itens.append({
            "conceito": nome, "assunto": assunto, "caixa": cx, "atraso": (hoje - px).days,
            "sanguessuga": notas.prop(cab, "sanguessuga") == "true",
            "brancos": int(notas.prop(cab, "brancos", "0") or 0),
            "pergunta": pergunta(nome, cx),
            "explicacao": (minha or resumo)[:320], "explicacao_tipo": "sua" if minha else "nota",
            "travou": notas.sem_link(notas.prop(cab, "travou"))[:240],
        })
    itens.sort(key=lambda i: (not i["sanguessuga"], -i["atraso"], i["caixa"]))
    fila = itens[: c["max_fila"]]
    return {
        "data": hoje.isoformat(), "hora_inicio": c["hora_inicio"], "metas": c["metas"],
        "total": len(itens), "minutos_revisao": round(sum(1 if i["caixa"] <= 2 else 2.5 for i in fila)),
        "itens": fila, "assuntos": [{"nome": a["nome"], "em_andamento": a["em_andamento"]} for a in notas.assuntos(c)],
        "licoes_hoje": licoes,
    }


if __name__ == "__main__":
    data = None
    if "--data" in sys.argv:
        data = datetime.date.fromisoformat(sys.argv[sys.argv.index("--data") + 1])
    c = config.carregar()
    if "--tudo" in sys.argv:
        c["max_fila"] = None
    print(json.dumps(montar(c, data), ensure_ascii=False))
