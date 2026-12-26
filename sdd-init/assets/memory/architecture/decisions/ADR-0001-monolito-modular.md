# ADR-0001 — Monólito modular

**Status:** Proposto · **Data:** [AAAA-MM-DD] · **Atende:** [AQ-xx]

**Contexto:** [Ex.: um time pequeno, um único produto e volume previsto baixo; microsserviços trariam custo operacional sem ganho proporcional.]

**Decisão:** [Ex.: o sistema DEVE ser um único deployável, dividido em módulos por domínio em `src/<modulo>/`. Um módulo NÃO DEVE acessar as classes internas de outro; só a interface pública dele.]

**Alternativas:** [Ex.: microsserviços (rejeitada: custo de operação e de consistência distribuída); monólito sem módulos (rejeitada: acoplamento cresce sem limite).]

**Consequências:** [Ex.: deploy e testes simples; a escala é do sistema inteiro, não por módulo; extrair um módulo para serviço exige novo ADR.]
