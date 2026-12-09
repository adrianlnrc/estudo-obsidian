#!/usr/bin/env python3
"""Aplica notas de revisão nas notas de conceito, seguindo o protocolo de Leitner da skill.

Cada nota: {"conceito", "nota" (lembrei|esforco|branco), "conf" (1-3, opcional), "data" (AAAA-MM-DD),
"resposta" (opcional, o que a pessoa respondeu), "origem" (opcional, ex.: "página do dia")}.

Regras: lembrei sobe uma caixa (máx. 6); esforço mantém; branco volta à caixa 1, ou à 2 se estava na 4 ou acima,
e soma 1 em `brancos`; com 3 brancos o conceito vira `sanguessuga: true`. `proxima` = data + intervalo da caixa.
Edita só o cabeçalho e põe uma linha no topo de "## Onde travou".

Uso: python3 aplicar_revisao.py [--dry-run] < notas.json   (imprime o resultado de cada item em JSON)
"""
import os, re, sys, json, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import config, notas

ROTULO = {"lembrei": "OK", "esforco": "esforço", "branco": "branco"}


def _set(cab, k, v):
    linha = f"{k}: {v}"
    if re.search(rf"^{k}:.*$", cab, re.M):
        return re.sub(rf"^{k}:.*$", lambda _: linha, cab, count=1, flags=re.M)
    return cab + "\n" + linha


def aplicar(c, r, gravar=True):
    nota = r.get("nota")
    if nota not in ROTULO:
        return {"conceito": r.get("conceito"), "ok": False, "erro": f"nota inválida: {nota}"}
    p = notas.achar_conceito(c, r.get("conceito", ""))
    if not p:
        return {"conceito": r.get("conceito"), "ok": False, "erro": "conceito não encontrado"}
    cab, corpo = notas.ler(p)
    caixa = int(notas.prop(cab, "caixa", "1") or 1)
    brancos = int(notas.prop(cab, "brancos", "0") or 0)
    conf = int(r.get("conf") or 0)
    data = r.get("data") or datetime.date.today().isoformat()
    de = caixa
    if nota == "lembrei":
        caixa = min(6, caixa + 1)
    elif nota == "branco":
        caixa = 2 if caixa >= 4 else 1
        brancos += 1
    prox = (datetime.date.fromisoformat(data) + datetime.timedelta(days=c["caixas_dias"][caixa - 1])).isoformat()
    partes = [ROTULO[nota] + (f" (conf {conf})" if conf else "")]
    partes.append("autoavaliação" + (f" na {r['origem']}" if r.get("origem") else ""))
    if nota == "branco" and conf == 3:
        partes.append("errou com certeza alta")
    resp = re.sub(r"\s+", " ", (r.get("resposta") or "")).strip()
    if resp:
        partes.append('respondeu: "' + (resp[:160] + "…" if len(resp) > 160 else resp) + '"')
    texto = ", ".join(partes)
    travou = "" if nota == "lembrei" else f"{data}: {texto}"
    cab = _set(cab, "caixa", caixa)
    cab = _set(cab, "ultima", f'"{data}"')
    cab = _set(cab, "proxima", f'"{prox}"')
    cab = _set(cab, "travou", json.dumps(travou[:240], ensure_ascii=False))
    cab = _set(cab, "brancos", brancos)
    if brancos >= 3:
        cab = _set(cab, "sanguessuga", "true")
    linha = f"- {data}: {texto}"
    if re.search(r"^## Onde travou\n", corpo, re.M):
        corpo = re.sub(r"(^## Onde travou\n)", lambda m: m.group(1) + linha + "\n", corpo, count=1, flags=re.M)
    else:
        corpo = corpo.rstrip() + "\n\n## Onde travou\n" + linha + "\n"
    if gravar:
        with open(p, "w", encoding="utf-8") as f:
            f.write(f"---\n{cab}\n---\n{corpo}")
    return {"conceito": r["conceito"], "ok": True, "caminho": os.path.relpath(p, c["vault"]),
            "caixa_de": de, "caixa_para": caixa, "proxima": prox, "sanguessuga": brancos >= 3}


if __name__ == "__main__":
    c = config.carregar()
    lista = json.load(sys.stdin)
    print(json.dumps([aplicar(c, r, gravar="--dry-run" not in sys.argv) for r in lista], ensure_ascii=False))
