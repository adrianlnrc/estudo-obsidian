# Formato do Registro de revisão

`Revisão AAAA-MM-DD.md` em `pasta_revisoes` (`tipo: revisao`, modelo `templates/revisao.md`). Mesmo papel do registro de aprendizado, mas para o recall: guarda o que a revisão revelou e o que muda na próxima. O `importar_resultado.py` cria a versão automática a partir da página do dia; no modo `revisar` você cria à mão.

```md
---
tipo: revisao
data: "AAAA-MM-DD"
conceitos: ["[[A]]", "[[B]]"]
meta: previsivel        # piso | previsivel | otimista | abaixo
horas: 0.9
---
# Revisão AAAA-MM-DD

{Uma linha: quantas fichas, quantas lembrei / com esforço / branco, minutos e meta.}

## O que aconteceu
| Conceito | Nota | Confiança | Caixa | Resposta |
|---|---|---|---|---|

## Calibração
{Erros com "Certeza" (confiança 3): os que mais fixam quando corrigidos.}

## Implicações
- {O que atacar no próximo recall ou na próxima lição; sanguessugas para reensinar por outra abordagem.}
```

- **Evidência acima de tudo**: a coluna Resposta guarda o que ele disse, nas palavras dele. É o que permite ver, semanas depois, se a explicação melhorou.
- **Implicações viram ação**: a próxima sessão do assunto lê as revisões recentes antes de escolher a lição.
- Uma revisão por dia de estudo. Se houver duas no dia, a segunda recebe `-2`.
