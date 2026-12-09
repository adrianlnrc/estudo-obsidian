#!/usr/bin/env python3
"""Gera a página do dia: <pasta_revisoes>/html/Hoje AAAA-MM-DD.html.

A página traz a fila de revisão, o cronômetro com as metas PPO, o link da lição do dia,
o despejo "o que eu entendi" com fala e o botão "Salvar resultado". Sai autocontida
(CSS e JS embutidos), no mesmo formato das lições.

Uso: python3 gerar_hoje.py [--data AAAA-MM-DD] [--forcar] [--abrir]
  --forcar  refaz a página mesmo que já exista (o progresso fica salvo no navegador)
  --abrir   abre no navegador padrão (macOS: open)
"""
import os, sys, json, shutil, datetime, subprocess
from pathlib import Path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import config, fila, inline_assets

SKILL = Path(__file__).resolve().parent.parent
DIAS = ["segunda-feira", "terça-feira", "quarta-feira", "quinta-feira", "sexta-feira", "sábado", "domingo"]
MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro", "outubro", "novembro", "dezembro"]


def gerar(c, data=None, forcar=False):
    data = data or datetime.date.today()
    pasta = Path(c["dir_revisoes"]) / "html"
    destino = pasta / f"Hoje {data.isoformat()}.html"
    if destino.exists() and not forcar:
        return destino, False
    (pasta / "assets").mkdir(parents=True, exist_ok=True)
    for nome in ("style.css", "revisao.css", "revisao.js", "quiz.js"):
        shutil.copyfile(SKILL / "assets" / nome, pasta / "assets" / nome)
    dados = fila.montar(c, data)
    dados["idioma"] = c["idioma"]
    texto = (SKILL / "templates" / "hoje.html").read_text(encoding="utf-8")
    longa = f"{DIAS[data.weekday()].capitalize()}, {data.day} de {MESES[data.month - 1]}"
    texto = (texto.replace("{{DATA_LONGA}}", longa)
                  .replace("{{DATA_CURTA}}", data.strftime("%d/%m"))
                  .replace("{{QUANDO}}", f"Na próxima tarefa diária ({c['hora_inicio'].replace(':', 'h')})" if c["hora_inicio"] else "Na próxima tarefa diária")
                  .replace("{{DADOS}}", json.dumps(dados, ensure_ascii=False).replace("<", "\\u003c")))
    destino.write_text(texto, encoding="utf-8")
    inline_assets.inline(destino)
    return destino, True


if __name__ == "__main__":
    a = sys.argv[1:]
    d = datetime.date.fromisoformat(a[a.index("--data") + 1]) if "--data" in a else None
    caminho, novo = gerar(config.carregar(), d, forcar="--forcar" in a)
    print(json.dumps({"pagina": str(caminho), "nova": novo}, ensure_ascii=False))
    if "--abrir" in a and sys.platform == "darwin":
        subprocess.run(["open", str(caminho)], check=False)
