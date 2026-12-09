<!-- Adaptado de "teach" (Matt Pocock, licença MIT, https://github.com/mattpocock/skills). Ver CREDITS.md. -->
# Formato do Registro de aprendizado

`Registro NNNN - <título>.md` (`tipo: registro`, modelo `templates/registro.md`). É o equivalente de um ADR para o ensino: guarda o que **mudou o que ensinar em seguida**. Numere pelo maior número existente no assunto, mais um.

```md
# {O que foi aprendido ou estabelecido}

{1 a 3 frases: o que agora se sabe e por que muda as próximas sessões.}

## Evidência (opcional)
{Como ele mostrou: pergunta respondida, exercício feito, experiência citada.}

## Implicações (opcional)
{O que isso destrava ou descarta.}
```

Crie um registro quando:
1. ele **mostrou que entendeu** algo não trivial (com evidência, não só exposição);
2. ele **declarou conhecimento prévio** ("eu já sei X"), com a profundidade;
3. um **equívoco foi corrigido** (estes preveem os próximos tropeços);
4. a **missão mudou**.

Não é registro: matéria só apresentada, definição que já está no glossário, diário de atividades. Quando um registro novo contradiz um antigo, marque o antigo com `status: substituído por [[Registro NNNN]]` em vez de apagar.
