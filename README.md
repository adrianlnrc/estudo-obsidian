# estudo-obsidian

Uma skill para o [Claude Code](https://docs.claude.com/en/docs/claude-code) que vira um professor particular: ensina qualquer assunto ao longo de semanas e guarda tudo no seu vault do [Obsidian](https://obsidian.md). O objetivo é conseguir **explicar e ensinar** o que você estudou semanas depois, não só reconhecer.

O núcleo é a **dificuldade desejável**: o estudo é difícil de propósito, porque o esforço de lembrar é o que fixa. Em volta disso:

- **Revisão espaçada** com caixas de Leitner: cada conceito é uma nota no Obsidian com a caixa e a próxima data.
- **A pergunta sobe de nível com a caixa**: lembrar, depois aplicar, depois comparar e transferir.
- **Confiança antes da resposta**: errar com "Certeza" é o erro que mais fixa quando corrigido.
- **Pré-teste** antes da lição e **despejo de memória** no fim.
- **Sanguessuga**: conceito com 3 brancos é reensinado por outra abordagem.
- **Metas de tempo PPO**: Piso (dia ruim), Previsível (dia bom) e Otimista (dia excelente).
- **Página do dia**: um HTML por dia de estudo com a revisão, o cronômetro, o link da lição e o despejo falado.
- **Registros**: cada lição gera registros de aprendizado e cada revisão gera um registro de revisão.

Fundamentos e referências: [docs/metodo.md](docs/metodo.md). O que a skill faz e não faz: [docs/escopo.md](docs/escopo.md).

## Como é um dia de estudo

1. **No horário que você escolheu no setup**, de acordo com a sua rotina, uma tarefa agendada importa o resultado de ontem, cria a página do dia e abre no navegador.
2. **Na página**: comece o cronômetro e revise as fichas. Em cada uma, responda de memória (falando ou escrevendo), diga quão certo está, compare com o verso e dê a nota.
3. **No Claude Code**, rode `/estudo`: ele lê o que você já revisou e dá a lição do dia, com pré-teste no começo.
4. **De volta à página**: dite "o que eu entendi" e clique em **Salvar resultado**. Na próxima tarefa ou no próximo `/estudo`, as notas, a meta atingida e o despejo vão para o Obsidian.

## Requisitos

- macOS ou Linux, com Python 3.9 ou mais novo
- [Claude Code](https://docs.claude.com/en/docs/claude-code) (terminal ou o app do Claude). A tarefa agendada usa o app.
- [Obsidian](https://obsidian.md), com a CLI ligada em Configurações › Geral › Avançado (recomendado, não obrigatório)
- Um navegador baseado em Chromium (Chrome, Edge, Brave) para o ditado. Sem ele, dá para usar o ditado do sistema.

## Instalação

```bash
git clone https://github.com/adrianlnrc/estudo-obsidian.git
```

```bash
cd estudo-obsidian && ./setup.sh
```

O setup pergunta o caminho do vault, o horário e as metas, instala a skill em `~/.claude/skills/estudo` e cria no vault as pastas, as Bases e uma seção no `CLAUDE.md`. Ele nunca sobrescreve notas nem Bases que já existem. Se você vai editar a skill, use `./setup.sh --link`.

Depois, no Claude Code:

```
/estudo init Python
```

## Comandos

| Comando | O que faz |
|---|---|
| `/estudo init <assunto>` | cria o assunto, entrevista você sobre a missão e oferece criar a tarefa diária |
| `/estudo` | sessão do dia: importa a revisão, recomenda e dá a lição, fecha com despejo e notas |
| `/estudo hoje` | importa o último resultado e abre a página do dia |
| `/estudo revisar [min]` | revisão de todos os assuntos no chat, com o Claude julgando |
| `/estudo aula <tema>` | roteiro de uma aula sobre conceitos que você já domina |

## O que fica no vault

```
Estudo/
  Python/
    Python.md                  nota central: missão, recursos, backlog, em andamento
    Aliasing.md                conceito: caixa, próxima, onde travou, sua explicação
    Lição 0001 - ....md        aponta para html/0001-....html
    Registro 0001 - ....md     registro de aprendizado
    Sessão 2026-12-10 Python.md
    html/
  Revisões/
    Revisão 2026-12-10.md      registro de revisão
    html/Hoje 2026-12-10.html  página do dia
  Bases/                       Revisar hoje, Diário de estudo, Conceitos
```

## Configuração

`~/.config/estudo-obsidian/config.json` (exemplo em [config.example.json](config.example.json)): caminho e nome do vault, pastas, horário, metas PPO, intervalos das caixas, tamanho máximo da fila e idioma.

## Testes

```bash
python3 -m unittest discover -s tests -v
```

Os testes usam um vault de exemplo (`tests/vault-exemplo`) numa pasta temporária; nunca tocam no seu vault.

## Roadmap

A próxima feature é montar a rotina pelo calendário: blocos de estudo dedicados com a duração da meta PPO, tarefas e alertas criados a partir da agenda. Veja [docs/roadmap.md](docs/roadmap.md).

## Status

Versão 0.2, em validação com uso diário. Problemas e ideias vão para [docs/diario-de-testes.md](docs/diario-de-testes.md) e para as issues.

## Créditos

A estrutura de missão, recursos, registros e glossário parte da skill `teach` de [Matt Pocock](https://github.com/mattpocock/skills) (MIT). Veja [CREDITS.md](CREDITS.md).

## Licença

[MIT](LICENSE)
