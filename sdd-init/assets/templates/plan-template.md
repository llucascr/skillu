# Plano de implementação: [NOME DA FEATURE]

**ID:** [###-nome-da-feature]
**Spec:** [./spec.md](./spec.md)
**Status:** Rascunho | Em revisão | Aprovado

> **Regra de ouro:** este plano descreve **COMO** a spec será atendida.
> Toda decisão deve apontar para um requisito da spec (RF-xx / RNF-xx / US-xx)
> e respeitar a constitution (`.specify/memory/constitution.md` e os documentos que ela indexa).
> Só comece este plano quando a spec estiver **aprovada**.

---

## 1. Resumo
[Em 3–5 frases: a abordagem técnica escolhida, o que vai ser modificado e por quê]

## 2. Contexto técnico

| Item | Escolha |
|------|---------|
| Linguagem / versão | [Ex.: Java (v21)] |
| Framework principal | [Ex.: Spring Boot 4.0.1] |
| Armazenamento | [Ex.: PostgreSQL 16] |
| Testes | [Ex.: JUnit + Mockito] |
| Plataforma de execução | [Ex.: container Linux] |
| Dependências novas | [listar, ou "nenhuma"] |
| Restrições | [Ex.: compatível com o cluster Kubernetes atual] |

## 3. Checagem da constitution
<!-- Uma subseção por documento de `.specify/memory/`. Cite os IDs; escreva "Nenhum" quando não houver. -->

### 3.1 Inegociáveis (`constitution.md`)
| Inegociável | Atende? | Observação |
|-------------|---------|------------|
| Spec e plan aprovados antes do código (RP-01) | ✅ / ❌ | [...] |
| Testes antes da implementação | ✅ / ❌ | [...] |
| Nenhum ADR quebrado sem variância | ✅ / ❌ | [...] |

### 3.2 Atributos de qualidade afetados (`architecture/quality-attributes.md`)
| Atributo de qualidade | Impacto da feature | Como a meta é mantida/verificada |
|----------------|--------------------|----------------------------------|
| [AQ-xx] | [Ex.: nova rota de leitura] | [Ex.: teste de carga cobre a rota nova] |

### 3.3 ADRs que se aplicam (`architecture/decisions/`)
| ADR | Atende? | Observação |
|-----|---------|------------|
| [ADR-xxxx] | ✅ / ❌ | [se ❌, a variância é obrigatória em 3.4] |

### 3.4 Variâncias (`architecture/variances.md`)
<!-- Todo ❌ em 3.3 vira uma linha aqui e uma VAR registrada em variances.md, com aprovação e prazo. -->
| VAR | ADR violado | Motivo | Alternativa mais simples rejeitada porque |
|-----|-------------|--------|-------------------------------------------|
| [VAR-xx, ou "Nenhuma"] | [ADR-xxxx] | [...] | [...] |

### 3.5 Princípios de design (`architecture/design-principles.md`)
<!-- Princípios são DEVERIA: fugir deles não exige variância, só o motivo. -->
| Princípio | Seguido? | Motivo, se não |
|-----------|----------|----------------|
| [PD-xx] | ✅ / ❌ | [...] |

### 3.6 Regras de negócio (`business-rules.md`)
| Regra | Onde é garantida |
|-------|------------------|
| [RN-xx] | [Ex.: validação no `PedidoService`] |

## 4. Arquitetura
<!-- Componentes, responsabilidades e como conversam. Um diagrama simples ajuda. -->
```mermaid
flowchart LR
    Usuario --> Frontend
    Frontend --> API
    API --> Banco[(Banco de dados)]
```

| Componente | Responsabilidade | Requisitos atendidos |
|------------|------------------|----------------------|
| [Ex.: API de cadastro] | [...] | RF-01, RF-02 |
| [...] | [...] | [...] |

## 5. Estrutura de código
<!-- Onde os arquivos desta feature vão morar. Apague o que não se aplica. -->
```
src/
├── main/java/[pacote]/
│   ├── controller/
│   ├── service/
│   └── dto/
└── test/java/[pacote]/
    ├── contract/
    ├── integration/
    └── unit/
```

## 6. Contratos / interfaces
<!-- Liste só o que esta feature cria ou modifica. Apague a subseção que não se aplica. -->

### 6.1 DTOs
<!-- Um bloco por DTO. Todo DTO usado em Services ou Controllers deve estar definido aqui. -->

#### [NomeDto]

Campos:

- [campo]: [tipo]
- [campo]: [tipo]

Premissas:

- [Ex.: Validar campos obrigatórios];
- [Ex.: Mapear para o modelo interno `Usuario`].

### 6.2 Services
<!-- Um bloco por Service. Cada método com assinatura e o que faz. -->

#### [NomeService]

- `[TipoRetorno] [metodo]([Tipo] [param])`
  - [O que faz. Ex.: Faz HTTP GET e mapeia o DTO da API para o modelo interno.]

### 6.3 Controllers
<!-- Um bloco por Controller. Todo DTO de entrada/saída deve existir em 6.1. -->

#### [NomeController]

- `[GET|POST|PUT|PATCH|DELETE] [/rota]` → `[NomeDto] [metodo]([NomeDto] [param])` — [RF-xx]
  - [O que faz. Ex.: Cria o usuário e devolve 201 com o `UsuarioDto`.]

## 7. Decisões técnicas (pesquisa se necessário)
<!-- Uma entrada por decisão relevante. -->
### D-01 — [Título da decisão]
- **Decisão:** [o que foi escolhido]
- **Motivo:** [por que]
- **Alternativas consideradas:** [o que foi descartado e por quê]

## 8. Estratégia de testes

| Nível | O que cobre | Exemplos |
|-------|-------------|----------|
| Contrato | Controllers e DTOs da §6 | [Ex.: POST /usuarios devolve 201 com o schema certo] |
| Integração | Fluxos das histórias de usuário | [Ex.: US-01 de ponta a ponta] |
| Unitário | Regras de negócio isoladas | [Ex.: validação de e-mail] |

**Critério de pronto:** todos os critérios de aceite da spec cobertos por pelo menos um teste.

## 9. Riscos e mitigação

| Risco | Probabilidade | Impacto | Mitigação |
|-------|---------------|---------|-----------|
| [...] | Baixa/Média/Alta | Baixo/Médio/Alto | [...] |

## 10. Implantação e rollback

- **Como sobe:** [Ex.: migração de banco + deploy da API atrás de feature flag]
- **Como desfaz:** [Ex.: desligar a flag; migração reversível]
- **Observabilidade:** [logs, métricas ou alertas novos]
