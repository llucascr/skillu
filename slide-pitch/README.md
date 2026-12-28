# slide-pitch

Cria os slides de um pitch em PowerPoint, com um design novo para cada projeto, e escreve na conversa o roteiro com a fala e o tempo de cada pessoa.

**Uso:** `/slide-pitch` usa o contexto da conversa; `/slide-pitch <texto>` usa o que você enviar. Diga quem apresenta, o tempo máximo e quem fala mais devagar. O que faltar, o Claude pergunta antes de criar os slides, sem fazer suposições.

**O que é fixo:** a sequência de abertura, solução, diferencial, como funciona, mercado (TAM/SAM/SOM), próximos passos e demonstração da solução.

**O que muda sempre:** o design. O Claude pesquisa na internet pitches do mesmo contexto e cria cores, letras, imagens e composição para aquele projeto.

**O que entrega:**

- `.pptx` editável, com pouco texto e as falas nas notas do apresentador
- na conversa: fala sugerida de cada pessoa, o que dizer se travar, o que pular se o tempo apertar, tempo de cada um e duração total, com folga de 15% do limite

## Exemplos

Projetos e números fictícios. A sequência é a mesma; o design, não.

| FeiraPerto: comida | Dose Certa: saúde |
|---|---|
| ![FeiraPerto](assets/exemplos/feiraperto.jpg) | ![Dose Certa](assets/exemplos/dose-certa.jpg) |

| Segunda Folha: educação | Volta Junto: mobilidade |
|---|---|
| ![Segunda Folha](assets/exemplos/segunda-folha.jpg) | ![Volta Junto](assets/exemplos/volta-junto.jpg) |

**Script de apoio:** `pitch.py` sorteia pontos de partida de design, busca ícones, calcula o tempo e confere os slides. Requer Python 3.8+ e `python-pptx`; para ícones em PNG, `rsvg-convert` ou `cairosvg`.

**Ícones:** baixados na hora de [Lucide](https://lucide.dev) (ISC), [Tabler](https://tabler.io/icons) (MIT), [Phosphor](https://phosphoricons.com) (MIT), [Simple Icons](https://simpleicons.org) (CC0) e [Devicon](https://devicon.dev) (MIT). As marcas pertencem aos seus donos.
