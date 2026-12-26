# skillu
Skills repository for AI

Cópia das minhas skills do Claude, uma pasta por skill em `skills/`.

<!-- skills:inicio -->
| Skill | Quando usar |
|---|---|
| [ruleset-config](skills/ruleset-config/SKILL.md) | Use quando o usuário chamar /ruleset-config seguido do nome de um repositório, ou pedir para criar uma ruleset de proteção da branch main em um repositório do GitHub. |
| [sdd-init](skills/sdd-init/SKILL.md) | Instala o padrão de Spec-Driven Development (constitution em documentos por fase, ADRs, variâncias, regras com IDs RN/AQ/ADR/VAR/PD/RP/CS e modelos de spec, plan e tasks) no projeto atual e adapta os documentos à stack e ao contexto dele. Use quando o usuário chamar /sdd-init ou pedir para configurar, instalar ou iniciar SDD / spec-driven development em um projeto. |
<!-- skills:fim -->

Para atualizar a partir de uma sessão do Claude: `python3 scripts/sync_skills.py`, depois commit e push.
