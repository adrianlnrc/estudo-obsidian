# Escopo

## O que a skill faz

| Área | Faz |
|---|---|
| Ensino | lições curtas em HTML, ligadas à missão, com pré-teste, quiz e fonte primária citada |
| Estado do aprendizado | nota central por assunto (missão, recursos, backlog, em andamento), registros de aprendizado e de revisão |
| Revisão espaçada | conceitos como notas com caixa de Leitner; fila diária; pergunta no nível da caixa; confiança; sanguessuga |
| Página do dia | HTML autocontido com revisão, cronômetro PPO, lição do dia, despejo falado e "Salvar resultado" |
| Tempo | metas Piso, Previsível e Otimista; a sessão guarda a meta atingida |
| Obsidian | notas com `tipo`, Bases prontas (Revisar hoje, Diário de estudo, Conceitos), CLI quando disponível |
| Rotina | tarefa agendada diária que importa o resultado e abre a página do dia |
| Aulas | roteiro de aula sobre conceitos já dominados (modo `aula`) |

## Como as peças conversam

```
página do dia (HTML)  ──Salvar resultado──▶  Downloads/estudo-resultado-AAAA-MM-DD.json
        ▲                                               │
        │ gerar_hoje.py                                 │ importar_resultado.py
        │                                               ▼
   fila.py ◀──────────── vault do Obsidian ◀── aplicar_revisao.py + registro de revisão + sessão
        ▲                       ▲
        └──── /estudo (Claude Code): lições, registros, conceitos novos, revisão no chat
```

O HTML não escreve no vault: tudo passa pelo arquivo baixado e pelos scripts, que rodam na tarefa diária ou no `/estudo`.

## O que a skill não faz

- **Não funciona no celular** (versão 0.1): a página do dia é um arquivo local e o Drive ou iCloud do celular mostra o código, não a página.
- **Não sincroniza** o vault: use o que você já usa (Obsidian Sync, iCloud, Google Drive, Git).
- **Não julga a autoavaliação da página**: a nota dada na página é sua. Para o Claude julgar, use `/estudo revisar`.
- **Não desenha diagramas** nem edita arquivos do Excalidraw: só referencia.
- **Não grava áudio**: o ditado vira texto no navegador (ou pelo ditado do sistema) e só o texto é salvo.
- **Não edita nem publica vídeos** no modo `aula`: só o roteiro.

## Requisitos

| Peça | Para quê | Obrigatório |
|---|---|---|
| Claude Code | a skill | sim |
| App do Claude | a tarefa agendada diária | não (dá para rodar `/estudo hoje` à mão) |
| Python 3.9+ | scripts de `bin/` | sim |
| Obsidian | ver e editar as notas, Bases | sim (as notas são Markdown, mas as Bases precisam dele) |
| CLI do Obsidian | mover e renomear com links atualizados | não |
| Navegador Chromium | ditado na página do dia | não (há o ditado do sistema) |
