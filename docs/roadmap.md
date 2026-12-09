# Roadmap

Ideias para as próximas versões. Cada uma vira uma issue quando entrar em desenvolvimento.

## Próxima: rotina de estudo no calendário

Hoje o usuário escolhe um horário no setup e cria a tarefa diária à mão. A ideia é a skill montar a rotina inteira a partir da agenda dele.

- **Conectar ao calendário** (Google Calendar ou um arquivo `.ics`, pelo conector que o Claude tiver disponível).
- **Blocos de estudo dedicados**: criar eventos recorrentes nos dias e horários que a pessoa escolher, com a duração da meta PPO do dia (Piso, Previsível ou Otimista) e o assunto planejado no título ou na descrição.
- **Achar o horário pela agenda**: sugerir blocos onde a agenda está livre, em vez de pedir um horário fixo.
- **Tarefas e cron jobs criados pelo setup**: a tarefa diária (importar o resultado e gerar a página do dia) nasce no horário de cada bloco, e muda quando o bloco muda.
- **Alertas**:
  - lembrete alguns minutos antes do bloco, com a página do dia já aberta;
  - aviso no fim do dia se nem o Piso foi atingido;
  - aviso quando um conceito vira sanguessuga;
  - resumo semanal: horas por assunto, metas atingidas, calibração da confiança.
- **Dias diferentes**: horários e metas por dia da semana (ex.: Piso nos dias de plantão, Otimista no sábado).

## Depois

- **Celular**: revisar as fichas no celular (página publicada ou app), com o resultado voltando para o vault.
- **Painel de progresso**: por assunto, conceitos em cada caixa, horas e metas da semana.
- **Avaliação da confiança**: depois de 30 dias de uso, mostrar se os erros com "Certeza" caíram e propor manter ou tirar o passo.
- **Inglês** para README e skill.
