---
name: sdd-init
description: Instala o padrão de Spec-Driven Development (constitution em documentos por fase, ADRs, variâncias, regras com IDs RN/AQ/ADR/VAR/PD/RP/CS e modelos de spec, plan e tasks) no projeto atual e adapta os documentos à stack e ao contexto dele. Use quando o usuário chamar /sdd-init ou pedir para configurar, instalar ou iniciar SDD / spec-driven development em um projeto.
---

# sdd-init

Instala no projeto atual o padrão SDD guardado em `assets/` (ao lado deste arquivo) e o adapta ao projeto. Todo o texto gerado fica em português, no mesmo tom dos modelos.

## Estrutura final

```
CLAUDE.md                          # instruções do agente (tabela "fase → o que ler")
.specify/
├── memory/                        # cópia de assets/memory/
│   ├── constitution.md
│   ├── project-rules.md
│   ├── business-rules.md
│   ├── code-standards.md
│   └── architecture/
│       ├── quality-attributes.md
│       ├── design-principles.md
│       ├── variances.md
│       └── decisions/README.md + ADR-0001-*.md
└── templates/                     # cópia de assets/templates/
    ├── spec-template.md
    ├── plan-template.md
    └── tasks-template.md
specs/                             # vazio; uma pasta ###-nome por feature (RP-02)
```

## Passos

### 1. Verificar o terreno

- Se `.specify/` já existe, pare e pergunte se é para atualizar (e o quê) antes de sobrescrever qualquer coisa.
- Se `CLAUDE.md` já existe, não o substitua: acrescente a seção do SDD (conteúdo de `assets/CLAUDE.md`) ao final, sem repetir o que já estiver lá.

### 2. Conhecer o projeto

Leia o suficiente para responder, sem varrer o repositório inteiro:

- Nome do projeto e o que ele faz (README, manifesto do pacote).
- Linguagem, versão e framework (`package.json`, `pom.xml`, `build.gradle*`, `pyproject.toml`, `go.mod`, `Cargo.toml`, `*.csproj`, etc.).
- Estrutura de pastas real (onde fica código, onde ficam testes), formato da arquitetura (monólito, módulos, serviços, lib, CLI).
- Lint/formatter e testes configurados (`.editorconfig`, eslint, prettier, ruff, checkstyle, spotless, jest, pytest, junit…) e CI.
- Se há API HTTP, banco de dados, migrações, implantação.
- Convenções de git: branch principal, estilo dos commits recentes (`git log --oneline -15`).

Se o projeto estiver vazio (nada para inferir), pergunte ao usuário em uma só rodada: o que o sistema faz, a stack pretendida e se terá API e banco.

### 3. Copiar

```bash
mkdir -p .specify specs
cp -r <dir-desta-skill>/assets/memory .specify/memory
cp -r <dir-desta-skill>/assets/templates .specify/templates
touch specs/.gitkeep
```

E o `CLAUDE.md` conforme o passo 1.

### 4. Adaptar

Regra geral: troque um exemplo `[Ex.: ...]` por conteúdo real **só quando ele sai do que você leu no projeto**. O que não dá para inferir (regras de negócio, metas de qualidade) continua como `[Ex.: ...]`, porém com exemplos do domínio deste projeto. Nunca invente uma regra e a apresente como decisão do time.

- **constitution.md**: título `Constitution: <nome do projeto>`, data de ratificação e última alteração = hoje, versão `1.0.0`.
- **project-rules.md**:
  - RP-02: ajuste a frase sobre `contracts/` ao projeto (API REST → OpenAPI/endpoints; lib → interfaces públicas; CLI → formato da saída).
  - RP-04: liste as seções que realmente não se aplicam a este projeto (ex.: API, banco, implantação).
  - RP-06: use a branch principal real; mantenha Conventional Commits a menos que o histórico mostre outro padrão.
  - RP-09: preencha se o manifesto já tiver versão (ex.: SemVer no `package.json`); senão deixe o exemplo.
- **code-standards.md**: CS-xx a partir das ferramentas e convenções encontradas (aponte para os arquivos de config do lint/formatter, nomenclatura e pastas reais, padrão de nome de testes visto nos testes existentes).
- **quality-attributes.md**: proponha AQs plausíveis para o tipo de sistema, ainda como `[Ex.: ...]`, para o usuário confirmar.
- **design-principles.md**: mantenha os exemplos genéricos; ajuste os que citam camadas que o projeto não tem.
- **ADR-0001**: descreva a arquitetura atual que você observou (Status `Proposto`, data de hoje). Se o projeto é vazio, mantenha o modelo com exemplos. Atualize a linha do índice em `decisions/README.md` (título, data, nome do arquivo).
- **business-rules.md**: glossário e RN como `[Ex.: ...]` com termos do domínio do projeto.
- **Templates** (`plan-template.md`, `tasks-template.md`): troque os exemplos de stack, caminhos (`src/main/java/...`), camadas (Controller/Service/DTO) e ferramentas pelos equivalentes da stack do projeto. Mantenha todas as seções e a numeração; seção que não se aplica fica, conforme RP-04.
- **CLAUDE.md**: os caminhos devem ser `.specify/memory/...` e `.specify/templates/` (remova a menção ao "repositório de modelos").

### 5. Conferir e relatar

- `grep -rn "src/main/java\|Spring\|Java" .specify` só deve achar algo se o projeto for Java.
- Liste ao usuário: o que foi criado, o que foi adaptado a partir do projeto, e o que ficou como `[Ex.: ...]` esperando decisão dele (normalmente business-rules, quality-attributes e aceite do ADR-0001).
- Não faça commit; sugira `chore: adiciona estrutura de SDD` se o usuário quiser commitar.
