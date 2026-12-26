# Especificação: [NOME DA FEATURE]

**ID:** [###-nome-da-feature]
**Status:** Rascunho | Em revisão | Aprovada | Implementada
**Autor:** [nome]
**Criada em:** [AAAA-MM-DD]
**Última atualização:** [AAAA-MM-DD]

> **Regra de ouro:** esta spec descreve **O QUÊ** e **POR QUÊ**, nunca **COMO**.
> Não cite linguagens, frameworks, bancos de dados, bibliotecas ou estrutura de código.
> Se algo estiver indefinido, marque com `[PRECISA ESCLARECER: pergunta]` em vez de supor.

---

## 1. Contexto e problema
<!-- Qual dor existe hoje? Quem sofre com ela? O que acontece se nada for feito? -->
[Descreva o problema em 2–5 frases.]

## 2. Objetivo
<!-- O resultado esperado, do ponto de vista do usuário ou do negócio. -->
[Uma ou duas frases.]

### Métricas de sucesso
<!-- Como saberemos que deu certo? Prefira números verificáveis. -->
- [ ] [Ex.: 90% dos usuários concluem o cadastro em menos de 2 minutos]
- [ ] [Ex.: zero chamados de suporte sobre X no primeiro mês]

## 3. Usuários / atores

| Ator | Descrição | O que precisa |
|------|-----------|---------------|
| [Ex.: Cliente] | [quem é] | [necessidade principal] |
| [Ex.: Administrador] | [quem é] | [necessidade principal] |

## 4. Histórias de usuário
<!-- Ordene por prioridade. Cada história deve ser testável de forma independente. -->
### US-01 — [Título curto] (Prioridade: P1)
**Como** [ator], **quero** [ação], **para** [benefício].

**Critérios de aceite:**
1. **Dado** [estado inicial], **quando** [ação], **então** [resultado esperado].
2. **Dado** [estado inicial], **quando** [ação], **então** [resultado esperado].

### US-02 — [Título curto] (Prioridade: P2)
**Como** [ator], **quero** [ação], **para** [benefício].

**Critérios de aceite:**
1. **Dado** [...], **quando** [...], **então** [...].

## 5. Requisitos funcionais
<!-- O que o sistema DEVE fazer. Use "DEVE" / "NÃO DEVE" para não deixar dúvida. -->
<!-- Quando um requisito vem de uma regra de `.specify/memory/business-rules.md`, cite-a: "(atende RN-01)". -->
<!-- Regra exclusiva desta feature fica aqui; se passar a valer para várias features, sobe para business-rules.md. -->
- **RF-01:** O sistema DEVE [comportamento].
- **RF-02:** O sistema DEVE [comportamento].
- **RF-03:** O sistema NÃO DEVE [comportamento proibido].

## 6. Requisitos não funcionais
<!-- Qualidades mensuráveis, ainda sem citar tecnologia. Apague o que não se aplica. -->
<!-- Quando um RNF já existe no projeto todo em `.specify/memory/architecture/quality-attributes.md`, cite-o: "(atende AQ-01)". -->
- **RNF-01 (Desempenho):** [Ex.: a busca responde em até 1 s para 95% das requisições]
- **RNF-02 (Segurança):** [Ex.: apenas usuários autenticados acessam dados pessoais]
- **RNF-03 (Disponibilidade):** [Ex.: 99,5% ao mês]
- **RNF-04 (Acessibilidade):** [Ex.: navegável só pelo teclado]
- **RNF-05 (Privacidade/LGPD):** [Ex.: o usuário pode excluir a própria conta e os dados]

## 7. Entidades principais
<!-- Os conceitos do domínio e como se relacionam. Sem tipos de dados ou tabelas. -->
- **[Entidade]:** [o que representa, atributos importantes em linguagem de negócio]
- **[Entidade]:** [...]

## 8. Casos de borda e erros
- [Ex.: O que acontece se o usuário perder a conexão no meio do processo?]
- [Ex.: O que acontece com dados duplicados?]
- [Ex.: Qual a mensagem quando o limite for atingido?]

## 9. Fora do escopo
<!-- Tão importante quanto o escopo: evita que a feature cresça sem controle. -->
- [Ex.: Login com redes sociais fica para uma próxima versão]
- [Ex.: App mobile não faz parte desta entrega]

## 10. Premissas e dependências
- **Premissa:** [algo que estamos considerando verdadeiro]
- **Dependência:** [outra feature, equipe ou serviço externo necessário]

## 11. Pontos em aberto
- [ ] [PRECISA ESCLARECER: ...]
- [ ] [PRECISA ESCLARECER: ...]
