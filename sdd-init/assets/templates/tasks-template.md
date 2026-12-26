# Tarefas: [NOME DA FEATURE]

**ID:** [###-nome-da-feature]
**Spec:** [./spec.md](./spec.md)
**Plano:** [./plan.md](./plan.md)

> **Regra de ouro:** cada tarefa é pequena (cabe em uma sessão de trabalho),
> cita os arquivos que altera e aponta para o requisito ou a história que atende.
> As tarefas vêm do plano aprovado; não invente escopo aqui.
> O código segue `.specify/memory/code-standards.md` (CS-xx) e `.specify/memory/architecture/design-principles.md` (PD-xx).

## Legenda

- `[ ]` pendente · `[x]` concluída
- **`[P]`** pode rodar em paralelo (mexe em arquivos diferentes e não depende de outra tarefa pendente)
- **`[US-xx]`** história de usuário que a tarefa atende
- Formato: `- [ ] T### [P] [US-xx] Descrição — caminho/do/arquivo`

---

## Fase 1 — Preparação
<!-- Estrutura do projeto, dependências, configuração. -->
- [ ] T001 Criar a estrutura de pastas definida no plano — `src/main/java/[pacote]/`, `src/test/java/[pacote]/`
- [ ] T002 Adicionar e configurar as dependências — `pom.xml` / `build.gradle`
- [ ] T003 [P] Configurar Checkstyle/Spotless — `pom.xml` / `build.gradle`

## Fase 2 — Fundação
<!-- O que TODAS as histórias precisam: modelo de dados base, autenticação, conexão com banco... -->
<!-- Nenhuma história começa antes desta fase terminar. -->
- [ ] T004 Criar a migração das entidades base — `src/main/resources/db/migration/V1__[descricao].sql`
- [ ] T005 [P] Configurar o tratamento de erros e os logs — `src/main/java/[pacote]/config/`

**Checkpoint:** a fundação está pronta; as histórias podem começar.

## Fase 3 — US-01: [Título] (P1)
**Objetivo:** [o que esta história entrega]
**Teste independente:** [como validar só esta história]

### Testes primeiro (devem FALHAR antes da implementação)
- [ ] T006 [P] [US-01] Teste de contrato de [endpoint] — `src/test/java/[pacote]/contract/[Nome]ContractTest.java`
- [ ] T007 [P] [US-01] Teste de integração do fluxo [nome] — `src/test/java/[pacote]/integration/[Nome]IntegrationTest.java`

### Implementação
- [ ] T008 [P] [US-01] Criar a entidade [Nome] — `src/main/java/[pacote]/entity/[Nome].java`
- [ ] T009 [P] [US-01] Criar o DTO [Nome]Dto — `src/main/java/[pacote]/dto/[Nome]Dto.java`
- [ ] T010 [US-01] Implementar o [Nome]Service (depende de T008, T009) — `src/main/java/[pacote]/service/[Nome]Service.java`
- [ ] T011 [US-01] Implementar o [Nome]Controller (depende de T010) — `src/main/java/[pacote]/controller/[Nome]Controller.java`
- [ ] T012 [US-01] Validações e mensagens de erro — `src/main/java/[pacote]/[camada]/[Nome].java`

**Checkpoint:** a US-01 funciona sozinha e os testes T006–T007 passam. ✅ Dá para entregar como MVP.

## Fase 4 — US-02: [Título] (P2)
**Objetivo:** [...]
**Teste independente:** [...]

### Testes primeiro
- [ ] T013 [P] [US-02] [...] — `src/test/java/[pacote]/[...]Test.java`

### Implementação
- [ ] T014 [US-02] [...] — `src/main/java/[pacote]/[camada]/[Nome].java`

**Checkpoint:** as US-01 e US-02 funcionam, cada uma de forma independente.

## Fase N — Acabamento
<!-- O que atravessa várias histórias. -->
- [ ] T0XX [P] Atualizar a documentação — `README.md`, `docs/`
- [ ] T0XX [P] Revisar o desempenho contra os RNF — `[...]`
- [ ] T0XX Validar manualmente os critérios de aceite da spec
- [ ] T0XX Conferir se spec, plano e código continuam coerentes

---

## Dependências e ordem de execução

```
Preparação → Fundação → US-01 (MVP) → US-02 → ... → Acabamento
                         └─ as histórias podem andar em paralelo depois da Fundação
```

- Dentro de cada história: **testes → entidades/DTOs → services → controllers**

## Rastreabilidade

| Requisito | Tarefas |
|-----------|---------|
| RF-01 | [T0XX] |
| RNF-01 | [T0XX] |
