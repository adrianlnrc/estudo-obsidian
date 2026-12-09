#!/usr/bin/env bash
# Instala a skill /estudo (estudo-obsidian) para o Claude Code e prepara o seu vault do Obsidian.
# Pode rodar de novo quando quiser: nunca sobrescreve notas nem Bases que já existem.
#
# Uso:
#   ./setup.sh                 instala (copia a skill) e pergunta o que faltar
#   ./setup.sh --link          instala como link para este repositório (para quem vai editar a skill)
#   ./setup.sh --vault "<pasta do vault>" --hora HH:MM
#   ./setup.sh --reconfigurar  pergunta a configuração de novo
set -euo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILL_ORIGEM="$REPO/skill/estudo"
SKILL_DESTINO="$HOME/.claude/skills/estudo"
CONFIG_DIR="$HOME/.config/estudo-obsidian"
CONFIG="$CONFIG_DIR/config.json"
LINK=0; RECONF=0; VAULT_ARG=""; HORA_ARG=""
while [[ $# -gt 0 ]]; do
  case "$1" in
    --link) LINK=1 ;;
    --reconfigurar) RECONF=1 ;;
    --vault) VAULT_ARG="${2:-}"; shift ;;
    --hora) HORA_ARG="${2:-}"; shift ;;
    -h|--help) sed -n '2,10p' "$0"; exit 0 ;;
    *) echo "Opção desconhecida: $1"; exit 1 ;;
  esac
  shift
done

ok()   { printf "  \033[32m✓\033[0m %s\n" "$1"; }
aviso(){ printf "  \033[33m!\033[0m %s\n" "$1"; }
erro() { printf "  \033[31m✗\033[0m %s\n" "$1"; exit 1; }
opcional(){ read -r -p "$2" "$1" || true; }                                   # vazio = usa o padrão
obrigatorio(){ read -r -p "$2" "$1" || erro "Faltou responder: ${2## }"; }      # sem resposta = para com erro

echo "1/5 Requisitos"
command -v python3 >/dev/null || erro "Python 3 não encontrado. Instale em https://www.python.org/downloads/"
python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)' || erro "Precisa de Python 3.9 ou mais novo."
ok "Python $(python3 -c 'import platform; print(platform.python_version())')"
if command -v claude >/dev/null || [[ -d "/Applications/Claude.app" ]]; then ok "Claude Code / app do Claude"; else aviso "Claude Code não encontrado: veja https://docs.claude.com/en/docs/claude-code"; fi
if [[ -d "/Applications/Obsidian.app" ]] || command -v obsidian >/dev/null; then ok "Obsidian"; else aviso "Obsidian não encontrado: baixe em https://obsidian.md"; fi
aviso "Ligue a CLI do Obsidian em Configurações › Geral › Avançado (a skill funciona sem, mas com ela os links se atualizam ao mover notas)."

echo "2/5 Configuração ($CONFIG)"
if [[ -f "$CONFIG" && $RECONF -eq 0 && -z "$VAULT_ARG" && -z "$HORA_ARG" ]]; then
  ok "Já existe; mantida. Use --reconfigurar para mudar."
else
  VAULT="$VAULT_ARG"
  while [[ -z "$VAULT" || ! -d "${VAULT/#\~/$HOME}" ]]; do
    [[ -n "$VAULT" ]] && aviso "Pasta não encontrada: $VAULT"
    obrigatorio VAULT "  Caminho da pasta do seu vault do Obsidian: "
  done
  VAULT="${VAULT/#\~/$HOME}"
  opcional NOME "  Nome do vault [$(basename "$VAULT")]: "; NOME="${NOME:-$(basename "$VAULT")}"
  opcional PASTA "  Pasta dos assuntos de estudo [Estudo]: "; PASTA="${PASTA:-Estudo}"
  opcional BASES "  Pasta das Bases do Obsidian [$PASTA/Bases]: "; BASES="${BASES:-$PASTA/Bases}"
  echo "  Em que horário você estuda? É quando a página do dia fica pronta e chega o aviso."
  echo "  Escolha pela sua rotina (ex.: 06:30, 12:15, 21:00). Dá para mudar depois com --reconfigurar."
  HORA="$HORA_ARG"
  until [[ "$HORA" =~ ^([01][0-9]|2[0-3]):[0-5][0-9]$ ]]; do
    [[ -n "$HORA" ]] && aviso "Use o formato HH:MM, de 00:00 a 23:59."
    obrigatorio HORA "  Horário de estudo (HH:MM): "
  done
  read -r -p "  Metas em minutos Piso Previsível Otimista [25 55 85]: " P V O || true; P="${P:-25}"; V="${V:-55}"; O="${O:-85}"
  mkdir -p "$CONFIG_DIR"
  VAULT="$VAULT" NOME="$NOME" PASTA="$PASTA" BASES="$BASES" HORA="$HORA" P="$P" V="$V" O="$O" CONFIG="$CONFIG" python3 - <<'PY'
import json, os
e = os.environ
c = {"vault": e["VAULT"], "vault_nome": e["NOME"], "pasta_estudo": e["PASTA"], "pasta_revisoes": e["PASTA"] + "/Revisões",
     "pasta_bases": e["BASES"], "downloads": "~/Downloads", "hora_inicio": e["HORA"],
     "metas": {"piso": int(e["P"]), "previsivel": int(e["V"]), "otimista": int(e["O"])},
     "caixas_dias": [0, 3, 7, 16, 35, 90], "max_fila": 15, "idioma": "PT-BR"}
json.dump(c, open(e["CONFIG"], "w", encoding="utf-8"), ensure_ascii=False, indent=2)
PY
  ok "Configuração gravada"
fi
eval "$(CONFIG="$CONFIG" python3 - <<'PY'
import json, os, shlex
c = json.load(open(os.environ["CONFIG"], encoding="utf-8"))
v = os.path.expanduser(c["vault"])
for k, val in [("VAULT", v), ("PASTA_ESTUDO", c.get("pasta_estudo", "Estudo")), ("PASTA_REVISOES", c.get("pasta_revisoes", "Estudo/Revisões")),
               ("PASTA_BASES", c.get("pasta_bases", "Estudo/Bases")), ("HORA", c.get("hora_inicio", ""))]:
    print(f"{k}={shlex.quote(val)}")
PY
)"
[[ -d "$VAULT" ]] || erro "O vault da configuração não existe: $VAULT"

echo "3/5 Skill em $SKILL_DESTINO"
mkdir -p "$HOME/.claude/skills"
if [[ -L "$SKILL_DESTINO" && "$(readlink "$SKILL_DESTINO")" == "$SKILL_ORIGEM" ]]; then
  ok "Já é um link para este repositório"
else
  if [[ -d "$SKILL_DESTINO" && ! -L "$SKILL_DESTINO" && -f "$SKILL_DESTINO/bin/gerar_hoje.py" ]]; then
    rm -rf "$SKILL_DESTINO"   # cópia anterior desta mesma skill: só atualiza
  elif [[ -e "$SKILL_DESTINO" || -L "$SKILL_DESTINO" ]]; then
    BACKUP="$HOME/.claude/skills-backup/estudo-$(date +%Y%m%d-%H%M%S)"   # fora de skills/, para não carregar duas skills "estudo"
    mkdir -p "$HOME/.claude/skills-backup"; mv "$SKILL_DESTINO" "$BACKUP"; aviso "A skill anterior foi guardada em $BACKUP"
  fi
  if [[ $LINK -eq 1 ]]; then ln -s "$SKILL_ORIGEM" "$SKILL_DESTINO"; ok "Instalada como link (edições no repositório valem na hora)"
  else cp -R "$SKILL_ORIGEM" "$SKILL_DESTINO"; ok "Instalada (cópia). Para atualizar: git pull e ./setup.sh de novo"; fi
fi

echo "4/5 Vault: $VAULT"
mkdir -p "$VAULT/$PASTA_ESTUDO" "$VAULT/$PASTA_REVISOES/html" "$VAULT/$PASTA_BASES"
ok "Pastas $PASTA_ESTUDO/ e $PASTA_REVISOES/"
for b in "$REPO"/vault/Bases/*.base; do
  alvo="$VAULT/$PASTA_BASES/$(basename "$b")"
  if [[ -e "$alvo" ]]; then ok "Base $(basename "$b") já existe; mantida"; else cp "$b" "$alvo"; ok "Base $(basename "$b") criada"; fi
done
CL="$VAULT/CLAUDE.md"
if [[ -f "$CL" ]] && grep -q "estudo-obsidian: início" "$CL"; then
  ok "CLAUDE.md do vault já tem a seção do estudo"
else
  { [[ -f "$CL" ]] && echo; sed -e "s#{{PASTA_ESTUDO}}#$PASTA_ESTUDO#g" -e "s#{{PASTA_REVISOES}}#$PASTA_REVISOES#g" -e "s#{{PASTA_BASES}}#$PASTA_BASES#g" "$REPO/vault/CLAUDE-estudo.md"; } >> "$CL"
  ok "Seção do estudo acrescentada ao CLAUDE.md do vault (nada foi apagado)"
fi

echo "5/5 Tarefa diária"
ok "Crie no app do Claude uma tarefa agendada às $HORA (todo dia) com o texto de:"
echo "     $SKILL_DESTINO/tarefa-diaria.md"
echo "     (ou rode /estudo init <assunto> no Claude Code, que oferece criar)"
echo
echo "Pronto. No Claude Code: /estudo init <assunto> para começar, /estudo hoje para a página do dia."
