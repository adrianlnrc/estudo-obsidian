---
tipo: assunto
area: Estudo
---
# {{ASSUNTO}}

> Nota central do assunto. O `/estudo` lê e atualiza as seções abaixo; conceitos, lições, registros e sessões ficam soltos nesta pasta e se ligam aqui pela propriedade `assunto`.

## Missão

## Recursos

## Prática
Ensinar em {{IDIOMA}}. Código e termos técnicos ficam no idioma original.

## Minhas notas
-

## Backlog de próximas lições
-

## Em andamento (retomar daqui)
-

## Histórico de lições
-

## Conceitos
```base
filters:
  and:
    - 'tipo == "conceito"'
    - file.hasLink(this.file)
views:
  - type: table
    name: Conceitos
    order: [file.name, caixa, proxima, travou]
    sort:
      - property: proxima
        direction: ASC
```

## Lições e registros
```base
filters:
  and:
    - or:
        - 'tipo == "licao"'
        - 'tipo == "registro"'
    - file.hasLink(this.file)
views:
  - type: table
    name: Lições e registros
    order: [file.name, tipo, data]
    sort:
      - property: data
        direction: DESC
```

## Sessões
```base
filters:
  and:
    - 'tipo == "sessao"'
    - file.hasLink(this.file)
views:
  - type: table
    name: Sessões
    order: [file.name, data, horas]
    sort:
      - property: data
        direction: DESC
    summaries:
      horas: Sum
```
