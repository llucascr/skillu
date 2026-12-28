# Formato do pitch.json

Guarda só o que será falado. O desenho dos slides fica no `.pptx`.

```json
{
  "tempo_max_min": 5,
  "apresentadores": [
    {"nome": "Ana"},
    {"nome": "Bruno", "ritmo": "lento"}
  ],
  "slides": [
    {
      "bloco": "abertura",
      "titulo": "Nome do projeto",
      "falas": [
        {
          "quem": "Ana",
          "texto": "Só o que a pessoa diz. A última frase chama o Bruno.",
          "se_travar": "Uma frase que resume o slide.",
          "se_apertar": "O que pular."
        }
      ]
    }
  ]
}
```

| Campo | Obrigatório | O que é |
|---|---|---|
| `apresentadores` | sim | `nome` e `ritmo`: `lento`, `tranquilo` (padrão), `normal` ou um número de palavras por minuto |
| `slides` | sim | um item por slide do `.pptx`, na mesma ordem |
| `bloco` | sim | `abertura`, `solucao`, `diferencial`, `funcionamento`, `mercado`, `passos`, `demonstracao` ou `extra`. O mesmo bloco pode se repetir em slides seguidos |
| `titulo` | sim | aparece nas tabelas de tempo |
| `falas` | sim | mais de uma fala = mais de uma pessoa no mesmo slide. Só `se_apertar` é opcional |
| `depois` | não | `{"o_que": "Vídeo", "segundos": 45}`: algo que ocupa tempo depois das falas |
| `tempo_max_min` | não | limite em minutos (aceita `7.5`). Sem ele, só informa a duração |
| `tempo_min_min` | não | duração mínima, se exigida |

O script calcula sozinho o horário, o tempo e o "Passa para".
