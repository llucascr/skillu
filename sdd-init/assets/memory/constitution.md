# Constitution: delivery

**Versão:** 2.0.0 · **Ratificada em:** 2026-12-11 · **Última alteração:** 2026-12-15

> Este arquivo é o índice da constitution. Ele guarda só o que é inegociável e a governança;
> o resto está nos documentos listados abaixo. Cada regra tem um ID (CAR, ADR, VAR, PD, RN, RP, CS)
> para que spec, plano e tarefas citem exatamente a regra que usaram.

## Inegociáveis

1. Nenhum código sem spec e plan aprovados (RP-01).
2. Testes antes da implementação.
3. Uma decisão de arquitetura (ADR) só é quebrada com uma variância registrada.

## Documentos que compõem esta constitution

| Documento | Natureza | Quando ler | Dono |
|-----------|----------|------------|------|
| [architecture/quality-attributes.md](./architecture/quality-attributes.md) | Atributos de qualidade / requisitos não funcionais (AQ) | plan | Arquiteto |
| [architecture/decisions/](./architecture/decisions/README.md) | Regras obrigatórias, DEVE (ADR) | plan | Arquiteto |
| [architecture/variances.md](./architecture/variances.md) | Exceções aprovadas (VAR) | plan | Arquiteto |
| [architecture/design-principles.md](./architecture/design-principles.md) | Orientações, DEVERIA (PD) | plan, implement | Time |
| [business-rules.md](./business-rules.md) | Regras de domínio (RN) | specify, plan | Produto |
| [project-rules.md](./project-rules.md) | Processo (RP) | sempre | Tech lead |
| [code-standards.md](./code-standards.md) | Padrão de código (CS) | tasks, implement | Time |

**Resumo:** os atributos de qualidade dizem o que importa, as decisões dizem o que é obrigatório, as variâncias dizem onde a regra foi quebrada com aprovação e os princípios dizem o que é preferível.

## Governança

- Mudança em um inegociável → versão MAJOR; nova regra → MINOR; ajuste de texto → PATCH.
- ADRs nunca são editados depois de aceitos; são substituídos por um novo ADR.
- Toda variância tem prazo de expiração e é revisada quando vence.
- Uma regra de negócio exclusiva de uma feature fica no `spec.md`; quando passa a valer para várias, sobe para `business-rules.md`.
