---
name: canvas-pitch
description: Preenche o canvas de um projeto, hackathon ou pitch a partir do contexto da conversa e entrega um documento Word simples, em preto e branco, com cada tópico, suas perguntas e as respostas. Usa como padrão o Canvas de recorte de 8 blocos (problema, público, MVP, o que fica de fora, regra de decisão, segurança x facilidade, papéis e plano em três janelas), mas aceita qualquer outro canvas enviado em foto, PDF ou texto. Use sempre que o usuário chamar /canvas-pitch ou /canvas pitch, com ou sem texto depois, e também quando enviar a foto de um canvas para responder ou pedir para preencher, montar ou completar o canvas do grupo, mesmo sem citar a skill. Para os slides do pitch, use slide-pitch.
---

# /canvas-pitch [texto, foto ou arquivo]

Responde às perguntas de um canvas e entrega um `.docx` simples: título, tópicos, perguntas e respostas, em preto e branco. O `canvas.py` cuida de toda a formatação; seu trabalho é o conteúdo.

## 1. Reunir o contexto

- **Com texto, foto, arquivo ou link depois do comando:** essa é a fonte principal; a conversa completa o que faltar.
- **Só `/canvas-pitch`:** use a conversa inteira: ideia, decisões, código, integrantes, tempo.
- **Chat novo, sem contexto:** peça ao usuário, em uma mensagem curta, o problema ou desafio, a ideia de solução e os integrantes. Aceite do jeito que vier (texto solto, áudio transcrito, foto) e só então continue.

## 2. Escolher o canvas

- **Nenhum canvas enviado, ou enviado o Canvas de recorte:** copie `assets/canvas-de-recorte.json` e leia `references/canvas-de-recorte.md`, que explica o que cada bloco pede.
- **Outro canvas enviado:** ele manda. Monte o JSON com os blocos e as perguntas dele, na mesma ordem e com o mesmo texto. Não encaixe as perguntas no canvas padrão.

Se a foto já tiver respostas escritas à mão ou marcações, elas são decisões do grupo: preserve o sentido, corrija só a escrita e responda o resto de forma coerente com elas. Trecho ilegível vira pergunta, não palpite.

## 3. Responder

Separe dois tipos de lacuna:

| Tipo | Exemplos | O que fazer |
|---|---|---|
| **Fato ou decisão do grupo** | nomes, número do grupo, papel de cada pessoa, qual é a solução, números e pesquisas | Se o contexto não diz, pergunte. Nunca invente. |
| **Redação ou raciocínio** | resumir o problema em uma frase, descrever a pessoa afetada, escrever a regra em SE/E/ENTÃO, listar o que fica de fora | Escreva você, a partir da solução do grupo. Na entrega, diga quais respostas foram propostas suas. |

A diferença importa porque o grupo vai defender o canvas diante de um mentor: uma frase bem escrita ajuda, um fato inventado derruba.

**Como perguntar:** leia tudo antes, junte até 4 dúvidas e use a pergunta interativa (`AskUserQuestion` ou `ask_user_input_v0`; procure com `ToolSearch` se não aparecer), com opções concretas. Se não existir, pergunte na conversa com opções a, b, c. Faça uma única rodada sempre que der, porque canvas costuma ter poucos minutos. O que continuar sem resposta fica vazio no JSON: o documento sai com linhas para preencher à mão.

**Como escrever:**

- Português simples e direto, como o grupo falaria. Uma a três frases por pergunta, ou lista de até 5 itens curtos. É um canvas, não um relatório.
- Respostas concretas: "aposentada de 68 anos que usa o app para pagar contas" vale mais que "clientes em geral". Pessoa de exemplo é sempre fictícia; nunca use dados reais de clientes, senhas ou tokens.
- Os blocos precisam contar a mesma história. O MVP resolve o problema do bloco 1, a regra aparece na demonstração, o que fica de fora não reaparece no plano.
- Campos de mentor, assinatura e horário ficam sempre vazios: quem preenche é o mentor.

## 4. Gerar o Word

Salve o JSON fora da pasta da skill e rode:

```bash
python3 <pasta-da-skill>/canvas.py canvas.json -o canvas-<projeto>.docx
```

Requer `python-docx` (`pip install python-docx`). O script lista os campos vazios e aponta erros no JSON. Confira se cada vazio é intencional.

Formato do JSON:

```json
{
  "titulo": "Canvas de recorte",
  "subtitulo": "opcional",
  "cabecalho": [{"campo": "Nome do projeto", "resposta": "..."}],
  "blocos": [{"titulo": "Problema em uma frase", "itens": []}],
  "fechamento": {"titulo": "Aprovação do mentor", "itens": []}
}
```

Os blocos são numerados sozinhos. Cada item usa um destes formatos:

| Item | Resultado |
|---|---|
| `{"campo": "Quem", "resposta": "..."}` | rótulo e resposta na mesma linha |
| `{"pergunta": "...", "resposta": "..."}` | pergunta em negrito e resposta embaixo |
| `{"pergunta": "...", "resposta": ["...", "..."]}` | resposta em lista |
| `{"pergunta": "...", "opcoes": ["A", "B"], "marcadas": ["B"]}` | `( ) A  (X) B` |
| `{"pergunta": "...", "escala": {"de": "...", "ate": "...", "pontos": 5, "marca": 3}}` | escala com X; `marca` conta da esquerda, `null` deixa em branco |
| `{"tabela": {"colunas": ["Nome", "Papel"], "linhas": [["Ana", "Constrói"]]}}` | tabela com bordas simples |

`pergunta` é opcional na tabela, e `"linhas_vazias": 4` define quantas linhas em branco um campo vazio recebe (padrão 2).

O visual é fixo: preto no branco, sem cores, ícones, logotipos ou fundos. Só mude se o usuário pedir.

Se houver LibreOffice, converta para PDF e olhe as páginas antes de entregar. O canvas padrão preenchido cabe em 2 ou 3 páginas; passou disso, corte texto em vez de diminuir a letra.

## 5. Entregar

Envie o `.docx` pela ferramenta de arquivos do ambiente (`SendUserFile`, `present_files`) ou salve na pasta do projeto e diga onde ficou. Na conversa, em poucas linhas:

1. quais respostas foram propostas suas e o grupo precisa confirmar;
2. o que ficou em branco;
3. se o canvas pedir algo no papel (regra escrita à mão, foto, assinatura), lembre disso.

Não repita o canvas inteiro na conversa. Em pedidos de ajuste, altere o JSON e gere de novo, sem mexer nas outras respostas. Se o usuário editou o `.docx`, parta do arquivo dele.
