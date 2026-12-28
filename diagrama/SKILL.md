---
name: diagrama
description: Cria diagramas técnicos de aplicações (arquitetura, componentes, infraestrutura, fluxo de dados, integrações) em um estilo fixo e sóbrio - moldura com título, linhas retas, módulos em cinza e ícones oficiais das tecnologias - e entrega PNG e SVG. Use sempre que o usuário chamar /diagrama, com ou sem texto depois, e também quando pedir para desenhar, diagramar ou visualizar a arquitetura de um sistema, serviço, repositório ou fluxo técnico, mesmo sem citar a skill.
---

# /diagrama [descrição]

Desenha um diagrama **técnico da aplicação** no estilo de `assets/exemplos/`. Você descreve o sistema em um JSON; o `gerar.py` posiciona, traça as linhas, busca os ícones oficiais e gera SVG e PNG. Não desenhe o SVG à mão nem use Mermaid ou outra ferramenta: o gerador é o que mantém todos os diagramas com a mesma cara.

## 1. Descobrir o que desenhar

- **Com texto, arquivo ou link depois do comando:** essa é a fonte principal; a conversa completa o que faltar.
- **Só `/diagrama`:** use a conversa. Se ela for sobre um projeto acessível, leia o que prova a arquitetura (README, `docker-compose`, `pom.xml`/`package.json`, configurações, rotas, migrations, IaC).
- **Sem nenhum contexto:** pergunte em uma frase qual sistema desenhar.

Desenhe só o que a fonte sustenta. Componente inventado em diagrama técnico engana quem lê; se algo importante for suposição, diga isso na resposta. Nunca coloque senhas, tokens ou endereços internos sensíveis no desenho.

O foco é técnico: quem chama, por qual protocolo, qual módulo, onde os dados ficam. Mesmo que o pedido venha em linguagem de negócio, traduza para componentes, tabelas, filas e integrações. Nomes, portas, tópicos e versões reais valem mais que descrições genéricas.

## 2. Escrever o JSON

Leia `references/formato.md` e o exemplo mais próximo em `assets/exemplos/`:

| Exemplo | Serve para |
|---|---|
| `monolito-console.json` | monólito, módulos internos, tabelas (é a referência do estilo) |
| `microsservicos-eventos.json` | serviços, gateway, filas, cluster |
| `nuvem-aws.json` | infraestrutura em nuvem, grupos aninhados |

Decisões de composição:

- **Fluxo da esquerda para a direita:** atores → entrada (menu, web, gateway) → aplicação → módulos → dados. Uma coluna por camada.
- **Alinhe quem se liga.** Módulo e sua tabela na mesma linha geram uma seta reta. Quem distribui para vários fica no meio deles (`"linha": 1.5` é válido).
- **8 a 16 nós.** Acima de 20, agrupe ou proponha dois diagramas (visão geral e detalhe).
- **Texto curto:** título de até 3 palavras e uma linha de apoio. Explicação maior vira nota (no máximo 3).
- **Rótulo na seta só quando informa algo:** protocolo, evento, operação. Setas óbvias ficam sem.

## 3. Ícones oficiais

Toda tecnologia que tem ícone oficial aparece com ele: linguagem, framework, banco, fila, nuvem, ferramenta. Símbolo genérico é só para o que não tem marca (ator, tabela, arquivo, menu, API interna).

- Confira os nomes antes: `python3 gerar.py --icones postgres kafka "spring boot"`.
- Há cerca de 300 na skill; os demais são baixados sozinhos do Devicon, do Simple Icons e do pacote de ícones da AWS.
- Não encontrou? Se houver um SVG oficial da marca à mão, passe o caminho em `"icone"`. Senão, use um símbolo genérico e avise o usuário. Não desenhe um logotipo imitado.
- Módulo interno escrito em uma tecnologia: `"tipo": "modulo"` com `"icone"`, para o ícone ficar pequeno dentro da caixa. Se todos usam a mesma, coloque-a só no nó principal ou no rodapé, em vez de repetir.

## 4. Gerar e conferir

```bash
python3 <pasta-da-skill>/gerar.py <nome>.json -o <pasta-de-saida>
```

Só precisa de Python 3.8+. O PNG usa o que houver na máquina: `rsvg-convert`, Chrome/Edge/Brave ou `cairosvg`.

1. Corrija todo `ERRO` (o comando termina com código 1) e avalie cada `AVISO`. Quase sempre basta mover `linha`/`coluna`; `espaco` é o segundo recurso.
2. **Abra o PNG e olhe.** Procure texto cortado, linha que dá volta, seta ambígua, área vazia grande e componente que contradiz a fonte. Ajuste o JSON e gere de novo.

## 5. Entregar

Mostre o PNG e entregue também o SVG e o JSON (com ele dá para pedir mudanças depois). Se o pedido foi sobre um repositório aberto, salve onde ficam os documentos dele (por exemplo `docs/`). Responda em uma ou duas frases: o que o diagrama mostra e o que foi suposição. Para alterar um diagrama, edite o JSON existente em vez de recomeçar.

## Estilo

O gerador já aplica tudo isto; não edite cores nem peça variações fora do padrão, a não ser que o usuário peça.

- Fundo branco, moldura fina com o título em uma barra cinza, rodapé com a stack.
- Linhas retas de 90°, finas e cinza-escuras, com seta pequena. Tracejada = assíncrono, com legenda automática.
- Módulos em caixa cinza com sombra sólida deslocada. Sem gradiente, sem canto arredondado, sem sombra desfocada.
- Cor só nos ícones oficiais, no azul dos símbolos genéricos e no amarelo dos bancos genéricos e de **um** módulo em destaque (o diferencial do sistema), quando houver.
- Textos no idioma do usuário.
