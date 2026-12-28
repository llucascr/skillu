# Formato do JSON

```json
{
  "titulo": "Nome do sistema · resumo técnico",
  "nos": [], "ligacoes": [], "grupos": [], "notas": [],
  "rodape": {}, "legenda": {}, "espaco": {}
}
```

Só `titulo` e `nos` são obrigatórios.

## nos

| Campo | Uso |
|---|---|
| `id` | identificador único, usado nas ligações |
| `titulo` | nome do componente; `\n` quebra a linha |
| `texto` | linha de apoio em cinza: porta, versão, tabela, responsabilidade |
| `coluna`, `linha` | posição na grade, a partir de 0; aceita frações (`1.5`) |
| `icone` | ícone oficial (`"postgresql"`, `"lambda"`, `"spring boot"`) ou caminho de um `.svg` |
| `tipo` | veja abaixo; o padrão é `icone` quando há `icone`, senão `modulo` |
| `destaque` | `true` pinta o módulo de amarelo; use em um só |

Tipos:

- `icone`: ícone oficial grande com o nome embaixo.
- `modulo`: caixa cinza empilhada, para módulos e serviços da aplicação. Com `icone`, mostra-o pequeno dentro da caixa.
- Símbolos genéricos: `ator`, `tabela`, `banco`, `arquivo`, `terminal`, `menu`, `hexagono` (núcleo da aplicação), `navegador`, `celular`, `servidor`, `fila`, `nuvem`, `engrenagem`, `relogio` (agendamento), `cadeado`, `email`, `api`, `codigo`, `cache`.

## ligacoes

| Campo | Uso |
|---|---|
| `de`, `para` | ids dos nós |
| `rotulo` | texto curto, até cerca de 20 caracteres |
| `estilo` | `"tracejada"` para assíncrono ou evento |
| `duplo` | `true` põe seta nas duas pontas |
| `saida`, `entrada` | força o lado: `direita`, `esquerda`, `cima`, `baixo`. Use só se o traçado automático não ficar bom |

Ligações com a mesma origem ou o mesmo destino se juntam em um tronco comum quando têm o mesmo estilo.

## grupos

Contorno tracejado para cluster, VPC, Docker Compose ou camada: `{"id": "vpc", "titulo": "VPC", "icone": "vpc", "nos": ["api", "privada"]}`. Em `nos` entram ids de nós ou de outros grupos. Os membros precisam ser vizinhos na grade, sem nós de fora no meio.

## notas

Quadros laterais para regras que não são componentes: `{"titulo": "...", "texto": "...", "estilo": "cinza", "icone": "junit"}`. `estilo`: `branca` (padrão), `cinza` ou `tracejada`. Para um símbolo genérico, use `simbolo` no lugar de `icone`. A posição é automática.

## rodape

`{"icones": ["java", "docker"], "titulo": "Java 21", "texto": "· Spring Boot 3 · PostgreSQL 16"}`

## legenda

Aparece sozinha quando há linha tracejada. Para mudar os textos: `{"solida": "HTTP", "tracejada": "evento"}`. Para esconder: `false`.

## espaco

Distância mínima em px: `{"coluna": 140, "linha": 80}`. Padrão: 100 entre colunas; 50 entre linhas, ou 90 quando há grupos.

## Mensagens comuns

| Mensagem | O que fazer |
|---|---|
| nós sobrepostos ou colados | mude `linha`/`coluna` de um deles |
| nó cai dentro do grupo | tire o nó do meio dos membros ou inclua-o no grupo |
| rótulo não coube | encurte ou aumente `espaco.coluna` |
| sem caminho livre | remova `saida`/`entrada` ou afaste os nós |
| cruzamento de linhas | troque a ordem das linhas; um ou dois cruzamentos são aceitáveis |
