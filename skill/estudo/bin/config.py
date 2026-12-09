"""Configuração da skill /estudo (estudo-obsidian).

Lê ~/.config/estudo-obsidian/config.json (ou o caminho em $ESTUDO_CONFIG) e completa com os padrões.
O setup.sh cria o arquivo. Todos os scripts de bin/ usam carregar().
"""
import json, os, re, sys

PADRAO = {
    "vault": "",
    "vault_nome": "",
    "pasta_estudo": "Estudo",
    "pasta_revisoes": "Estudo/Revisões",
    "pasta_bases": "Estudo/Bases",
    "downloads": "~/Downloads",
    "hora_inicio": "",
    "metas": {"piso": 25, "previsivel": 55, "otimista": 85},
    "caixas_dias": [0, 3, 7, 16, 35, 90],
    "max_fila": 15,
    "idioma": "PT-BR",
}


def caminho_config():
    return os.path.expanduser(os.environ.get("ESTUDO_CONFIG", "~/.config/estudo-obsidian/config.json"))


def carregar():
    p = caminho_config()
    if not os.path.isfile(p):
        sys.exit(f"ERRO: configuração não encontrada em {p}. Rode o setup.sh do estudo-obsidian.")
    with open(p, encoding="utf-8") as f:
        dados = json.load(f)
    c = {**PADRAO, **dados, "metas": {**PADRAO["metas"], **dados.get("metas", {})}}
    c["vault"] = os.path.expanduser(c["vault"])
    c["downloads"] = os.path.expanduser(c["downloads"])
    if not os.path.isdir(c["vault"]):
        sys.exit(f"ERRO: o vault configurado não existe: {c['vault']}")
    c["dir_estudo"] = os.path.join(c["vault"], c["pasta_estudo"])
    c["dir_revisoes"] = os.path.join(c["vault"], c["pasta_revisoes"])
    if c["hora_inicio"] and not re.match(r"^([01][0-9]|2[0-3]):[0-5][0-9]$", c["hora_inicio"]):
        sys.exit(f"ERRO: hora_inicio precisa estar no formato HH:MM (está \"{c['hora_inicio']}\"). Rode o setup.sh --reconfigurar.")
    if len(c["caixas_dias"]) != 6:
        sys.exit("ERRO: caixas_dias precisa ter 6 números (caixas 1 a 6).")
    return c
