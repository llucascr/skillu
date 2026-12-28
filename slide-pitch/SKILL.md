---
name: slide-pitch
description: Cria os slides de um pitch em PowerPoint com design próprio para cada projeto, sempre na mesma sequência de 7 blocos (abertura, solução, diferencial, como funciona, mercado TAM/SAM/SOM, próximos passos e demonstração da solução), e escreve na conversa o roteiro com a fala sugerida de cada pessoa, o tempo de cada fala e a duração total com folga. Use sempre que o usuário chamar /slide-pitch ou /slide pitch, com ou sem texto depois, e também quando pedir para montar um pitch, criar slides de pitch, dividir as falas de um pitch entre o grupo ou ajustar um pitch a um limite de tempo, mesmo sem citar a skill.
---

# /slide-pitch [texto]

Três regras sustentam esta skill:

- **Nada de suposição.** O que não está no contexto vira pergunta para o usuário escolher, antes de criar os slides. Veja "Perguntar em vez de supor", na seção 1.
- **A sequência é fixa.** Os 7 blocos aparecem sempre, na mesma ordem.
- **O design é livre e muda a cada pitch.** Cores, letras, composição, ícones e ilustrações nascem do tema do projeto. Não existe modelo visual, paleta padrão nem layout da casa. Dois pitches feitos com esta skill não podem parecer do mesmo template.

A entrega é o `.pptx` e o roteiro escrito **na conversa**. Não crie documento de roteiro (Word, PDF ou outro).

## 1. Entender o pedido

- **Com texto, arquivo ou link depois do comando:** essa é a fonte principal; a conversa completa o que faltar.
- **Só `/slide-pitch`:** use a conversa. Se ela for sobre um projeto acessível, leia o que explica o produto.
- **Sem nenhum contexto:** pergunte sobre o que é o pitch.

Procure na fonte: **quem apresenta**, **tempo máximo** (e mínimo), **ritmo ou dificuldade de cada pessoa**, **vídeo ou demonstração** e **marca própria** (logotipo, cores). O tempo vale mesmo quando aparece solto no texto ("o professor deu 5 minutos").

### Perguntar em vez de supor

Quem apresenta responde pela informação do slide diante da banca. Por isso, **toda dúvida sobre o projeto ou a apresentação que o contexto não responde é decidida pelo usuário**. Não complete a lacuna com um palpite, nem mesmo avisando depois.

**Como perguntar:** abra a pergunta interativa do ambiente, com opções para clicar. Não escreva a dúvida no meio de um texto.

| Ambiente | Ferramenta |
|---|---|
| Claude Code e Claude Desktop | `AskUserQuestion` |
| Claude no navegador ou no celular | `AskUserQuestion` ou `ask_user_input_v0`, a que existir |

Se a ferramenta não aparecer, procure por ela na busca de ferramentas (`ToolSearch`), quando houver. Só se realmente não existir, escreva as perguntas na conversa, numeradas e com opções (a, b, c).

**Como montar as perguntas:**

1. Leia todo o contexto primeiro e não pergunte o que ele já responde.
2. Liste as dúvidas e junte até 4 por vez, começando pelas que mais mudam o pitch. Se sobrarem dúvidas ou uma resposta abrir outra, faça nova rodada.
3. Dê de 2 a 4 opções curtas e diferentes em cada uma, e diga na pergunta o que ela muda no slide. Permita marcar várias quando fizer sentido. O usuário sempre pode escrever a própria resposta.
4. As opções saem do contexto ou são caminhos possíveis ("ainda não temos", "deixar fora do slide"). Não apresente um dado inventado como se fosse do projeto.

**Espere a resposta.** Não gere falas, imagens nem slides com dúvida em aberto. Se a pergunta for fechada ou ficar sem resposta, pare, diga o que falta e aguarde. Se uma dúvida nova surgir no meio do trabalho, pare e pergunte do mesmo jeito.

**O que costuma faltar:**

- quem apresenta, quem fala devagar ou tem dificuldade e quem fica com qual parte;
- tempo máximo e se ele inclui as perguntas da banca;
- público do projeto, problema principal e diferencial;
- o que já funciona hoje e o que ainda é plano;
- preço, números de mercado, resultados, datas e próximas fases;
- como será a demonstração (vídeo, ao vivo ou por passos) e quanto dura;
- marca, logotipo, capturas de tela e fotos disponíveis.

**O que não precisa de pergunta:** o que você cria como designer e redator (cores, composição, texto das falas), desde que não acrescente nenhum fato novo. Se duas direções forem muito diferentes e o contexto não ajudar a escolher, pergunte.

Se o usuário responder "não sei" ou "ainda não temos", deixe a informação fora do slide. Se responder "você decide", escolha, diga qual foi a escolha e siga; isso não vale para fatos e números do projeto, que ficam de fora.

Esta regra vale também para o que está em `references/`.

## 2. Os 7 blocos

| Bloco | Papel | O que a plateia precisa ver |
|---|---|---|
| `abertura` | problema e para quem | nome, frase de efeito, a dor e o público |
| `solucao` | o que muda para quem usa | o antes e depois, ou o ganho de cada perfil de usuário |
| `diferencial` | o que só vocês têm | uma situação concreta e como o projeto a resolve |
| `funcionamento` | o que há por trás | as peças e como se ligam: diagrama, telas ou etapas |
| `mercado (TAM, SAM, SOM)` | tamanho da oportunidade | TAM, SAM e SOM, com premissa e fonte |
| `proximos passos`| para onde vai | onde está hoje, as próximas fases e o objetivo |
| `Demonstração da solução`                 | Mostrar a solução pronta ou MVP              | Um video ou demostração por passos das principais funcionalidades da solução                                                                |


A tabela define o assunto de cada bloco, não a aparência. Como mostrar é decisão de design (seção 4). O título do slide diz a mensagem do projeto, não o nome do bloco.

**Slides extras** (modelo de negócio, concorrentes, equipe, resultados) entram só entre a abertura e os próximos passos, quando sobra tempo e há conteúdo real. Como guia: até 7 min, nenhum; de 8 a 12 min, 1 ou 2; de 13 a 20 min, 2 a 4. Um bloco também pode ocupar dois slides seguidos.

**Projeto que não vende nada** (acadêmico, social, interno): mantenha o bloco de mercado, medindo pessoas ou locais alcançados em vez de dinheiro.

### Não inventar

A banca pergunta de onde veio o número, e quem apresenta fica exposto.

- Funções, resultados, clientes e datas saem da fonte. Se faltar algo que o bloco exige, pergunte (seção 1).
- Números de mercado: use os do usuário; se não houver, pesquise na web, mostre na pergunta os números encontrados com a fonte e deixe o usuário escolher quais usar. Cite a fonte no slide, em letra pequena. Preço, fatia do mercado e outras premissas são decisão do usuário; escreva "estimativa do grupo" só no que ele confirmou como estimativa.

## 3. Escrever as falas

Escreva as falas antes de desenhar: o que está na fala não precisa estar no slide. Formato e exemplo em `references/roteiro.md`.

O usuário vai treinar e falar isto em voz alta, talvez nervoso. Imagine alguém que fala devagar e trava em frase comprida.

- **Frases curtas**, uma ideia por frase, até 15 palavras. Palavras do dia a dia; evite estrangeirismo, trava-língua e sigla que não esteja no slide.
- **Fale com a plateia:** comece por uma cena que ela reconhece. A fala explica o slide, não lê o slide.
- **Números arredondados na fala** ("quase 2 milhões"); o valor exato fica no slide.
- **Passagem natural:** a última frase chama a próxima pessoa pelo nome, com um gancho.
- **`se_travar`** (obrigatório): uma frase que salva o slide, ou o que ler nele.
- **`se_apertar`**: o que pular se o tempo estiver curto. Ponha nas falas mais longas.

**Divisão:** todos falam, com tempo parecido. Quem tem mais dificuldade recebe um trecho mais curto e concreto. Menos gente que slides: a mesma pessoa faz slides seguidos. Mais gente que slides: divida o slide em pontos naturais. Se o usuário disser quem fala o quê, siga.

**Ritmo:** `lento` (85 palavras por minuto), `tranquilo` (100, o padrão) e `normal` (120). O padrão já é mais devagar que uma conversa. Só use `normal` se disserem que a pessoa fala bem em público.

**Tempo:** o script soma falas, pausas e vídeo, e exige folga de 15% do limite (no mínimo 30 s) para imprevistos: em 5 minutos, o pitch é escrito para 4:15. Mire em cerca de 80 palavras por minuto disponível. Se o limite incluir perguntas da banca, desconte antes. Quando passar, corte texto; não troque o ritmo para a conta fechar.

```bash
python3 <pasta-da-skill>/pitch.py roteiro pitch.json
```

Corrija todo `ERRO` e avalie cada `AVISO`.

## 4. Criar o design

**Leia `references/design.md` antes de escolher qualquer cor.** Ele traz o processo completo; em resumo:

1. **Pesquise na internet** exemplos de slides de pitch do mesmo contexto do projeto (setor, público) e as tendências do ano. Faça isso em todo pitch: são essas referências que deixam o resultado atual e diferente do anterior. Leve princípios, não cópias.
2. Defina a direção em 5 linhas: atmosfera, paleta, letras, elemento dominante e o que se repete. `python3 <pasta-da-skill>/pitch.py direcao` sorteia ideias para sair do óbvio.
3. Produza as imagens antes dos slides: telas do produto, fotos ou cenas com acabamento. Evite ícone gigante, boneco e forma chapada como ilustração. Marca ou tecnologia usa o ícone oficial (`pitch.py icones`).
4. Monte o `.pptx` com um elemento dominante por slide e texto editável. Use a skill `pptx`, se existir, ou `pptxgenjs`/`python-pptx`.

Se o usuário tiver marca, pedir um estilo ou enviar um arquivo **dizendo para seguir o visual**, isso vale mais que as referências e o sorteio. Um arquivo enviado só como exemplo de conteúdo ou estrutura não define o design.

## 5. Conferir

```bash
pip install python-pptx      # se faltar
python3 <pasta-da-skill>/pitch.py finalizar pitch.json <nome>.pptx
```

Esse comando confere a quantidade de texto, o tamanho das letras e as margens, e grava as falas nas notas do apresentador.

Depois **converta em imagem e olhe cada slide** (LibreOffice para PDF, depois `pdftoppm`). Procure texto cortado ou sobreposto, contraste fraco, ícone que não combina, área vazia sem intenção, slides com a mesma composição e qualquer coisa com cara de amadora. Compare o acabamento com as imagens de `assets/exemplos/`, que servem de régua de qualidade e nunca de modelo a copiar. Refaça o slide que não ficaria bem ao lado delas. Leia as falas em sequência: slide e fala contam a mesma história?

## 6. Entregar

Envie o `.pptx`. Na resposta, nesta ordem:

1. uma frase sobre a direção de design, com os links das referências que a inspiraram;
2. o **roteiro completo**, como o comando `roteiro` imprime: as falas de cada pessoa e as tabelas de tempo por slide e por pessoa;
3. o que ficou fora por falta de informação e quais telas são ilustrativas, se houver;
4. por último, a **duração**: tempo previsto, limite e folga. Sugira ensaiar uma vez com cronômetro, porque o cálculo é uma estimativa.

Para mudar falas, pessoas ou tempo, edite o JSON e rode `finalizar` no mesmo `.pptx`; o design não muda. Se o usuário não gostar do visual, pesquise outras referências e mude a direção de verdade, não só a cor.
