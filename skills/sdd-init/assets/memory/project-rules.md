# Regras de projeto

> Como o time trabalha: o fluxo SDD com os portões, a nomenclatura de branches, as regras de PR e commit, a Definition of Done e o versionamento.
> Isto é processo, não código.

## Fluxo de desenvolvimento (SDD)

### RP-01 — Nenhum código sem spec e plan aprovados

Toda mudança nova passa por spec, plano e tarefas, nessa ordem, antes do código, em `specs/###-nome/`. Correções pequenas (erro de digitação, ajuste de formatação da saída) dispensam spec.

### RP-02 — Onde ficam as specs

Toda feature tem uma pasta própria em `specs/`, na raiz do repositório, numerada com três dígitos em sequência e nomeada em kebab-case. Documentos de feature não ficam em nenhum outro lugar.

```
specs/
└── 001-nome-da-feature/       # uma pasta por feature, numerada
    ├── spec.md                # o QUÊ e o PORQUÊ (user stories, critérios de aceite)
    ├── plan.md                # o COMO (arquitetura, stack, decisões)
    └── tasks.md               # checklist de implementação
```

- `spec.md`, `plan.md` e `tasks.md` são obrigatórios e nascem dos modelos em `.specify/templates/`.
- `research.md`, `data-model.md`, `contracts/` e `quickstart.md` são opcionais. Só são criados quando a seção correspondente do `plan.md` (decisões técnicas, modelo de dados, contratos, validação manual) fica grande demais e precisa de um arquivo próprio. Neste projeto não há API, então `contracts/`, quando existir, descreve interfaces públicas das classes ou o formato da saída dos relatórios.

### RP-03 — Portões e esclarecimentos

- Ao fim da spec, do plano e das tarefas, o documento é relido com as regras de RP-05. Só se avança de etapa depois que o usuário aprovar o documento (Status "Aprovada" ou "Aprovado").
- Cada `[PRECISA ESCLARECER]` é resolvido perguntando ao usuário, e a resposta fica registrada na própria spec. O plano só começa quando não resta nenhum, ou quando os que restam foram aceitos como risco pelo usuário.
- Se a implementação mostrar que a spec estava errada, o trabalho para: atualiza-se a spec, depois o plano, depois as tarefas, e só então se volta ao código. Se o erro for só do plano, a correção começa pelo plano.

### RP-04 — Seções que não se aplicam

Seções dos modelos que não fazem sentido neste projeto (API, implantação, `src/` e `tests/`; banco só quando a feature não o usa) recebem "Não se aplica" e não são apagadas.

### RP-05 — Regras de cada documento

Todo documento só passa pelo portão se cumprir todas as regras do seu tipo.

**`spec.md`**

- Não tem nenhum detalhe de implementação (linguagem, framework, banco, API).
- Todo requisito é testável e não ambíguo.
- Toda história tem critérios de aceite.
- As métricas de sucesso são mensuráveis.
- O que está fora do escopo está declarado.
- As regras de negócio de `business-rules.md` que a feature toca estão citadas (RN-xx), e nenhuma é contrariada.
- Não resta nenhum `[PRECISA ESCLARECER]`, ou os que restam foram aceitos como risco pelo usuário.
- Foi revista por alguém de negócio/produto.

**`plan.md`**

- Todo RF e RNF da spec é atendido por algum componente.
- A checagem da constitution está completa, documento por documento (atributos de qualidade, ADRs, variâncias, princípios, regras de negócio).
- Todo ADR quebrado tem uma variância registrada em `architecture/variances.md`, com aprovação e prazo.
- Todo DTO usado em Services e Controllers está definido na seção 6.1.
- Toda decisão relevante tem alternativas registradas.
- A estratégia de testes cobre todos os critérios de aceite.
- Riscos e rollback foram pensados.
- Nada contradiz a spec; se contradiz, a spec é atualizada primeiro.

**`tasks.md`**

- Toda história da spec tem uma fase com testes e implementação.
- Todo RF e RNF aparece na tabela de rastreabilidade.
- Toda tarefa cita o arquivo que altera.
- Nenhuma tarefa `[P]` mexe no mesmo arquivo que outra `[P]` da mesma fase.
- Os testes vêm antes da implementação em cada história.
- Existe um checkpoint de MVP claro.

## Git e entrega

### RP-06 — Branches e commits

- A branch da feature tem o mesmo nome da pasta: `###-nome-da-feature`. Ela é criada a partir de `main` antes da spec.
- Há um commit em cada portão aprovado, só com o documento da etapa:
  - `spec: 001 nome da feature`
  - `plan: 001 nome da feature`
  - `tasks: 001 nome da feature`
- Na implementação, as tarefas são feitas uma por vez, na ordem, marcando `[x]` no `tasks.md`. Há um commit por tarefa, ou por grupo pequeno de tarefas, seguindo Conventional Commits e citando o ID: `feat(T008): descrição`.

### RP-07 — Pull requests

- O PR leva spec, plano e tarefas junto com o código, para que quem revisa leia a spec antes do diff.
- Um PR só é aprovado com testes passando e as tasks marcadas.
- Push e abertura de PR só acontecem quando o usuário pedir.

### RP-08 — Definition of Done

Para fechar a feature:

1. Rodar a validação manual da seção "Validação manual (quickstart)" do plano (ou do `quickstart.md`).
2. Conferir os critérios de aceite da spec, um por um.
3. Atualizar a documentação afetada.
4. Mudar o Status da spec para "Implementada".
5. Abrir o PR conforme RP-07.

### RP-09 — Versionamento

[Ex.: SemVer no artefato do projeto; a versão sobe no PR que fecha a feature.]
