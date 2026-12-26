# Padrão de código

> Nomenclatura, estrutura de pastas, tratamento de erros, logs e testes.
> O que o linter ou o formatter já garante não precisa ser documentado: basta apontar para a configuração.
> Documente só o que a ferramenta não consegue verificar.

- **CS-01:** [Ex.: Formatação e lint são automáticos (`.editorconfig`, Checkstyle/Spotless); o CI falha se não passar.]
- **CS-02:** [Ex.: Classes em PascalCase; um módulo por pacote em `src/main/java/[pacote]/<modulo>/`.]
- **CS-03:** [Ex.: Erros de domínio são classes próprias; nunca `throw new RuntimeException("...")` genérico.]
- **CS-04:** [Ex.: Testes nomeados como `deve<Comportamento>Quando<Condicao>`.]
