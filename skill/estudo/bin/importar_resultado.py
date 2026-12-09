#!/usr/bin/env python3
"""Importa para o vault os resultados salvos pela página do dia.

Procura estudo-resultado-*.json na pasta Downloads (ou nos caminhos dados). Por data, vale o arquivo
salvo por último. Para cada data:
  1. aplica as notas de revisão nos conceitos (aplicar_revisao);
  2. cria o registro de revisão `Revisão AAAA-MM-DD.md` (tipo revisao) em <pasta_revisoes>;
  3. cria a nota de sessão `Sessão AAAA-MM-DD <Assunto>.md` (tipo sessao) na pasta do assunto;
  4. move os JSON daquela data para <pasta_revisoes>/dados/.
Nunca sobrescreve uma nota: se o nome existir, usa -2, -3...
Uma data já importada (registro de revisão existente com o mesmo `importado_de`) é pulada.

Uso: python3 importar_resultado.py [--dry-run] [arquivo.json ...]   (imprime um resumo em JSON)
"""
import os, re, sys, json, glob, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import config, notas, aplicar_revisao

NOMES_META = {"piso": "Piso", "previsivel": "Previsível", "otimista": "Otimista", "abaixo": "abaixo do Piso"}
ROT = {"lembrei": "lembrei", "esforco": "com esforço", "branco": "branco"}


def _yaml(v):
    return json.dumps(v, ensure_ascii=False)


def primeira_frase(t, n=140):
    t = re.sub(r"\s+", " ", t or "").strip()
    m = re.match(r"(.+?[.!?])(\s|$)", t)
    f = m.group(1) if m else t
    return f if len(f) <= n else f[: n - 1].rstrip() + "…"


def ja_importado(c, assinatura):
    if not os.path.isdir(c["dir_revisoes"]):
        return False
    for f in os.listdir(c["dir_revisoes"]):
        if f.endswith(".md") and notas.prop(notas.ler(os.path.join(c["dir_revisoes"], f))[0], "importado_de") == assinatura:
            return True
    return False


def importar_um(c, r, assinatura, gravar=True):
    data = r["data"]
    resultados = []
    for n in r.get("revisoes", []):
        res = aplicar_revisao.aplicar(c, {**n, "data": data, "origem": "página do dia"}, gravar=gravar)
        resultados.append({**n, **res})
    ok = [x for x in resultados if x.get("ok")]
    horas = round((r.get("minutos") or 0) / 60, 2)
    meta = r.get("meta") or "abaixo"
    assunto = notas.achar_assunto(c, r.get("assunto") or "")
    os.makedirs(c["dir_revisoes"], exist_ok=True)

    # registro de revisão
    def celula(t):
        return re.sub(r"[|\n]", " ", t or "")[:200]
    linhas = ["| [[%s]] | %s | %s | %s→%s | %s |" % (x["conceito"], ROT[x["nota"]], x.get("conf") or "–", x["caixa_de"], x["caixa_para"], celula(x.get("resposta"))) for x in ok]
    lista_conceitos = ["[[%s]]" % x["conceito"] for x in ok]
    erros = [x for x in resultados if not x.get("ok")]
    certos = [x for x in ok if x["nota"] == "branco" and x.get("conf") == 3]
    atacar = [x for x in ok if x["nota"] != "lembrei"]
    sangue = [x for x in ok if x.get("sanguessuga")]
    corpo = [f"# Revisão {data}", "",
             f"{len(ok)} fichas · {sum(x['nota']=='lembrei' for x in ok)} lembrei, {sum(x['nota']=='esforco' for x in ok)} com esforço, {sum(x['nota']=='branco' for x in ok)} branco · {r.get('minutos') or 0} min ({NOMES_META.get(meta, meta)}).", "",
             "## O que aconteceu", "", "| Conceito | Nota | Confiança | Caixa | Resposta |", "|---|---|---|---|---|", *linhas, ""]
    if certos:
        corpo += ["## Calibração", "", "Errou com certeza alta (os erros que mais fixam quando corrigidos): " + ", ".join(f"[[{x['conceito']}]]" for x in certos) + ".", ""]
    corpo += ["## Implicações", ""]
    corpo += [f"- Atacar no próximo recall: " + ", ".join(f"[[{x['conceito']}]]" for x in atacar) + "." if atacar else "- Tudo lembrado: nada novo a atacar."]
    if sangue:
        corpo += ["- Sanguessuga (reensinar por outra abordagem no próximo /estudo do assunto): " + ", ".join(f"[[{x['conceito']}]]" for x in sangue) + "."]
    if erros:
        corpo += ["- Não aplicado: " + "; ".join(f"{x.get('conceito')} ({x.get('erro')})" for x in erros) + "."]
    cab = ["tipo: revisao", f"data: \"{data}\"", "conceitos: " + _yaml(lista_conceitos),
           f"meta: {meta}", f"horas: {horas}", f"importado_de: {_yaml(assinatura)}"]
    reg = notas.livre(os.path.join(c["dir_revisoes"], f"Revisão {data}.md"))

    # nota de sessão
    pasta_sessao = assunto["pasta"] if assunto else c["dir_revisoes"]
    nome_assunto = assunto["nome"] if assunto else (r.get("assunto") or "Revisão")
    ses = notas.livre(os.path.join(pasta_sessao, f"Sessão {data} {nome_assunto}.md"))
    despejo = (r.get("despejo") or "").strip()
    cab_s = ["tipo: sessao", f"assunto: {_yaml('[[' + assunto['nota'] + ']]') if assunto else ''}", "projeto:",
             f"horas: {horas}", f"data: \"{data}\"", f"meta: {meta}", f"resumo: {_yaml(primeira_frase(despejo))}",
             f"revisao: {_yaml('[[' + os.path.basename(reg)[:-3] + ']]')}"]
    corpo_s = ["Registrada na página do dia.", "", "## O que entendi", despejo or "(sem despejo)", "", "## Revisão",
               *([f"- [[{x['conceito']}]]: caixa {x['caixa_de']}→{x['caixa_para']} (conf {x.get('conf') or '–'}, {ROT[x['nota']]})" for x in ok] or ["- (sem revisão nesta sessão)"])]
    if gravar:
        with open(reg, "w", encoding="utf-8") as f:
            f.write("---\n" + "\n".join(cab) + "\n---\n" + "\n".join(corpo) + "\n")
        with open(ses, "w", encoding="utf-8") as f:
            f.write("---\n" + "\n".join(cab_s) + "\n---\n" + "\n".join(corpo_s) + "\n")
    return {"data": data, "aplicadas": len(ok), "nao_aplicadas": len(erros), "meta": meta, "minutos": r.get("minutos") or 0,
            "registro": os.path.relpath(reg, c["vault"]), "sessao": os.path.relpath(ses, c["vault"])}


def main(args):
    c = config.carregar()
    gravar = "--dry-run" not in args
    arquivos = [a for a in args if a.endswith(".json")] or glob.glob(os.path.join(c["downloads"], "estudo-resultado-*.json"))
    por_data = {}
    for a in arquivos:
        try:
            with open(a, encoding="utf-8") as f:
                r = json.load(f)
        except (OSError, json.JSONDecodeError) as e:
            print(json.dumps({"arquivo": a, "erro": str(e)}, ensure_ascii=False), file=sys.stderr)
            continue
        if not str(r.get("formato", "")).startswith("estudo-obsidian/resultado") or not re.match(r"^\d{4}-\d{2}-\d{2}$", str(r.get("data", ""))):
            continue
        por_data.setdefault(r["data"], []).append((r.get("salvo_em", ""), os.path.getmtime(a), a, r))
    saida = []
    for data, lista in sorted(por_data.items()):
        lista.sort(key=lambda x: (x[0], x[1]))
        _, _, arq, r = lista[-1]
        assinatura = f"{data} {r.get('salvo_em', '')}"
        if ja_importado(c, assinatura):
            saida.append({"data": data, "pulado": "já importado"})
        else:
            saida.append(importar_um(c, r, assinatura, gravar))
        if gravar:
            destino = os.path.join(c["dir_revisoes"], "dados")
            os.makedirs(destino, exist_ok=True)
            for _, _, a, _ in lista:
                shutil.move(a, notas.livre(os.path.join(destino, os.path.basename(a))))
    print(json.dumps(saida, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1:])
