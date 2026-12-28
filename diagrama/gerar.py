#!/usr/bin/env python3
"""Gera um diagrama técnico (SVG + PNG) a partir de um JSON.

  python3 gerar.py diagrama.json [-o pasta] [--sem-png]
  python3 gerar.py --icones kafka        procura um ícone oficial
  python3 gerar.py --simbolos            lista os símbolos genéricos

Só usa a biblioteca padrão. O formato do JSON está em references/formato.md.
"""
import argparse, difflib, heapq, html, json, math, os, re, shutil
import subprocess, sys, tarfile, tempfile, unicodedata, urllib.request
from pathlib import Path

AQUI = Path(__file__).resolve().parent
ICONES = json.loads((AQUI / "assets" / "icones.json").read_text(encoding="utf-8"))  # nome -> svg
CACHE = Path(os.environ.get("XDG_CACHE_HOME", Path.home() / ".cache")) / "diagrama"

# ---------------------------------------------------------------- estilo
TINTA, TEXTO, SUAVE = "#333333", "#1A1A1A", "#555555"
CINZA, SOMBRA = "#F3F3F3", "#DDDDDD"
AZUL, AZUL_T = "#2D6FDF", "#1F4FAE"
AMARELO, AMARELO_T = "#FFF1CC", "#B08A2E"
FONTE = "Helvetica, Arial, 'Liberation Sans', sans-serif"
G = 10  # passo da malha, em px

# ---------------------------------------------------------------- texto
_L = dict(zip(" !\"#$%&'()*+,-./0123456789:;<=>?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[\\]^_`abcdefghijklmnopqrstuvwxyz{|}~", [
    278,278,355,556,556,889,667,191,333,333,389,584,278,333,278,278] + [556]*10 + [278,278,584,584,584,556,1015,
    667,667,722,722,667,611,778,722,278,500,667,556,833,722,778,667,778,722,667,611,722,667,944,667,667,611,
    278,278,278,469,556,333,556,556,500,556,556,278,556,556,222,222,500,222,833,556,556,556,556,333,500,278,
    556,500,722,500,500,500,334,260,334,584]))


def largura(t, tam, negrito=False):
    t = unicodedata.normalize("NFD", t)
    n = sum(_L.get(c, 556) for c in t if not unicodedata.combining(c))
    return n * tam / 1000 * (1.07 if negrito else 1)


def quebrar(t, tam, maximo, negrito=False):
    saida = []
    for par in str(t).split("\n"):
        linha = ""
        for p in par.split():
            nova = f"{linha} {p}".strip()
            if linha and largura(nova, tam, negrito) > maximo:
                saida.append(linha)
                linha = p
            else:
                linha = nova
        saida.append(linha)
    return [s for s in saida if s]


def texto(x, y, t, tam=13, negrito=False, cor=TEXTO, anc="middle"):
    peso = ' font-weight="700"' if negrito else ""
    return (f'<text x="{x:g}" y="{y:g}" font-size="{tam}" fill="{cor}" text-anchor="{anc}"'
            f'{peso}>{html.escape(t, quote=False)}</text>')


# ---------------------------------------------------------------- ícones
APELIDOS = {
    "postgres": "postgresql", "pg": "postgresql", "k8s": "kubernetes", "kafka": "apachekafka",
    "airflow": "apacheairflow", "spark": "apachespark", "node": "nodejs", "node.js": "nodejs",
    "deno": "denojs", "js": "javascript", "ts": "typescript", "golang": "go", "c#": "csharp",
    "c++": "cplusplus", ".net": "dotnetcore", "dotnet": "dotnetcore", "next": "nextjs", "next.js": "nextjs",
    "nuxt": "nuxtjs", "vue": "vuejs", "nest": "nestjs", "vitejs": "vite", "spring-boot": "springboot",
    "spring-security": "springsecurity", "aws": "amazonwebservices", "gcp": "googlecloud",
    "google-cloud": "googlecloud", "traefik": "traefikproxy", "loki": "grafanaloki",
    "jaeger": "jaegertracing", "otel": "opentelemetry", "sqlserver": "microsoftsqlserver",
    "sql-server": "microsoftsqlserver", "mongo": "mongodb", "elastic": "elasticsearch",
    "flink": "apacheflink", "github-actions": "githubactions", "sonar": "sonarqube",
    "cypress": "cypressio", "tailwind": "tailwindcss", "html": "html5", "css": "css3",
    "openid": "oauth", "oauth2": "oauth", "bigquery": "googlebigquery", "pubsub": "googlepubsub",
    "windows": "windows11", "cloud-run": "cloudrun", "react-native": "react", "discordjs": "discord",
    "workers": "cloudflareworkers", "postgres-sql": "postgresql", "fly": "flydotio",
    "react-query": "reactquery", "tanstack-query": "reactquery", "mcp": "modelcontextprotocol",
}
for _s in ("lambda sqs sns ses s3 ec2 rds aurora ecs eks ecr fargate cloudfront route53 cognito cloudwatch "
           "eventbridge step-functions elb vpc iam kms secrets-manager elasticache redshift athena glue kinesis "
           "msk opensearch bedrock sagemaker cloudformation cloudtrail api-gateway").split():
    APELIDOS.setdefault(_s, "aws-" + _s)

NPM = {"simple-icons": "16.42.0", "devicon": "2.18.0", "aws-icons": "3.3.0"}


def _norm(n):
    n = unicodedata.normalize("NFD", n.strip().lower())
    n = "".join(c for c in n if not unicodedata.combining(c))
    return re.sub(r"[\s_]+", "-", n)


def _http(url, limite):
    req = urllib.request.Request(url, headers={"User-Agent": "diagrama-skill"})
    with urllib.request.urlopen(req, timeout=limite) as r:
        return r.read()


def _pacote(nome):
    arq = CACHE / f"{nome}-{NPM[nome]}.tgz"
    if not arq.exists():
        CACHE.mkdir(parents=True, exist_ok=True)
        dados = _http(f"https://registry.npmjs.org/{nome}/-/{nome}-{NPM[nome]}.tgz", 180)
        tmp = arq.with_suffix(".parcial")
        tmp.write_bytes(dados)
        tmp.replace(arq)
    return tarfile.open(arq)


def _baixar(n):
    """Procura o ícone oficial fora da skill: CDN primeiro, pacotes npm depois."""
    dev = "https://cdn.jsdelivr.net/gh/devicons/devicon@v2.17.0/icons"
    simples = n.replace("-", "").replace(".", "dot")
    if not n.startswith("aws-"):
        for url in (f"{dev}/{n}/{n}-original.svg", f"{dev}/{n}/{n}-plain.svg",
                    f"https://cdn.simpleicons.org/{simples}"):
            try:
                t = _http(url, 6).decode("utf-8")
                if "<svg" in t:
                    return t
            except Exception:
                pass
        try:
            with _pacote("simple-icons") as p:
                t = p.extractfile(f"package/icons/{simples}.svg").read().decode()
                idx = p.extractfile("package/index.mjs").read().decode()
                m = (re.search(r'slug:"%s".{0,4000}?hex:"([0-9A-Fa-f]{6})"' % re.escape(simples), idx, re.S))
                return t.replace("<svg ", f'<svg fill="#{m.group(1) if m else "333333"}" ', 1)
        except Exception:
            pass
        try:
            with _pacote("devicon") as p:
                nomes = set(p.getnames())
                for v in ("original", "plain", "line"):
                    c = f"package/icons/{n}/{n}-{v}.svg"
                    if c in nomes:
                        return p.extractfile(c).read().decode()
        except Exception:
            pass
        return None
    alvo = re.sub(r"[^a-z0-9]", "", n[4:])
    try:
        with _pacote("aws-icons") as p:
            nomes = [x for x in p.getnames() if "/architecture-service/" in x]
            base = {re.sub(r"^(amazon|aws)", "", Path(x).stem.lower()): x for x in nomes}
            c = base.get(alvo) or next((v for k, v in sorted(base.items(), key=lambda i: len(i[0]))
                                        if alvo in k), None)
            return p.extractfile(c).read().decode() if c else None
    except Exception:
        return None


def nomes_icones():
    return sorted(ICONES)


def achar_icone(nome, base=None, rede=True):
    if str(nome).lower().endswith(".svg"):
        p = Path(nome).expanduser()
        p = p if p.is_absolute() else (base or Path(".")) / p
        return p.read_text(encoding="utf-8") if p.exists() else None
    n = _norm(nome)
    cands = [n, APELIDOS.get(n, ""), n.replace("-", ""), APELIDOS.get(n.replace("-", ""), "")]
    for c in filter(None, cands):
        if c in ICONES:
            return ICONES[c]
    for c in filter(None, cands):
        arq = CACHE / "icones" / f"{c}.svg"
        if re.fullmatch(r"[a-z0-9.\-]+", c) and arq.exists():
            return arq.read_text(encoding="utf-8")
    if not rede:
        return None
    for c in dict.fromkeys(filter(None, reversed(cands))):
        if not re.fullmatch(r"[a-z0-9.\-]+", c):
            continue
        t = _baixar(c)
        if t:
            (CACHE / "icones").mkdir(parents=True, exist_ok=True)
            (CACHE / "icones" / f"{c}.svg").write_text(t, encoding="utf-8")
            return t
    return None


_seq = 0


def embutir(svg, x, y, w, h):
    """Coloca um SVG externo dentro do diagrama sem conflito de ids e classes."""
    global _seq
    _seq += 1
    pre = f"i{_seq}_"
    svg = re.sub(r"<\?xml.*?\?>|<!--.*?-->|<!DOCTYPE.*?>|<script.*?</script>|<title>.*?</title>|<metadata.*?</metadata>",
                 "", svg, flags=re.S)
    svg = re.sub(r"\son\w+\s*=\s*(\"[^\"]*\"|'[^']*')", "", svg)
    svg = re.sub(r"\s(?:sodipodi|inkscape):[\w-]+=\"[^\"]*\"|<sodipodi:.*?(?:/>|</sodipodi:[\w-]+>)", "", svg, flags=re.S)
    m = re.search(r"<svg\b([^>]*)>(.*)</svg>", svg, re.S)
    attrs, corpo = m.group(1), m.group(2)
    vb = re.search(r'viewBox="([^"]+)"', attrs)
    if vb:
        vb = vb.group(1)
    else:
        d = [re.search(r'\b%s="([\d.]+)' % k, attrs) for k in ("width", "height")]
        vb = f"0 0 {d[0].group(1) if d[0] else 24} {d[1].group(1) if d[1] else 24}"
    corpo = re.sub(r'\bid="([^"]+)"', rf'id="{pre}\1"', corpo)
    corpo = re.sub(r"url\((['\"]?)#([^)'\"]+)\1\)", rf"url(#{pre}\2)", corpo)
    corpo = re.sub(r'href="#([^"]+)"', rf'href="#{pre}\1"', corpo)
    if "<style" in corpo:
        corpo = re.sub(r'class="([^"]+)"',
                       lambda k: 'class="' + " ".join(pre + c for c in k.group(1).split()) + '"', corpo)
        corpo = re.sub(r"(<style[^>]*>)(.*?)(</style>)",
                       lambda k: k.group(1) + re.sub(r"\.([A-Za-z_][\w-]*)(?=[^{}]*\{)", rf".{pre}\1", k.group(2)) + k.group(3),
                       corpo, flags=re.S)
    ns = "".join(f" {k}" for k in re.findall(r'xmlns:\w+="[^"]+"', attrs))
    pint = "".join(f" {k}" for k in re.findall(
        r'\b(?:fill|stroke|fill-rule|clip-rule|stroke-width|stroke-linecap|stroke-linejoin|style)="[^"]*"', attrs))
    return (f'<svg x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" viewBox="{vb}" '
            f'overflow="hidden"{ns}{pint}>{corpo}</svg>')


# ---------------------------------------------------------------- símbolos genéricos (caixa 64x64, centro em 0,0)
def _tr(corpo, cor=TINTA, larg=1.5, fundo="none"):
    return f'<g fill="{fundo}" stroke="{cor}" stroke-width="{larg}" stroke-linejoin="round" stroke-linecap="round">{corpo}</g>'


def _cil(w, h, e, f=AMARELO, t=AMARELO_T):
    a, b = -h / 2 + e, h / 2 - e
    return _tr(f'<path d="M{-w/2} {a}V{b}A{w/2} {e} 0 0 0 {w/2} {b}V{a}"/><ellipse cx="0" cy="{a}" rx="{w/2}" ry="{e}"/>'
               f'<path fill="none" d="M{-w/2} {a+h*.22:g}A{w/2} {e} 0 0 0 {w/2} {a+h*.22:g}"/>', t, 1.5, f)


_DENTES = "".join(f'<path d="M0 -21V-28" transform="rotate({a})"/>' for a in range(0, 360, 45))
SIMBOLOS = {
    "ator": _tr('<circle cx="0" cy="-19" r="8"/><path d="M0 -11V8M-15 -5H15M0 8L-10 23M0 8L10 23"/>', TEXTO, 1.7),
    "tabela": _tr(f'<rect x="-28" y="-22" width="56" height="44" rx="2" fill="#fff"/>'
                  f'<path d="M-28 -11V-20A2 2 0 0 1 -26 -22H26A2 2 0 0 1 28 -20V-11Z" fill="{AZUL}"/>'
                  '<path d="M-28 0H28M-28 11H28M-9 -11V22M9 -11V22" stroke-width="1.2"/>', AZUL_T, 1.4),
    "banco": _cil(68, 62, 9),
    "arquivo": _tr('<path d="M-20 -26H8L20 -14V26H-20Z"/><path fill="none" d="M8 -26V-14H20"/>'
                   '<path d="M-12 -2H12M-12 5H12M-12 12H4" stroke="#666" stroke-width="1.2"/>', TEXTO, 1.5, "#fff"),
    "terminal": f'<rect x="-30" y="-25" width="60" height="42" rx="4" fill="#2B2B2B"/>'
                + _tr('<path d="M0 17V24M-9 25H9"/>', TEXTO, 2)
                + _tr('<path d="M-20 -14L-13 -7L-20 0M-8 1H4"/>', "#fff", 2),
    "menu": _tr('<path fill="none" d="M0 -12V0M-22 9V0H22V9M0 0V9" stroke-width="1.8"/><rect x="-12" y="-24" width="24" height="12"/>'
                '<rect x="-30" y="9" width="16" height="12"/><rect x="-8" y="9" width="16" height="12"/>'
                '<rect x="14" y="9" width="16" height="12"/>', AZUL_T, 1, "#2F7DE1"),
    "hexagono": _tr('<path d="M0 -34L31 -17V17L0 34L-31 17V-17Z"/>', AZUL_T, 1.4, AZUL)
                + '<circle r="11" fill="none" stroke="#fff" stroke-width="2.6"/><circle r="4" fill="#fff"/>',
    "navegador": _tr(f'<rect x="-30" y="-23" width="60" height="46" rx="3" fill="#fff"/>'
                     f'<path d="M-30 -11V-20A3 3 0 0 1 -27 -23H27A3 3 0 0 1 30 -20V-11Z" fill="{AZUL}"/>', AZUL_T, 1.4)
                 + '<g fill="#fff"><circle cx="-23" cy="-17" r="2"/><circle cx="-16" cy="-17" r="2"/><circle cx="-9" cy="-17" r="2"/></g>',
    "celular": _tr('<rect x="-16" y="-29" width="32" height="58" rx="5"/><path d="M-16 -20H16M-16 18H16"/>'
                   f'<circle cx="0" cy="23.5" r="1.6" fill="{TEXTO}"/>', TEXTO, 1.6, "#fff"),
    "servidor": _tr("".join(f'<rect x="-27" y="{y}" width="54" height="15" rx="2"/>' for y in (-25, -7.5, 10)), AZUL_T, 1.4, "#fff")
                + "".join(f'<circle cx="-19" cy="{y}" r="2.4" fill="{AZUL}"/><path d="M-6 {y}H19" stroke="{AZUL_T}" stroke-width="1.4"/>'
                          for y in (-17.5, 0, 17.5)),
    "fila": _tr(f'<rect x="-32" y="-14" width="64" height="28" rx="3" fill="#fff"/>'
                f'<rect x="-26" y="-8" width="11" height="16" fill="{AZUL}"/><rect x="-10" y="-8" width="11" height="16" fill="{AZUL}"/>'
                f'<rect x="6" y="-8" width="11" height="16" fill="{AZUL}"/><path fill="none" d="M23 -5L27 0L23 5"/>', AZUL_T, 1.4),
    "nuvem": _tr('<path d="M-17 18H17A12 12 0 0 0 20 -6A17 17 0 0 0 -12 -11A14.6 14.6 0 0 0 -17 18Z"/>', AZUL_T, 1.5, "#fff"),
    "engrenagem": _tr(f'<g stroke-width="7" stroke-linecap="butt">{_DENTES}</g><circle r="19" fill="#fff" stroke-width="2"/>'
                      '<circle r="8" stroke-width="2"/>', "#444", 2),
    "relogio": _tr('<circle r="25"/><path d="M0 -16V0L10 7"/>', TEXTO, 1.8, "#fff"),
    "cadeado": _tr(f'<path fill="none" d="M-11 -4V-13A11 11 0 0 1 11 -13V-4"/><rect x="-19" y="-4" width="38" height="28" rx="3"/>'
                   f'<path d="M0 7V14" stroke-width="3"/>', AMARELO_T, 2, AMARELO),
    "email": _tr('<rect x="-28" y="-19" width="56" height="38" rx="2"/><path fill="none" d="M-27 -18L0 4L27 -18"/>', AZUL_T, 1.5, "#fff"),
    "api": _tr(f'<rect x="-30" y="-20" width="60" height="40" rx="4"/>', AZUL_T, 1.4, AZUL)
           + f'<text y="6" font-size="17" font-weight="700" fill="#fff" text-anchor="middle">API</text>',
    "codigo": _tr('<path d="M-12 -14L-26 0L-12 14M12 -14L26 0L12 14M5 -20L-5 20"/>', AZUL_T, 2.4),
    "cache": _cil(56, 40, 8) + _tr('<path d="M4 -10L-6 5H1L-4 16L8 1H1Z"/>', AMARELO_T, 1, AMARELO_T),
}
MEIA_ALT = {"hexagono": 34, "banco": 32}


# ---------------------------------------------------------------- modelo
class Problemas:
    def __init__(self):
        self.erros, self.avisos = [], []


def cima(v):
    return int(math.ceil(v / G - 1e-9) * G)


def perto(v):
    return int(round(v / G) * G)


class No:
    def __init__(s, d, prob, base):
        s.d, s.id = d, d["id"]
        s.col, s.lin = float(d.get("coluna", 0)), float(d.get("linha", 0))
        s.icone = None
        if d.get("icone"):
            s.icone = achar_icone(d["icone"], base)
            if not s.icone:
                perto_ = difflib.get_close_matches(_norm(d["icone"]), nomes_icones() + list(APELIDOS), 4, 0.5)
                prob.erros.append(f'nó "{s.id}": ícone "{d["icone"]}" não encontrado'
                                  + (f' (parecidos: {", ".join(perto_)})' if perto_ else "")
                                  + '. Use outro nome, um arquivo .svg oficial ou um símbolo genérico em "tipo".')
        s.tipo = d.get("tipo") or ("icone" if d.get("icone") else "modulo")
        if s.tipo not in SIMBOLOS and s.tipo not in ("icone", "modulo"):
            prob.erros.append(f'nó "{s.id}": tipo "{s.tipo}" não existe. Opções: icone, modulo, {", ".join(SIMBOLOS)}')
            s.tipo = "modulo"
        if s.tipo == "icone" and not d.get("icone"):
            prob.erros.append(f'nó "{s.id}": tipo "icone" precisa do campo "icone"')
        s.leve = s.tipo in ("tabela", "arquivo", "menu", "terminal")
        mx = 180 if s.tipo == "modulo" else 150
        s.tit = quebrar(d.get("titulo", s.id), 14 if s.tipo == "modulo" else 13, mx, not s.leve)
        s.sub = quebrar(d.get("texto", ""), 12, mx)
        lt = max([largura(t, 14 if s.tipo == "modulo" else 13, not s.leve) for t in s.tit]
                 + [largura(t, 12) for t in s.sub] + [0])
        if s.tipo == "modulo":
            s.ic = 38 if s.icone else 0
            s.w = max(180, 2 * cima((lt + 36 + s.ic) / 2))
            s.h = max(60, 2 * cima((len(s.tit) * 17 + len(s.sub) * 15 + 24) / 2))
            s.esq, s.dir, s.sup, s.inf = s.w // 2, s.w // 2 + G, s.h // 2 + G, s.h // 2
            s.esq, s.dir = cima(s.w / 2), cima(s.w / 2) + G
        else:
            m = MEIA_ALT.get(s.tipo, 28)
            s.meia = m
            s.esq = s.dir = cima(max(lt / 2 + 10, 46))
            s.sup = cima(m + 6)
            s.inf = cima(m + 10 + len(s.tit) * 16 + len(s.sub) * 15)

    def caixa(s):
        return s.x - s.esq, s.y - s.sup, s.x + s.dir, s.y + s.inf

    def portas(s, desvios=(0, -20, 20)):
        x0, y0, x1, y1 = s.caixa()
        for i, k in enumerate(desvios):
            custo = 0 if i == 0 else 5
            yield "direita", x1, s.y + k, (1, 0), custo
            yield "esquerda", x0, s.y + k, (-1, 0), custo
            yield "cima", s.x + k, y0, (0, -1), custo
            yield "baixo", s.x + k, y1, (0, 1), custo

    def desenhar(s):
        o = []
        if s.tipo == "modulo":
            x, y, w, h = s.x - s.w / 2, s.y - s.h / 2, s.w, s.h
            f = AMARELO if s.d.get("destaque") else CINZA
            o.append(f'<rect x="{x+7:g}" y="{y-7:g}" width="{w}" height="{h}" fill="{SOMBRA}" stroke="{TINTA}"/>')
            o.append(f'<rect x="{x:g}" y="{y:g}" width="{w}" height="{h}" fill="{f}" stroke="{TINTA}"/>')
            cx = s.x
            if s.icone:
                o.append(embutir(s.icone, x + 14, s.y - 14, 28, 28))
                cx += s.ic / 2 - 2
            yy = s.y - (len(s.tit) * 17 + len(s.sub) * 15) / 2 + 13
            for t in s.tit:
                o.append(texto(cx, yy, t, 14, True)); yy += 17
            yy -= 1
            for t in s.sub:
                o.append(texto(cx, yy, t, 12, cor=SUAVE)); yy += 15
            return "".join(o)
        if s.tipo == "icone":
            if s.icone:
                o.append(embutir(s.icone, s.x - 28, s.y - 28, 56, 56))
        else:
            o.append(f'<g transform="translate({s.x} {s.y})">{SIMBOLOS[s.tipo]}</g>')
        yy = s.y + s.meia + 18
        for t in s.tit:
            o.append(texto(s.x, yy, t, 13, not s.leve)); yy += 16
        for t in s.sub:
            o.append(texto(s.x, yy, t, 12, cor=SUAVE)); yy += 15
        return "".join(o)


class Nota:
    W = 220

    def __init__(s, d, prob, base):
        s.d = d
        s.icone = achar_icone(d["icone"], base) if d.get("icone") else None
        s.simb = d.get("simbolo")
        if d.get("icone") and not s.icone:
            prob.erros.append(f'nota "{d.get("titulo")}": ícone "{d["icone"]}" não encontrado')
        if s.simb and s.simb not in SIMBOLOS:
            prob.erros.append(f'nota "{d.get("titulo")}": símbolo "{s.simb}" não existe')
            s.simb = None
        s.rec = 46 if (s.icone or s.simb) else 13
        s.tit = quebrar(d.get("titulo", ""), 13, s.W - s.rec - 12, True)
        s.txt = quebrar(d.get("texto", ""), 12, s.W - s.rec - 12)
        s.h = cima(len(s.tit) * 17 + len(s.txt) * 17 + 22)

    def desenhar(s):
        est = s.d.get("estilo", "branca")
        fundo = CINZA if est == "cinza" else "#fff"
        traco = ' stroke-dasharray="4 3"' if est == "tracejada" else ""
        o = [f'<rect x="{s.x}" y="{s.y}" width="{s.W}" height="{s.h}" fill="{fundo}" stroke="{TINTA}"{traco}/>']
        if s.icone:
            o.append(embutir(s.icone, s.x + 12, s.y + s.h / 2 - 12, 24, 24))
        elif s.simb:
            o.append(f'<g transform="translate({s.x+24} {s.y+s.h/2:g}) scale(.4)">{SIMBOLOS[s.simb]}</g>')
        yy = s.y + (s.h - (len(s.tit) + len(s.txt)) * 17) / 2 + 13
        for t in s.tit:
            o.append(texto(s.x + s.rec, yy, t, 13, True, anc="start")); yy += 17
        for t in s.txt:
            o.append(texto(s.x + s.rec, yy, t, 12, cor=SUAVE, anc="start")); yy += 17
        return "".join(o)


# ---------------------------------------------------------------- posição
def posicionar(nos, ligs, spec):
    esp = spec.get("espaco", {})
    cols = sorted({int(math.floor(n.col)) for n in nos.values()} | {int(math.ceil(n.col)) for n in nos.values()})
    cols = list(range(cols[0], cols[-1] + 1))
    e = {c: 40 for c in cols}
    d = {c: 40 for c in cols}
    for n in nos.values():
        c = round(n.col)
        if abs(n.col - c) < .26:
            e[c], d[c] = max(e[c], n.esq), max(d[c], n.dir)
    px = {cols[0]: 0}
    for a, b in zip(cols, cols[1:]):
        vao = esp.get("coluna", 100)
        for l in ligs:
            ca, cb = sorted((nos[l["de"]].col, nos[l["para"]].col))
            if l.get("_rot") and ca >= a - .01 and cb <= b + .01 and cb > ca:
                vao = max(vao, max(largura(t, 11.5) for t in l["_rot"]) + 60)
        px[b] = px[a] + cima(d[a] + e[b] + vao)
    passo = 130
    folga = esp.get("linha", 90 if spec.get("grupos") else 50)
    lst = list(nos.values())
    for a in lst:
        for b in lst:
            if b.lin > a.lin and abs(a.col - b.col) < .5:
                passo = max(passo, (a.inf + b.sup + folga) / (b.lin - a.lin))
    passo = cima(passo)
    for n in lst:
        f = math.floor(n.col)
        n.x = perto(px[f] + (n.col - f) * (px.get(f + 1, px[f]) - px[f]))
        n.y = perto(n.lin * passo)
    # meio de cada vão entre colunas: é onde as descidas das linhas se alinham
    return [perto((px[a] + d[a] + px[b] - e[b]) / 2) for a, b in zip(cols, cols[1:])]


def montar_grupos(spec, nos, prob):
    defs = {g.get("id", g.get("titulo")): g for g in spec.get("grupos", [])}
    prontos = {}

    def caixa(gid, pilha=()):
        if gid in prontos:
            return prontos[gid]
        if gid in pilha:
            raise SystemExit(f'ERRO: grupo "{gid}" contém a si mesmo')
        cx = []
        for m in defs[gid].get("nos", []):
            if m in nos:
                cx.append(nos[m].caixa())
            elif m in defs:
                cx.append(caixa(m, pilha + (gid,)))
            else:
                prob.erros.append(f'grupo "{gid}": nó "{m}" não existe')
        if not cx:
            prob.erros.append(f'grupo "{gid}" está vazio')
            cx = [(0, 0, 10, 10)]
        x0, y0 = min(c[0] for c in cx) - 20, min(c[1] for c in cx) - 30
        x1, y1 = max(c[2] for c in cx) + 20, max(c[3] for c in cx) + 20
        x1 = max(x1, x0 + cima(largura(defs[gid].get("titulo", ""), 12, True) + 30 + (24 if defs[gid].get("icone") else 0)))
        prontos[gid] = (x0, y0, x1, y1)
        return prontos[gid]

    for g in defs:
        caixa(g)

    def membros(gid):
        r = set()
        for m in defs[gid].get("nos", []):
            r |= membros(m) if m in defs else {m}
        return r
    return defs, prontos, {g: membros(g) for g in defs}


def bate(a, b, f=0):
    return a[0] < b[2] + f and b[0] < a[2] + f and a[1] < b[3] + f and b[1] < a[3] + f


# ---------------------------------------------------------------- rotas
DIRS = [(1, 0), (0, 1), (-1, 0), (0, -1)]


class Malha:
    def __init__(s, area, caixas, titulos, bordas, eixos):
        s.x0, s.y0, x1, y1 = area
        s.w, s.h = (x1 - s.x0) // G + 1, (y1 - s.y0) // G + 1
        s.bloq = bytearray(s.w * s.h)
        for c in caixas:
            s._pinta(c, 1)
        s.dist = s._distancia()
        for c in titulos:
            s._pinta(c, 1)
        s.bordaH, s.bordaV = set(), set()
        for bx0, by0, bx1, by1 in bordas:
            for x in range(bx0, bx1 + 1, G):
                s.bordaH |= {s.i(x, by0), s.i(x, by1)}
            for y in range(by0, by1 + 1, G):
                s.bordaV |= {s.i(bx0, y), s.i(bx1, y)}
        s.fora = [min([abs(s.x0 + k * G - e) / G * .3 for e in eixos] + [1.5]) for k in range(s.w)]
        s.ocup = {}

    def i(s, x, y):
        return (y - s.y0) // G * s.w + (x - s.x0) // G

    def xy(s, i):
        return s.x0 + i % s.w * G, s.y0 + i // s.w * G

    def _pinta(s, c, v):
        for y in range(max(c[1], s.y0), min(c[3], s.y0 + (s.h - 1) * G) + 1, G):
            for x in range(max(c[0], s.x0), min(c[2], s.x0 + (s.w - 1) * G) + 1, G):
                s.bloq[s.i(x, y)] = v

    def _distancia(s):
        dist = [99] * (s.w * s.h)
        fila = [i for i, b in enumerate(s.bloq) if b]
        for i in fila:
            dist[i] = 0
        k = 0
        while fila and k < 14:
            k += 1
            prox = []
            for i in fila:
                x, y = i % s.w, i // s.w
                for dx, dy in DIRS:
                    if 0 <= x + dx < s.w and 0 <= y + dy < s.h and dist[i + dx + dy * s.w] == 99:
                        dist[i + dx + dy * s.w] = k
                        prox.append(i + dx + dy * s.w)
            fila = prox
        return dist

    @staticmethod
    def parentes(a, b):
        if a.get("duplo") or b.get("duplo") or a.get("estilo") != b.get("estilo"):
            return ""
        def lado(k):
            return not a.get(k) or not b.get(k) or a[k] == b[k]
        return ("o" if a["de"] == b["de"] and lado("saida") else "") + (
            "d" if a["para"] == b["para"] and lado("entrada") else "")

    def segue(s, l, i, j):
        """Quem entrou em uma linha de mesmo destino fica nela; quem saiu da linha de origem não volta."""
        a, b = s.ocup.get(i, ()), s.ocup.get(j, ())
        for u, v, k in ((a, b, "d"), (b, a, "o")):
            meus = [o["_n"] for o, _, _ in u if s.parentes(l, o) == k]
            if meus and not any(o["_n"] in meus for o, _, _ in v):
                return False
        return True

    def custo(s, l, i, d):
        """Custo de passar pela célula i na direção d; None se proibido."""
        if s.bloq[i]:
            return None
        c = 1 + max(0, 12 - s.dist[i]) * .03
        if d % 2:
            c += s.fora[i % s.w]
        if i in (s.bordaV if d % 2 else s.bordaH):
            c += 6
        oc = s.ocup.get(i)
        if oc:
            par = [(s.parentes(l, o), od, canto) for o, od, canto in oc]
            if all("o" in p for p, _, _ in par) or all("d" in p for p, _, _ in par):
                if any(od == (d + 2) % 4 and not canto for _, od, canto in par):
                    return None
                return c * .6
            for p, od, canto in par:
                if canto or od % 2 == d % 2:
                    return None
            return c + 7
        for viz in ((i - 1, i + 1) if d % 2 else (i - s.w, i + s.w)):
            for o, od, _ in s.ocup.get(viz, ()):
                if od % 2 == d % 2 and not s.parentes(l, o):
                    c += 3
        return c

    def vira(s, l, i):
        oc = s.ocup.get(i)
        if not oc:
            return True
        par = [s.parentes(l, o) for o, _, _ in oc]
        return all("o" in p for p in par) or all("d" in p for p in par)

    def rota(s, l, a, b):
        def pontas(n, lado, outro):
            for nome, x, y, (dx, dy), c in n.portas():
                if lado and nome != lado:
                    continue
                if dx == 0 and abs(n.col - outro.col) >= .5:
                    c += 9
                if dy == 0 and abs(n.lin - outro.lin) >= .5 and abs(n.col - outro.col) < .5:
                    c += 9
                yield nome, x, y, dx, dy, c
        alvos = {}
        for nome, x, y, dx, dy, c in pontas(b, l.get("entrada"), a):
            d = DIRS.index((-dx, -dy))
            cel = [s.i(x + dx * G * k, y + dy * G * k) for k in (3, 2, 1)]
            cs = [s.custo(l, i, d) for i in cel]
            if None not in cs:
                alvos[(cel[0], d)] = (c + sum(cs[1:]), cel[1:] + [s.i(x, y)])
        if not alvos:
            return None
        ax = [s.xy(k[0]) for k in alvos]
        x0, x1 = min(p[0] for p in ax), max(p[0] for p in ax)
        y0, y1 = min(p[1] for p in ax), max(p[1] for p in ax)

        def h(i):
            x, y = s.xy(i)
            return .6 * (max(x0 - x, 0, x - x1) + max(y0 - y, 0, y - y1)) / G
        fila, melhor, pai = [], {}, {}
        for nome, x, y, dx, dy, c in pontas(a, l.get("saida"), b):
            d = DIRS.index((dx, dy))
            cel = [s.i(x + dx * G * k, y + dy * G * k) for k in (1, 2)]
            cs = [s.custo(l, i, d) for i in cel]
            if None in cs:
                continue
            e = (cel[1], d)
            g = c + sum(cs)
            if g < melhor.get(e, 1e9):
                melhor[e] = g
                pai[e] = [s.i(x, y), cel[0]]
                heapq.heappush(fila, (g + h(e[0]), g, e))
        fim, total = None, 1e9
        while fila:
            f, g, e = heapq.heappop(fila)
            if f >= total:
                break
            if g > melhor[e]:
                continue
            if e in alvos and g + alvos[e][0] < total:
                fim, total = e, g + alvos[e][0]
            i, d = e
            x, y = i % s.w, i // s.w
            for nd in (d, (d + 1) % 4, (d + 3) % 4):
                if nd != d and not s.vira(l, i):
                    continue
                dx, dy = DIRS[nd]
                if not (0 <= x + dx < s.w and 0 <= y + dy < s.h):
                    continue
                j = i + dx + dy * s.w
                c = s.custo(l, j, nd)
                if c is None or not s.segue(l, i, j):
                    continue
                ng = g + c + (4 if nd != d else 0)
                if ng < melhor.get((j, nd), 1e9):
                    melhor[(j, nd)] = ng
                    pai[(j, nd)] = e
                    heapq.heappush(fila, (ng + h(j), ng, (j, nd)))
        if fim is None:
            return None
        cam, e = [], fim
        while isinstance(e, tuple):
            cam.append(e[0])
            e = pai[e]
        cam += reversed(e)
        return cam[::-1] + alvos[fim][1]

    def ocupar(s, l, cam):
        ds = []
        for a, b in zip(cam, cam[1:]):
            dif = b - a
            ds.append(0 if dif == 1 else 2 if dif == -1 else 1 if dif > 0 else 3)
        for k, i in enumerate(cam):
            antes, depois = ds[max(k - 1, 0)], ds[min(k, len(ds) - 1)]
            canto = antes != depois
            s.ocup.setdefault(i, []).append((l, antes, canto))
            if canto:
                s.ocup[i].append((l, depois, True))


def tracar(malha, ligs, nos):
    def tam(l):
        a, b = nos[l["de"]], nos[l["para"]]
        dx, dy = abs(a.x - b.x), abs(a.y - b.y)
        return (dx > 0 and dy > 0, dx + dy)
    ordem = sorted(ligs, key=tam)
    melhor = None
    for _ in range(4):
        malha.ocup = {}
        rotas, falhas = {}, []
        for l in ordem:
            cam = malha.rota(l, nos[l["de"]], nos[l["para"]])
            if cam:
                malha.ocupar(l, cam)
                rotas[l["_n"]] = cam
            else:
                falhas.append(l)
        if melhor is None or len(falhas) < len(melhor[1]):
            melhor = (rotas, falhas, malha.ocup)
        if not falhas:
            break
        ordem = falhas + [l for l in ordem if l not in falhas]
    malha.ocup = melhor[2]
    return melhor[0], melhor[1]


def trechos(pts):
    """Junta pontos seguidos da malha em segmentos retos."""
    r = []
    for a, b in zip(pts, pts[1:]):
        v = b[0] == a[0]
        if r and r[-1][2] == v:
            r[-1][1] = b
        else:
            r.append([a, b, v])
    return r


def rotular(malha, ligs, rotas, fixos, prob):
    postos, linhas = [], []
    for l in ligs:
        if l["_n"] in rotas:
            for a, b, v in trechos([malha.xy(i) for i in rotas[l["_n"]]]):
                linhas.append((l["_n"], (min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1]))))
    saida = []
    for l in ligs:
        if not l["_rot"] or l["_n"] not in rotas:
            continue
        lt = l["_rot"]
        w, h = max(largura(t, 11.5) for t in lt) + 6, len(lt) * 14 + 2
        cam = rotas[l["_n"]]
        so = [i for i in cam if all(o is l for o, _, _ in malha.ocup.get(i, []))]
        cands = []
        for prop, base in ((so, 0), (cam, 60)):
            prop = set(prop)
            seq = []
            for i in cam + [None]:
                if i in prop:
                    seq.append(malha.xy(i))
                else:
                    for a, b, v in trechos(seq):
                        comp = abs(a[0] - b[0]) + abs(a[1] - b[1])
                        cx, cy = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
                        for k in (0, -.15, .15, -.3, .3):
                            if v:
                                y = cy + k * comp
                                if comp >= h + 24:
                                    cands.append((base + 25 + abs(k) * 20 - comp / 50, (cx - w / 2, y - h / 2)))
                                    cands.append((base + 32 + abs(k) * 20 - comp / 50, (cx + 5, y - h / 2)))
                                    cands.append((base + 33 + abs(k) * 20 - comp / 50, (cx - 5 - w, y - h / 2)))
                            else:
                                x = cx + k * comp
                                pen = max(0, w + 14 - comp) * .8
                                cands.append((base + pen + abs(k) * 20 - comp / 50, (x - w / 2, cy - h - 3)))
                                cands.append((base + pen + 6 + abs(k) * 20 - comp / 50, (x - w / 2, cy + 4)))
                    seq = []
        for _, (x, y) in sorted(cands):
            r = (x, y, x + w, y + h)
            if any(bate(r, f) for f in fixos) or any(bate(r, p, 2) for p in postos):
                continue
            if any(n != l["_n"] and bate(r, ln, 1) for n, ln in linhas):
                continue
            postos.append(r)
            saida.append(f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" fill="#fff"/>'
                         + "".join(texto(x + w / 2, y + 11.5 + k * 14, t, 11.5, cor=SUAVE) for k, t in enumerate(lt)))
            break
        else:
            prob.erros.append(f'ligação {l["de"]} -> {l["para"]}: o rótulo "{" ".join(lt)}" não coube. '
                              'Encurte, tire o rótulo ou aumente "espaco".')
    return saida


# ---------------------------------------------------------------- montagem
def montar(spec, base):
    prob = Problemas()
    nos = {}
    for d in spec.get("nos", []):
        if "id" not in d:
            prob.erros.append(f"nó sem id: {d}")
        elif d["id"] in nos:
            prob.erros.append(f'id repetido: "{d["id"]}"')
        else:
            nos[d["id"]] = No(d, prob, base)
    if not nos:
        raise SystemExit('ERRO: o JSON precisa de ao menos um item em "nos"')
    ligs = []
    for n, l in enumerate(spec.get("ligacoes", [])):
        l = dict(l, _n=n)
        falta = [l.get(k) for k in ("de", "para") if l.get(k) not in nos]
        if falta:
            prob.erros.append(f"ligação {n + 1}: nó inexistente {falta}")
            continue
        if l["de"] == l["para"]:
            prob.erros.append(f'ligação {n + 1}: "{l["de"]}" aponta para si mesmo')
            continue
        for k in ("saida", "entrada"):
            if l.get(k) not in (None, "direita", "esquerda", "cima", "baixo"):
                prob.erros.append(f'ligação {n + 1}: "{k}" deve ser direita, esquerda, cima ou baixo')
                l.pop(k)
        l["_rot"] = quebrar(l.get("rotulo", ""), 11.5, 120)
        ligs.append(l)
    eixos = posicionar(nos, ligs, spec)
    lst = list(nos.values())
    for k, a in enumerate(lst):
        for b in lst[k + 1:]:
            if bate(a.caixa(), b.caixa(), 9):
                prob.erros.append(f'nós "{a.id}" e "{b.id}" estão sobrepostos ou colados: mude coluna/linha')
    defs, gcx, gmem = montar_grupos(spec, nos, prob)
    for g, c in gcx.items():
        for n in lst:
            if n.id not in gmem[g] and bate(c, n.caixa()):
                prob.erros.append(f'nó "{n.id}" cai dentro do grupo "{g}" sem fazer parte dele')
        for g2, c2 in gcx.items():
            if g < g2 and not (gmem[g] <= gmem[g2] or gmem[g2] <= gmem[g]) and bate(c, c2):
                prob.erros.append(f'grupos "{g}" e "{g2}" se sobrepõem: afaste as colunas/linhas ou aumente "espaco"')
    caixas = [n.caixa() for n in lst] + list(gcx.values())
    x0, y0 = min(c[0] for c in caixas), min(c[1] for c in caixas)
    x1, y1 = max(c[2] for c in caixas), max(c[3] for c in caixas)

    # notas: embaixo da última coluna quando cabem; senão, em uma coluna própria
    notas = [Nota(d, prob, base) for d in spec.get("notas", [])]
    if notas:
        alt = sum(n.h for n in notas) + 20 * (len(notas) - 1)
        ult = max(n.x for n in lst)
        nx = max(perto(ult - Nota.W / 2), max(eixos, default=-10**6) + 2 * G)
        ocup = [c for c in caixas if c[2] > nx - 30]
        ny = max(c[3] for c in ocup) + 40
        if ny + alt > y1 + 60:
            nx, ny = x1 + 60, y0
            if alt < y1 - y0:
                ny = perto((y0 + y1 - alt) / 2)
        for n in notas:
            n.x, n.y = nx, ny
            ny += n.h + 20
        nc = [(n.x, n.y, n.x + n.W, n.y + n.h) for n in notas]
        x1, y1 = max(x1, nx + Nota.W), max(y1, max(c[3] for c in nc))
        x0, y0 = min(x0, nx), min(y0, nc[0][1])
    else:
        nc = []

    area = (x0 - 40, y0 - 40, x1 + 40, y1 + 40)
    tits = []
    for g, c in gcx.items():
        w = largura(defs[g].get("titulo", ""), 12, True) + (24 if defs[g].get("icone") else 0)
        tits.append((c[0], c[1] + G, c[0] + cima(w + 14), c[1] + 2 * G))
    malha = Malha(area, [n.caixa() for n in lst] + nc, tits, list(gcx.values()), eixos + [n.x for n in lst])
    rotas, falhas = tracar(malha, ligs, nos)
    for l in falhas:
        prob.erros.append(f'ligação {l["de"]} -> {l["para"]}: sem caminho livre. Reposicione os nós, '
                          'solte "saida"/"entrada" ou aumente "espaco".')
    fixos = [n.caixa() for n in lst] + nc + tits
    rot = rotular(malha, ligs, rotas, fixos, prob)

    # avisos de leitura
    ligados = {l["de"] for l in ligs} | {l["para"] for l in ligs}
    for n in lst:
        if n.id not in ligados:
            prob.avisos.append(f'nó "{n.id}" não tem ligação')
    if len(lst) > 20:
        prob.avisos.append(f"{len(lst)} nós: considere dividir em mais de um diagrama")
    if sum(bool(n.d.get("destaque")) for n in lst) > 1:
        prob.avisos.append("mais de um nó em destaque: o amarelo perde o sentido")
    cruz = sum(1 for oc in malha.ocup.values()
               if len({o["_n"] for o, _, _ in oc}) > 1 and any(
                   not Malha.parentes(a, b) for a, _, _ in oc for b, _, _ in oc if a is not b))
    if cruz:
        prob.avisos.append(f"{cruz} cruzamento(s) de linhas: veja se reordenar as linhas resolve")

    # moldura
    M = 40
    rod = spec.get("rodape")
    if isinstance(rod, str):
        rod = {"texto": rod}
    tracejadas = any(l.get("estilo") == "tracejada" for l in ligs)
    leg = spec.get("legenda", {})
    itens = [(e, leg.get(e, p)) for e, p in (("solida", "síncrono"), ("tracejada", "assíncrono"))] \
        if tracejadas and leg is not False else []
    wleg = sum(largura(t, 12) + 62 for _, t in itens)
    ricones = []
    wrod = 0
    if rod:
        ics = rod.get("icones") or ([rod["icone"]] if rod.get("icone") else [])
        for k in ics:
            t = achar_icone(k, base)
            if t:
                ricones.append(t)
            else:
                prob.erros.append(f'rodapé: ícone "{k}" não encontrado')
        wrod = len(ricones) * 40 + largura(rod.get("titulo", ""), 20, True) + largura(rod.get("texto", ""), 15) + 20
    fx0, fx1 = area[0] - 10, area[2] + 10
    precisa = max(largura(spec.get("titulo", ""), 14, True) + 60, wrod + wleg + 80)
    if fx1 - fx0 < precisa:
        s = (precisa - (fx1 - fx0)) / 2
        fx0, fx1 = fx0 - s, fx1 + s
    fy0 = area[1] - 30
    fy1 = area[3] + (56 if rod or itens else 0)
    W, H = fx1 - fx0 + 2 * M, fy1 - fy0 + 2 * M
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W:g}" height="{H:g}" '
         f'viewBox="{fx0-M:g} {fy0-M:g} {W:g} {H:g}" font-family="{FONTE}">',
         f'<title>{html.escape(spec.get("titulo", "Diagrama"))}</title>',
         f'<rect x="{fx0-M:g}" y="{fy0-M:g}" width="{W:g}" height="{H:g}" fill="#fff"/>',
         f'<rect x="{fx0:g}" y="{fy0:g}" width="{fx1-fx0:g}" height="{fy1-fy0:g}" fill="#fff" stroke="{TINTA}"/>',
         f'<rect x="{fx0:g}" y="{fy0:g}" width="{fx1-fx0:g}" height="30" fill="{CINZA}" stroke="{TINTA}"/>',
         texto((fx0 + fx1) / 2, fy0 + 20, spec.get("titulo", ""), 14, True)]
    for g, c in sorted(gcx.items(), key=lambda i: -(i[1][2] - i[1][0]) * (i[1][3] - i[1][1])):
        o.append(f'<rect x="{c[0]}" y="{c[1]}" width="{c[2]-c[0]}" height="{c[3]-c[1]}" fill="none" stroke="#8A8A8A" stroke-dasharray="5 4"/>')
        tx = c[0] + 10
        if defs[g].get("icone"):
            t = achar_icone(defs[g]["icone"], base)
            if t:
                o.append(embutir(t, tx, c[1] + 6, 18, 18)); tx += 24
            else:
                prob.erros.append(f'grupo "{g}": ícone "{defs[g]["icone"]}" não encontrado')
        o.append(texto(tx, c[1] + 19, defs[g].get("titulo", ""), 12, True, SUAVE, "start"))

    # linhas: cada trecho é desenhado uma única vez, mesmo que várias ligações o usem
    unid, pontas = {"solida": set(), "tracejada": set()}, set()
    for l in ligs:
        if l["_n"] not in rotas:
            continue
        est = "tracejada" if l.get("estilo") == "tracejada" else "solida"
        pts = [malha.xy(i) for i in rotas[l["_n"]]]
        for a, b in zip(pts, pts[1:]):
            unid[est].add((min(a, b), max(a, b)))
        pontas.add((pts[-2], pts[-1]))
        if l.get("duplo"):
            pontas.add((pts[1], pts[0]))
        elif nos[l["de"]].tipo == "modulo":  # encosta na caixa, por baixo da sombra
            a, b = pts[0], pts[1]
            if b[0] > a[0] or b[1] < a[1]:
                c = (a[0] - (b[0] - a[0]), a[1] - (b[1] - a[1]))
                unid[est].add((min(a, c), max(a, c)))
    recuo = {b: (b[0] - (b[0] > a[0]) * 5 + (b[0] < a[0]) * 5, b[1] - (b[1] > a[1]) * 5 + (b[1] < a[1]) * 5) for a, b in pontas}
    for est, us in unid.items():
        for v in (0, 1):
            eixo = sorted((u for u in us if (u[0][0] == u[1][0]) == bool(v)), key=lambda u: (u[0][1 - v], u[0][v]))
            jun = []
            for a, b in eixo:
                if jun and jun[-1][1] == a:
                    jun[-1][1] = b
                else:
                    jun.append([a, b])
            for a, b in jun:
                a, b = recuo.get(a, a), recuo.get(b, b)
                o.append(f'<path d="M{a[0]} {a[1]}L{b[0]} {b[1]}" stroke="{TINTA}" stroke-width="1.3" '
                         + ('stroke-dasharray="5 4"/>' if est == "tracejada" else 'stroke-linecap="square"/>'))
    for (ax, ay), (bx, by) in sorted(pontas):
        ang = math.degrees(math.atan2(by - ay, bx - ax))
        o.append(f'<path d="M0 0L-8 -3.6V3.6Z" fill="{TINTA}" transform="translate({bx} {by}) rotate({ang:g})"/>')
    o += [n.desenhar() for n in lst] + rot + [n.desenhar() for n in notas]
    if rod or itens:
        yb = fy1 - 34
        x = fx0 + 24
        for t in ricones:
            o.append(embutir(t, x, yb - 16, 32, 32)); x += 40
        if rod and rod.get("titulo"):
            o.append(texto(x + 2, yb + 7, rod["titulo"], 20, True, anc="start"))
            x += largura(rod["titulo"], 20, True) + 10
        if rod and rod.get("texto"):
            o.append(texto(x + 2, yb + 6, rod["texto"], 15, cor=SUAVE, anc="start"))
        x = fx1 - 24 - wleg + 16
        for e, t in itens:
            traco = ' stroke-dasharray="5 4"' if e == "tracejada" else ""
            o.append(f'<path d="M{x:g} {yb}H{x+28:g}" stroke="{TINTA}" stroke-width="1.3"{traco}/>')
            o.append(f'<path d="M{x+34:g} {yb}l-8 -3.6v7.2Z" fill="{TINTA}"/>')
            o.append(texto(x + 40, yb + 4, t, 12, cor=SUAVE, anc="start"))
            x += largura(t, 12) + 62
    o.append("</svg>")
    return "\n".join(o), (W, H), prob


# ---------------------------------------------------------------- PNG
def para_png(svg, png, tam):
    if shutil.which("rsvg-convert"):
        if subprocess.run(["rsvg-convert", "-z", "2", "-o", str(png), str(svg)], capture_output=True).returncode == 0:
            return True
    chromes = [shutil.which(c) for c in ("google-chrome", "chromium", "chromium-browser", "chrome", "msedge")]
    chromes += ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
                "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
                "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
                r"C:\Program Files\Google\Chrome\Application\chrome.exe"]
    for c in chromes:
        if not c or not Path(c).exists():
            continue
        t = tempfile.mkdtemp()
        try:
            pag = Path(t) / "p.html"
            pag.write_text('<!doctype html><meta charset="utf-8"><style>*{margin:0}svg{display:block}</style>'
                           + Path(svg).read_text(encoding="utf-8"), encoding="utf-8")
            try:
                subprocess.run([c, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                                "--force-device-scale-factor=2", f"--user-data-dir={t}/perfil",
                                f"--window-size={math.ceil(tam[0])},{math.ceil(tam[1])}", f"--screenshot={Path(png).resolve()}",
                                pag.as_uri()], capture_output=True, timeout=60)
            except Exception:
                pass
            if Path(png).exists():
                return True
        finally:
            shutil.rmtree(t, ignore_errors=True)
    try:
        import cairosvg
        cairosvg.svg2png(url=str(svg), write_to=str(png), scale=2)
        return True
    except Exception:
        return False


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("json", nargs="?")
    p.add_argument("-o", "--saida", help="pasta de saída (padrão: a do JSON)")
    p.add_argument("--sem-png", action="store_true")
    p.add_argument("--icones", nargs="*", metavar="NOME")
    p.add_argument("--simbolos", action="store_true")
    a = p.parse_args()
    if a.simbolos:
        print(", ".join(SIMBOLOS))
        return 0
    if a.icones is not None:
        if not a.icones:
            print(", ".join(nomes_icones()))
        for t in a.icones:
            print(f'{t}: {"encontrado" if achar_icone(t) else "não encontrado"}', end="")
            sem = [n for n in nomes_icones() if _norm(t).replace("-", "") in n.replace("-", "")]
            print(f' (na skill: {", ".join(sem)})' if sem else "")
        return 0
    if not a.json:
        p.error("informe o arquivo JSON")
    ent = Path(a.json)
    spec = json.loads(ent.read_text(encoding="utf-8"))
    svg, tam, prob = montar(spec, ent.resolve().parent)
    pasta = Path(a.saida) if a.saida else ent.parent
    pasta.mkdir(parents=True, exist_ok=True)
    arq = pasta / f"{ent.stem}.svg"
    arq.write_text(svg, encoding="utf-8")
    print(f"SVG: {arq}")
    if not a.sem_png:
        png = arq.with_suffix(".png")
        png.unlink(missing_ok=True)
        print(f"PNG: {png}" if para_png(arq, png, tam) else
              "AVISO: PNG não gerado (instale librsvg, Google Chrome ou cairosvg). O SVG está pronto.")
    for e in prob.avisos:
        print("AVISO:", e)
    for e in prob.erros:
        print("ERRO:", e)
    return 1 if prob.erros else 0


if __name__ == "__main__":
    sys.exit(main())
