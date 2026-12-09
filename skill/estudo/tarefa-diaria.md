# Tarefa diária do /estudo

Texto da tarefa agendada que roda todo dia no **seu** horário de estudo (`hora_inicio`, definido no setup). Crie-a no app do Claude (Tarefas agendadas › Nova) ou peça ao `/estudo init` para criar. Ela só roda com o computador ligado e o app do Claude aberto.

Cron: `MM HH * * *` com o seu `hora_inicio` (ex.: 06:30 vira `30 6 * * *`; 21:00 vira `0 21 * * *`). O app pode somar alguns minutos de atraso fixo; se quiser o aviso exato, adiante o cron nesses minutos.

---

Tarefa diária do sistema de estudo (skill /estudo, repositório estudo-obsidian). Escreva em português do Brasil. Não peça confirmação: é uma rotina aprovada. Não apague nada.

1. Rode `python3 ~/.claude/skills/estudo/bin/importar_resultado.py`. Ele importa os `estudo-resultado-*.json` da pasta Downloads: aplica as notas de revisão nos conceitos, cria o registro de revisão e a nota de sessão, e arquiva os JSON. Guarde o resumo que ele imprime.
2. Rode `python3 ~/.claude/skills/estudo/bin/gerar_hoje.py --abrir`. Ele cria a página do dia e abre no navegador. Guarde o caminho.
3. Rode `python3 ~/.claude/skills/estudo/bin/fila.py` e conte as fichas por assunto.
4. Sua mensagem final é a notificação, numa linha, até 180 caracteres, sem markdown: "Hoje: <n> fichas (~<min> min) — <assunto> <n>, <assunto> <n>. A página do dia já está aberta." Se o passo 1 importou algo, acrescente " Ontem: <meta atingida>, <n> notas aplicadas." Sem fichas: "Nada para revisar hoje. Bom dia para uma lição nova com /estudo."

Se um passo falhar, diga em uma linha qual e por quê, e siga com os outros.
