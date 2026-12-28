# canvas-pitch

Responde às perguntas de um canvas de projeto ou pitch e entrega um documento Word simples, em preto e branco, com os tópicos, as perguntas e as respostas.

**Uso:** `/canvas-pitch` usa o contexto da conversa; `/canvas-pitch <texto, foto ou arquivo>` usa o que você enviar. Em um chat novo, o Claude pede o problema, a ideia e os integrantes.

**Canvas padrão:** Canvas de recorte, com 8 blocos: problema, público, MVP, o que fica de fora, regra de decisão, segurança x facilidade, papéis e plano em três janelas. Se você enviar outro canvas, ele segue as perguntas desse outro.

**O que ele não inventa:** nomes, papéis, números e decisões do grupo. O que faltar, ele pergunta; o que continuar sem resposta sai com linhas para preencher à mão.

**Script de apoio:** `canvas.py` transforma um JSON no `.docx`. Também roda sozinho:

```bash
python3 canvas.py assets/exemplos/feiraperto.json -o feiraperto.docx
```

Requer Python 3.8+ e `python-docx`.

## Exemplo

Projeto e pessoas fictícios.

![Exemplo](assets/exemplos/feiraperto.png)
