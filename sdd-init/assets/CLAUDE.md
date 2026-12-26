# Instruções para o agente

Este projeto segue Spec-Driven Development. A constitution fica em `.specify/memory/constitution.md` (neste repositório de modelos, em `memory/`): é um índice curto com os inegociáveis e a governança, e aponta para os demais documentos.

Não carregue tudo sempre. Leia só o que a fase pede:

| Fase | Leia |
|------|------|
| Sempre | `constitution.md`, `project-rules.md` |
| specify (`spec.md`) | `business-rules.md` |
| plan (`plan.md`) | `business-rules.md`, `architecture/quality-attributes.md`, `architecture/decisions/` (README + ADRs que se aplicam), `architecture/variances.md`, `architecture/design-principles.md` |
| tasks (`tasks.md`) | `code-standards.md` |
| implement | `code-standards.md`, `architecture/design-principles.md` |

- Cite as regras pelo ID (RN-xx, AQ-xx, ADR-xxxx, VAR-xx, PD-xx, RP-xx, CS-xx).
- Nunca edite um ADR aceito: proponha um novo que o substitua.
- Se o plano precisar quebrar um ADR, pare e peça ao usuário a aprovação de uma variância antes de seguir.
- Os modelos de spec, plan e tasks ficam em `.specify/templates/`.
