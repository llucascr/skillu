# diagrama

Cria diagramas técnicos de aplicações em um estilo sóbrio e fixo, com os ícones oficiais das tecnologias. Entrega PNG e SVG.

**Uso:** `/diagrama` usa o contexto da conversa; `/diagrama <descrição, arquivo ou repositório>` usa o que você enviar.

**Como funciona:** o Claude descreve o sistema em um JSON e o `gerar.py` monta o desenho: posição, linhas, ícones e conferência de erros. Também roda sozinho:

```bash
python3 gerar.py assets/exemplos/monolito-console.json -o saida
```

Requer Python 3.8+. Para o PNG, basta ter `rsvg-convert`, Chrome, Edge, Brave ou `cairosvg`.

![Exemplo](assets/exemplos/monolito-console.png)

**Ícones:** [Devicon](https://github.com/devicons/devicon) (MIT), [Simple Icons](https://github.com/simple-icons/simple-icons) (CC0), [aws-icons](https://www.npmjs.com/package/aws-icons) (MIT) e [Lobe Icons](https://github.com/lobehub/lobe-icons) (MIT). As marcas pertencem aos seus donos.
