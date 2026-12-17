#!/usr/bin/env python3
"""Anotações da pessoa nas pastas dos assuntos, em JSON, para entrarem na revisão.

É anotação toda nota .md da pasta do assunto com `tipo: anotacao` ou sem `tipo` (menos o CLAUDE.md e as vazias).
Está pendente quando nunca foi lida numa revisão ou mudou depois de `revisada`. Desenhos do Excalidraw entram
com `desenho: true` e nunca são editados.

Uso: python3 anotacoes.py [--assunto NOME] [--todas]     lista as pendentes (ou todas)
     python3 anotacoes.py --marcar "Nome da nota"        grava `revisada` com a hora atual, sem mexer no texto
"""
import os, re, sys, json, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import config, notas


def listar(c, assunto=None, todas=False):
    saida = []
    for a in notas.assuntos(c):
        if assunto and notas.chave(a["nome"]) != notas.chave(assunto):
            continue
        with open(os.path.join(a["pasta"], a["nota"] + ".md"), encoding="utf-8") as f:
            central = f.read()
        for p in sorted(notas.notas_md(a["pasta"])):
            nome = os.path.basename(p)[:-3]
            cab, corpo = notas.ler(p)
            desenho = "excalidraw-plugin" in cab or "excalidraw-plugin" in corpo[:200]
            if nome == "CLAUDE" or not corpo.strip() or (not desenho and notas.prop(cab, "tipo") not in ("", "anotacao")):
                continue
            mudou = datetime.datetime.fromtimestamp(os.path.getmtime(p))
            try:
                lida = datetime.datetime.fromisoformat(notas.prop(cab, "revisada"))
            except ValueError:
                lida = None
            pendente = lida is None or mudou > lida + datetime.timedelta(minutes=1)
            ligada = re.search(rf"\[\[{re.escape(nome)}(\.md)?[\]|#]", central) is not None
            if todas or pendente:
                saida.append({"nota": nome, "assunto": a["nome"], "caminho": p, "desenho": desenho, "pendente": pendente,
                              "ligada": ligada, "mudou": mudou.isoformat(timespec="minutes")})
    return saida


def marcar(c, nome):
    achadas = [n for n in listar(c, todas=True) if n["nota"] == nome]
    if not achadas:
        return {"nota": nome, "ok": False, "erro": "anotação não encontrada"}
    if achadas[0]["desenho"]:
        return {"nota": nome, "ok": False, "erro": "desenho: não é editado"}
    p = achadas[0]["caminho"]
    cab, corpo = notas.ler(p)
    agora = datetime.datetime.now().isoformat(timespec="minutes")
    linha = f'revisada: "{agora}"'
    if re.search(r"^revisada:.*$", cab, re.M):
        cab = re.sub(r"^revisada:.*$", linha, cab, count=1, flags=re.M)
    else:
        cab = (cab + "\n" + linha).strip("\n")
    if not notas.prop(cab, "tipo"):
        cab = re.sub(r"^tipo:.*\n?", "", cab, flags=re.M)
        cab = "tipo: anotacao\n" + cab
    with open(p, "w", encoding="utf-8") as f:
        f.write(f"---\n{cab}\n---\n{corpo}")
    return {"nota": nome, "ok": True, "revisada": agora}


if __name__ == "__main__":
    c, args = config.carregar(), sys.argv[1:]
    valor = lambda op: args[args.index(op) + 1] if op in args else None
    saida = marcar(c, valor("--marcar")) if "--marcar" in args else listar(c, valor("--assunto"), "--todas" in args)
    print(json.dumps(saida, ensure_ascii=False))
