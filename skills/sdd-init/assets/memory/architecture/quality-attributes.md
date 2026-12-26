# Atributos de qualidade (requisitos não funcionais)

> Os requisitos não funcionais que valem para o sistema inteiro. Escolha poucos (de 3 a 7), em ordem de prioridade e com uma meta que dê para medir.
> Todas as outras decisões existem para atender a eles: cada ADR cita o atributo que atende (`Atende: AQ-xx`).
> Requisito não funcional de uma feature só fica no `spec.md` dela (RNF-xx); se passar a valer para o sistema todo, sobe para cá.

| ID    | Atributo de qualidade  | Prioridade | Meta mensurável                          | Como verificar (fitness function)   |
|-------|------------------------|------------|------------------------------------------|-------------------------------------|
| AQ-01 | [Ex.: Disponibilidade] | 1          | [Ex.: 99,5% ao mês]                      | [Ex.: Monitor de uptime]            |
| AQ-02 | [Ex.: Desempenho]      | 2          | [Ex.: p95 < 300 ms nas rotas de leitura] | [Ex.: Teste de carga no CI]         |
| AQ-03 | [Ex.: Testabilidade]   | 3          | [Ex.: Cobertura ≥ 80% no domínio]        | [Ex.: Relatório de cobertura no CI] |

**Explicitamente NÃO priorizados:** [Ex.: escalabilidade elástica (o volume previsto é baixo)].
