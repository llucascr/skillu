#!/usr/bin/env python3
"""Apoio da skill slide-pitch. O desenho dos slides é livre; este script cuida do resto.

  python3 pitch.py direcao                                   sorteia pontos de partida de design
  python3 pitch.py icones buscar calendar "piggy bank"       procura ícones (nomes em inglês)
  python3 pitch.py icones baixar lucide:calendar devicon:java --cor FFFFFF -o icones
  python3 pitch.py roteiro pitch.json                        confere falas e tempo e imprime o roteiro
  python3 pitch.py finalizar pitch.json pitch.pptx           confere os slides e grava as falas nas notas

"finalizar" requer python-pptx. O formato do JSON está em references/roteiro.md.
"""
import argparse, json, math, os, random, re, shutil, subprocess, sys, tarfile, unicodedata, urllib.parse, urllib.request
from pathlib import Path

BLOCOS = ["abertura", "solucao", "diferencial", "funcionamento", "mercado", "passos", "demonstracao"]
RITMOS = {"lento": 85, "tranquilo": 100, "normal": 120}  # palavras por minuto
PAUSA = 2          # segundos por fala: respirar e passar a palavra
ERROS, AVISOS = [], []


def erro(m): ERROS.append(m)
def aviso(m): AVISOS.append(m)
def mmss(s): return f"{int(s) // 60}:{int(s) % 60:02d}"


def dur(s):
    s = int(s)
    if s < 60: return f"{s} s"
    return f"{s // 60} min" + (f" {s % 60:02d} s" if s % 60 else "")


# ================================================================ tempo
def _centena(n):
    """Quantas palavras se fala para um número de 0 a 999 (335 = trezentos e trinta e cinco = 5)."""
    partes = (1 if n >= 100 else 0)
    r = n % 100
    if r: partes += 1 if r <= 20 or r % 10 == 0 else 3
    return max(1, partes + (1 if n > 100 and r else 0))


def _numero(n):
    total = 0
    while True:
        n, r = divmod(n, 1000)
        if r: total += _centena(r)
        if not n: return max(1, total)
        total += 1  # "mil", "milhões"


def palavras(t):
    """Palavras faladas: números, R$ e % contam como são ditos, não como são escritos."""
    total = 0
    for p in re.split(r"[\s—–/]+", t):
        if "R$" in p: total += 1
        if "%" in p: total += 2
        m = re.search(r"\d[\d.]*(?:,\d+)?", p)
        if m:
            inteiro, _, dec = m.group().partition(",")
            inteiro = inteiro.replace(".", "")
            total += _numero(int(inteiro)) if inteiro else 0
            if dec: total += 1 + _numero(int(dec))
        elif re.search(r"\w", p):
            total += 1
    return total


def folga_alvo(limite):
    """15% do limite, com pelo menos 30 s; em pitch muito curto, 20%."""
    return math.ceil(max(limite * .15, min(30, limite * .20)))


def planejar(d):
    """Calcula o tempo de cada fala e devolve (linhas, por_pessoa, total, limite, folga)."""
    pessoas = {}
    for p in d.get("apresentadores") or []:
        p = {"nome": p} if isinstance(p, str) else p
        r = p.get("ritmo", "tranquilo")
        ppm = r if isinstance(r, (int, float)) else RITMOS.get(r)
        if not ppm:
            erro(f'ritmo "{r}" de {p["nome"]} não existe; use {", ".join(RITMOS)} ou um número'); ppm = 100
        pessoas[p["nome"]] = {"ppm": ppm, "fala": 0, "slides": [], "palavras": 0}
    if not pessoas: erro('falta "apresentadores"')
    linhas, t = [], 0
    for i, s in enumerate(d["slides"], 1):
        falas = s.get("falas") or []
        if not falas: erro(f"slide {i} ({s.get('bloco')}): sem falas")
        for f in falas:
            q = f.get("quem")
            if q not in pessoas:
                erro(f'slide {i}: "{q}" não está em apresentadores'); continue
            if not f.get("texto"): erro(f"slide {i}: fala de {q} sem texto"); continue
            if not f.get("se_travar"): erro(f'slide {i}: falta "se_travar" na fala de {q}')
            n, p = palavras(f["texto"]), pessoas[q]
            est = n / p["ppm"] * 60 + PAUSA
            res = max(10, math.ceil(est / 5) * 5)
            linhas.append({"slide": i, "bloco": s["bloco"], "quem": q, "ini": t, "seg": res, "pal": n, "f": f})
            t += res
            p["fala"] += res; p["palavras"] += n
            if i not in p["slides"]: p["slides"].append(i)
            maximo = 18 if p["ppm"] <= 90 else 25
            for frase in re.split(r"(?<=[.!?:;])\s+", f["texto"]):
                if len(frase.split()) > maximo:
                    aviso(f'slide {i}, {q}: frase com {len(frase.split())} palavras (máximo {maximo}): "{frase[:55]}..."')
        x = s.get("depois")
        if x:
            linhas.append({"slide": i, "bloco": s["bloco"], "quem": None, "o_que": x["o_que"], "ini": t, "seg": x["segundos"]})
            t += x["segundos"]
    for n, p in pessoas.items():
        if not p["slides"]: erro(f"{n} não tem nenhuma fala")
    if len(pessoas) > 1:
        media = sum(p["fala"] for p in pessoas.values()) / len(pessoas)
        for n, p in pessoas.items():
            if p["fala"] and abs(p["fala"] - media) > max(10, media * .4):
                aviso(f"{n} fala {dur(p['fala'])} e a média é {dur(media)}: redistribua, se não foi pedido assim")
    lim = d.get("tempo_max_min")
    if not lim:
        return linhas, pessoas, t, None, max(30, math.ceil(t * .15))
    lim = round(lim * 60)
    alvo = folga_alvo(lim)
    if t > lim - alvo:
        m = sum(p["ppm"] for p in pessoas.values()) / max(1, len(pessoas))
        erro(f"tempo {dur(t)}, mas o máximo com folga é {dur(lim - alvo)} (limite {dur(lim)}, folga {dur(alvo)}): "
             f"corte cerca de {math.ceil((t - lim + alvo) / 60 * m)} palavras")
    elif t < (lim - alvo) * .7:
        aviso(f"tempo {dur(t)} é bem menor que os {dur(lim - alvo)} disponíveis: há espaço para mais conteúdo")
    mn = d.get("tempo_min_min")
    if mn and t < mn * 60: erro(f"tempo {dur(t)} é menor que o mínimo de {dur(mn * 60)}")
    return linhas, pessoas, t, lim, lim - t


# ================================================================ saídas
def passagem(linhas, i):
    """Quem fala depois da linha i."""
    prox = next((l for l in linhas[i + 1:] if l["quem"]), None)
    if i + 1 < len(linhas) and not linhas[i + 1]["quem"]: return f"Depois: {linhas[i + 1]['o_que']} ({dur(linhas[i + 1]['seg'])})."
    if not prox: return "Encerra a apresentação."
    if prox["quem"] == linhas[i]["quem"]: return f"Continua: {prox['quem']} apresenta também o próximo slide."
    return f"Passa para: {prox['quem']}."


def notas(linhas, n):
    b = []
    for i, l in enumerate(linhas):
        if l["slide"] != n: continue
        fim = l["ini"] + l["seg"]
        if not l["quem"]:
            b.append(f"{l['o_que'].upper()} · {mmss(l['ini'])} a {mmss(fim)} (até {dur(l['seg'])})"); continue
        f = l["f"]
        t = f"{l['quem'].upper()} · {mmss(l['ini'])} a {mmss(fim)} ({dur(l['seg'])})\n\n{f['texto']}\n\nSe travar: {f['se_travar']}"
        if f.get("se_apertar"): t += f"\nSe o tempo apertar: {f['se_apertar']}"
        b.append(t + "\n" + passagem(linhas, i))
    return "\n\n".join(b)


def resumo_tempo(total, limite, folga):
    if limite: return f"**Duração prevista: {dur(total)}.** Limite: {dur(limite)}. Folga: {dur(folga)}."
    return f"**Duração prevista: {dur(total)}.** Com folga, reserve {dur(total + folga)}."


def roteiro_md(d, linhas, pessoas, total, limite, folga):
    """Roteiro completo em Markdown, pronto para colar na conversa."""
    s = ["## Falas"]
    for i, l in enumerate(linhas):
        s.append(f"\n### Slide {l['slide']}: {d['slides'][l['slide'] - 1]['titulo']}\n\n**{l['quem'] or l['o_que']}** · "
                 f"{mmss(l['ini'])} a {mmss(l['ini'] + l['seg'])} ({dur(l['seg'])})")
        if not l["quem"]: continue
        f = l["f"]
        s.append("\n" + "\n".join("> " + p for p in f["texto"].split("\n")))
        s.append(f"\n- **Se travar:** {f['se_travar']}")
        if f.get("se_apertar"): s.append(f"- **Se o tempo apertar:** {f['se_apertar']}")
        s.append(f"- {passagem(linhas, i)}")
    s.append("\n## Tempo\n\n| Slide | Assunto | Quem | Horário | Tempo |\n|---|---|---|---|---|")
    for l in linhas:
        s.append(f"| {l['slide']} | {d['slides'][l['slide'] - 1]['titulo']} | {l['quem'] or l['o_que']} | "
                 f"{mmss(l['ini'])} a {mmss(l['ini'] + l['seg'])} | {dur(l['seg'])} |")
    s.append("\n| Pessoa | Slides | Tempo total |\n|---|---|---|")
    s += [f"| {n} | {', '.join(map(str, p['slides']))} | {dur(p['fala'])} |" for n, p in pessoas.items()]
    s.append("\n" + resumo_tempo(total, limite, folga))
    return "\n".join(s)


def nome_bloco(b):
    """Aceita o nome curto ou o da tabela do SKILL.md: "Demonstração da solução" -> demonstracao."""
    n = "".join(c for c in unicodedata.normalize("NFD", str(b).lower()) if not unicodedata.combining(c)).strip()
    if n.startswith("proximos passos"): return "passos"
    return next((x for x in BLOCOS if n.startswith(x)), n)


def carregar(arq):
    try: d = json.loads(Path(arq).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e: erro(str(e)); return None
    if not d.get("slides"): erro('falta "slides"'); return None
    for i, s in enumerate(d["slides"], 1):
        if not s.get("bloco") or not s.get("titulo"): erro(f'slide {i}: faltam "bloco" ou "titulo"')
    if ERROS: return None
    for s in d["slides"]: s["bloco"] = nome_bloco(s["bloco"])
    b = [s["bloco"] for s in d["slides"]]
    for x in b:
        if x not in BLOCOS + ["extra"]: erro(f'bloco "{x}" não existe; use {", ".join(BLOCOS)} ou extra')
    # um bloco pode ocupar mais de um slide seguido
    if [x for i, x in enumerate(b) if x != "extra" and (i == 0 or x != b[i - 1])] != BLOCOS:
        erro("a estrutura precisa ter os 7 blocos, nesta ordem: " + ", ".join(BLOCOS))
    elif b[0] != "abertura" or "extra" in b[b.index("passos"):]:
        erro("slides extras ficam entre a abertura e os próximos passos")
    return None if ERROS else d


# ================================================================ conferência dos slides
def formas(lista):
    for f in lista:
        yield f
        if f.shape_type == 6: yield from formas(f.shapes)


def conferir_slides(p, d):
    n = len(p.slides)
    if n != len(d["slides"]):
        erro(f"o .pptx tem {n} slides e o JSON tem {len(d['slides'])}"); return
    for i, s in enumerate(p.slides, 1):
        pal, miudo = 0, []
        graf = sum(b'<p:bg>' in x and b'<a:blip' in x.split(b'</p:bg>')[0] for x in (s.part.blob, s.slide_layout.part.blob))
        for f in s.shapes:
            if None in (f.left, f.top, f.width, f.height): continue
            tol = 20000
            sai = f.left < -tol or f.top < -tol or f.left + f.width > p.slide_width + tol or f.top + f.height > p.slide_height + tol
            if sai and f.has_text_frame and f.text_frame.text.strip():
                erro(f'slide {i}: texto fora do slide: "{f.text_frame.text[:40]}"')
        for f in formas(s.shapes):
            if f.shape_type in (13, 3, 5) or getattr(f, "has_chart", False) or (f.shape_type == 1 and not f.has_text_frame): graf += 1
            if f.shape_type == 1 and f.has_text_frame and not f.text_frame.text.strip(): graf += 1
            quadros = [f.text_frame] if f.has_text_frame else []
            if getattr(f, "has_table", False) and f.has_table:
                graf += 1; quadros = [c.text_frame for r in f.table.rows for c in r.cells]
            for q in quadros:
                pal += len(q.text.split())
                miudo += [r.text for a in q.paragraphs for r in a.runs if r.font.size and r.font.size.pt < 12 and r.text.strip()]
        if pal > 60: erro(f"slide {i}: {pal} palavras (máximo 60): o resto é fala, não slide")
        elif pal > 40: aviso(f"slide {i}: {pal} palavras; mire em até 40")
        if not graf: aviso(f"slide {i}: só tem texto; falta algo visual")
        if len(miudo) > 1 or any(len(m.split()) > 25 for m in miudo):
            aviso(f'slide {i}: letra menor que 12 pt em "{miudo[0][:40]}" (só a fonte dos dados pode)')


# ================================================================ direção de design
SORTEIO = {
    "Atmosfera": ["editorial, de revista", "tecnológica e escura, com luz", "suíça: grade rígida e muito branco", "calorosa e humana, com fotografia",
                  "produto em primeiro plano, estilo página de lançamento", "tipografia enorme como imagem", "sofisticada, quase monocromática", "energia de marca jovem, cor cheia"],
    "Cor de partida": ["vermelho-coral", "laranja queimado", "âmbar", "verde profundo", "verde-água", "azul elétrico", "violeta", "magenta", "vinho",
                       "areia e carvão", "preto e branco com uma cor"],
    "Fundos": ["claros, com um slide de cor cheia", "escuros, com um slide claro para respirar", "alternados: imagem, claro, cor, claro", "um só fundo claro do início ao fim",
               "imagem na abertura e no fim, lisos no meio"],
    "Elemento dominante": ["tela do produto, grande e recortada", "fotografia ou cena que ocupa o slide", "número gigante", "frase curta em letra enorme",
                           "um objeto do tema em 3D ou com profundidade", "gráfico limpo, com um único destaque"],
    "Composição": ["coluna estreita de texto e imagem sangrando pela borda", "título embaixo, imagem em cima", "blocos de tamanhos desiguais (bento)",
                   "texto pequeno em um canto e muito vazio", "divisão 40/60", "eixo central, um elemento por slide"],
    "Letra": ["sem serifa neutra, bem apertada", "serifada elegante nos títulos", "geométrica", "larga e pesada", "uma família só, contraste por tamanho"],
}


def direcao(semente=None):
    r = random.Random(semente)
    tres = {k: r.sample(v, 3) for k, v in SORTEIO.items()}
    print("| | A | B | C |\n|---|---|---|---|")
    for k, v in tres.items(): print(f"| {k} | {' | '.join(v)} |")
    print("\nUse para desempatar ou sair do óbvio. O tema e as referências pesquisadas valem mais que o sorteio.")


# ================================================================ ícones
COLECOES = {  # nome: (pacote npm, expressão que acha o SVG e o nome dele)
    "lucide": ("lucide-static", r"package/icons/([\w-]+)\.svg$"),
    "tabler": ("@tabler/icons", r"package/icons/outline/([\w-]+)\.svg$"),
    "tabler-cheio": ("@tabler/icons", r"package/icons/filled/([\w-]+)\.svg$"),
    "phosphor": ("@phosphor-icons/core", r"package/assets/regular/([\w-]+)\.svg$"),
    "phosphor-cheio": ("@phosphor-icons/core", r"package/assets/fill/([\w-]+)-fill\.svg$"),
    "phosphor-duotone": ("@phosphor-icons/core", r"package/assets/duotone/([\w-]+)-duotone\.svg$"),
    "marca": ("simple-icons", r"package/icons/([\w-]+)\.svg$"),
    "devicon": ("devicon", r"package/icons/([\w-]+)/\1-original\.svg$"),
}
CACHE = Path(os.environ.get("XDG_CACHE_HOME", Path.home() / ".cache")) / "slide-pitch"


def colecao(nome):
    """Baixa a coleção uma vez (registro do npm) e devolve nome -> svg."""
    arq = CACHE / f"{nome}.json"
    if arq.is_file(): return json.loads(arq.read_text(encoding="utf-8"))
    pac, exp = COLECOES[nome]
    CACHE.mkdir(parents=True, exist_ok=True)
    tgz = CACHE / (re.sub(r"\W+", "-", pac).strip("-") + ".tgz")
    if not tgz.is_file():
        url = "https://registry.npmjs.org/" + urllib.parse.quote(pac, safe="@") + "/latest"
        with urllib.request.urlopen(url, timeout=60) as r: alvo = json.load(r)["dist"]["tarball"]
        tmp = tgz.with_suffix(".parte")
        with urllib.request.urlopen(alvo, timeout=300) as r, open(tmp, "wb") as f: shutil.copyfileobj(r, f)
        tmp.replace(tgz)
    m = {}
    with tarfile.open(tgz) as t:
        for x in t:
            k = re.match(exp, x.name)
            if k and x.isfile(): m[k.group(1)] = t.extractfile(x).read().decode("utf-8", "replace")
            if x.isfile() and x.name == "package/data/simple-icons.json" and nome == "marca":
                dados = json.load(t.extractfile(x)); dados = dados if isinstance(dados, list) else dados["icons"]
                m["_cores"] = {re.sub(r"[^a-z0-9]", "", i["title"].lower()): i["hex"] for i in dados}
    arq.write_text(json.dumps(m), encoding="utf-8")
    return m


def buscar(termos):
    for t in termos:
        print(f"\n{t}:")
        ps = t.lower().split()
        for c in COLECOES:
            try: nomes = [n for n in colecao(c) if n != "_cores"]
            except OSError as e: print(f"  {c}: sem acesso ({e})"); continue
            a = sorted((n for n in nomes if all(p in n for p in ps)), key=lambda n: (n != t.lower().replace(" ", "-"), not set(ps) <= set(n.split("-")), len(n)))
            if a: print(f"  {c}: {', '.join(a[:8])}")


def rasterizar(svg, png, tam=1024):
    if shutil.which("rsvg-convert"):
        return subprocess.run(["rsvg-convert", "-w", str(tam), "-h", str(tam), "-a", str(svg), "-o", str(png)]).returncode == 0
    try: import cairosvg
    except (ImportError, OSError): return False
    cairosvg.svg2png(url=str(svg), write_to=str(png), output_width=tam, output_height=tam); return True


def baixar(itens, cor, pasta):
    if not re.fullmatch(r"#?[0-9A-Fa-f]{6}", cor or "000000"): erro(f"cor inválida: {cor}"); return
    pasta = Path(pasta); pasta.mkdir(parents=True, exist_ok=True)
    for it in itens:
        c, _, n = it.partition(":")
        if c not in COLECOES or not n: erro(f'"{it}": use colecao:nome, com {", ".join(COLECOES)}'); continue
        try: m = colecao(c)
        except OSError as e: erro(f"{c}: sem acesso ({e})"); continue
        if n not in m or n == "_cores": erro(f"{it}: não existe; use icones buscar"); continue
        svg = m[n]
        if c != "devicon":  # devicon já vem nas cores oficiais
            oficial = m.get("_cores", {}).get(n) if c == "marca" else None
            hexa = "#" + (cor or oficial or "000000").lstrip("#")
            svg = svg.replace("currentColor", hexa)
            if c == "marca" or c.startswith("phosphor"): svg = re.sub(r"<svg\b(?![^>]*fill=\"#)", f'<svg fill="{hexa}"', re.sub(r'(<svg[^>]*) fill="[^"]*"', r"\1", svg, count=1), count=1)
        a = pasta / f"{c}-{n}.svg"; a.write_text(svg, encoding="utf-8")
        ok = rasterizar(a, a.with_suffix(".png"))
        print(a.with_suffix(".png") if ok else f"{a} (sem PNG: pip install cairosvg)")


# ================================================================ comandos
def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = a.add_subparsers(dest="cmd", required=True)
    x = s.add_parser("direcao"); x.add_argument("--semente")
    x = s.add_parser("icones"); x.add_argument("acao", choices=["buscar", "baixar"]); x.add_argument("itens", nargs="+")
    x.add_argument("--cor"); x.add_argument("-o", "--saida", default="icones")
    x = s.add_parser("roteiro"); x.add_argument("json")
    x = s.add_parser("finalizar"); x.add_argument("json"); x.add_argument("pptx")
    o = a.parse_args()
    saida = ""
    if o.cmd == "direcao": direcao(o.semente)
    elif o.cmd == "icones":
        if o.acao == "buscar": buscar(o.itens)
        else: baixar(o.itens, o.cor, o.saida)
    else:
        d = carregar(o.json)
        if d:
            linhas, pessoas, total, limite, folga = planejar(d)
            saida = roteiro_md(d, linhas, pessoas, total, limite, folga)
            if o.cmd == "finalizar":
                try: from pptx import Presentation
                except ImportError: print("ERRO falta a biblioteca: pip install python-pptx"); return 1
                p = Presentation(o.pptx)
                conferir_slides(p, d)
                if not ERROS:
                    for i, sl in enumerate(p.slides, 1): sl.notes_slide.notes_text_frame.text = notas(linhas, i)
                    p.save(o.pptx)
                    saida = f"Falas gravadas nas notas de {o.pptx}"
    for m in dict.fromkeys(AVISOS): print("AVISO " + m)
    for m in dict.fromkeys(ERROS): print("ERRO " + m)
    if saida: print("\n" + saida)
    return 1 if ERROS else 0


if __name__ == "__main__":
    sys.exit(main())
