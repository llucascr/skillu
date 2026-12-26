# Decisões de arquitetura (ADRs)

> ADRs são regras estruturais obrigatórias (**DEVE** / **NÃO DEVE**).
> Um ADR aceito **nunca é editado**. Se a decisão mudar, crie um novo ADR que o substitui
> e mude só o Status do antigo para "Substituído por ADR-xxxx".
> Quebrar um ADR em um caso específico exige uma variância em `../variances.md`.

## Índice

| ADR | Título | Status | Data | Atende |
|-----|--------|--------|------|--------|
| [ADR-0001](./ADR-0001-monolito-modular.md) | Monólito modular | Proposto | [AAAA-MM-DD] | [AQ-xx] |

**Status possíveis:** Proposto · Aceito · Rejeitado · Substituído por ADR-xxxx

## Modelo

Arquivo `ADR-####-titulo-em-kebab-case.md`, numeração sequencial de quatro dígitos:

```markdown
# ADR-#### — [Título]
**Status:** Proposto · **Data:** AAAA-MM-DD · **Atende:** AQ-xx
**Contexto:** [o problema e as forças em jogo]
**Decisão:** [a regra, com DEVE / NÃO DEVE]
**Alternativas:** [o que foi considerado e por que foi rejeitado]
**Consequências:** [o que fica melhor, o que fica pior]
```
