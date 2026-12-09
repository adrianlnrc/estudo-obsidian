# Changelog

## 0.2.0 (2026-12-09)
- Sem horário padrão: o setup pede o horário de estudo de cada pessoa (HH:MM, validado) e aceita `--hora`. Nada no projeto presume manhã.
- `config.py` valida `hora_inicio`; a página do dia só cita o horário quando ele existe.
- Setup sem terminal: perguntas opcionais usam o padrão e as obrigatórias param com erro claro.
- Roadmap com a próxima feature: rotina pelo calendário (blocos de estudo, tarefas e alertas).

## 0.1.0 (2026-12-09)
Primeira versão pública.
- Skill `/estudo` com dificuldade desejável no centro, revisão espaçada por caixas de Leitner, pergunta que sobe com a caixa, confiança antes da resposta, sanguessuga, pré-teste e despejo.
- Metas de tempo PPO (Piso, Previsível, Otimista).
- Página do dia em HTML autocontido, no formato das lições: revisão, cronômetro PPO, lição do dia, despejo falado e "Salvar resultado".
- Registros de revisão (`tipo: revisao`) no mesmo papel dos registros de aprendizado.
- Scripts: `fila.py`, `gerar_hoje.py`, `importar_resultado.py`, `aplicar_revisao.py`, `inline_assets.py`.
- `setup.sh`, Bases do Obsidian, texto da tarefa diária e testes automáticos.
