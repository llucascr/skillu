#!/usr/bin/env python3
"""Gera o Word (preto e branco) de um canvas a partir de um JSON.

Uso: python3 canvas.py canvas.json -o canvas.docx
O formato do JSON está no SKILL.md.
"""
import argparse
import json
import sys

try:
    from docx import Document
    from docx.enum.table import WD_TABLE_ALIGNMENT
    from docx.enum.text import WD_TAB_LEADER
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Cm, Pt, RGBColor
except ImportError:
    sys.exit("Falta o python-docx. Instale com: pip install python-docx")

FONTE = "Arial"
PRETO = RGBColor(0, 0, 0)
LARGURA = 17.0  # cm úteis: A4 com margens de 2 cm
vazios = []


def borda(paragrafo, lado="bottom"):
    ppr = paragrafo._p.get_or_add_pPr()
    caixa = OxmlElement("w:pBdr")
    linha = OxmlElement(f"w:{lado}")
    for chave, valor in (("val", "single"), ("sz", "6"), ("space", "1"), ("color", "000000")):
        linha.set(qn(f"w:{chave}"), valor)
    caixa.append(linha)
    ppr.insert_element_before(
        caixa, "w:shd", "w:tabs", "w:suppressAutoHyphens", "w:spacing", "w:ind",
        "w:contextualSpacing", "w:jc", "w:outlineLvl", "w:rPr")


def estilo(doc, nome, tamanho, negrito=False, antes=0, depois=0, junto=False):
    e = doc.styles[nome]
    e.font.size, e.font.bold, e.font.italic = Pt(tamanho), negrito, False
    e.font.color.rgb = PRETO
    fontes = e.element.get_or_add_rPr().get_or_add_rFonts()
    for atributo in list(fontes.attrib):
        del fontes.attrib[atributo]
    for atributo in ("ascii", "hAnsi", "cs", "eastAsia"):
        fontes.set(qn(f"w:{atributo}"), FONTE)
    ppr = e.element.get_or_add_pPr()
    for antiga in ppr.findall(qn("w:pBdr")):
        ppr.remove(antiga)
    f = e.paragraph_format
    f.space_before, f.space_after = Pt(antes), Pt(depois)
    f.line_spacing, f.keep_with_next = 1.1, junto


def preparar():
    doc = Document()
    s = doc.sections[0]
    s.page_width, s.page_height = Cm(21), Cm(29.7)
    s.left_margin = s.right_margin = s.top_margin = s.bottom_margin = Cm(2)
    estilo(doc, "Normal", 11, depois=4)
    estilo(doc, "Title", 18, True, depois=2, junto=True)
    estilo(doc, "Heading 1", 13, True, antes=14, depois=4, junto=True)
    estilo(doc, "List Bullet", 11, depois=2)
    idioma = OxmlElement("w:lang")
    idioma.set(qn("w:val"), "pt-BR")
    rpr = doc.styles["Normal"].element.get_or_add_rPr()
    for antigo in rpr.findall(qn("w:lang")):
        rpr.remove(antigo)
    rpr.append(idioma)
    zoom = doc.settings.element.find(qn("w:zoom"))
    if zoom is not None:
        zoom.set(qn("w:percent"), "100")
    return doc


def linha_de_escrita(paragrafo):
    paragrafo.paragraph_format.tab_stops.add_tab_stop(Cm(LARGURA), leader=WD_TAB_LEADER.LINES)
    paragrafo.add_run("\t")


def em_branco(doc, quantas):
    for _ in range(quantas):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(6)
        linha_de_escrita(p)


def tabela(doc, dados):
    colunas = dados["colunas"]
    linhas = dados.get("linhas") or [[""] * len(colunas) for _ in range(4)]
    t = doc.add_table(rows=0, cols=len(colunas))
    t.style, t.alignment, t.autofit = "Table Grid", WD_TABLE_ALIGNMENT.LEFT, False
    recuo = OxmlElement("w:tblInd")  # alinha a borda da tabela com o texto
    recuo.set(qn("w:w"), "108")
    recuo.set(qn("w:type"), "dxa")
    t._tbl.tblPr.insert_element_before(recuo, "w:tblBorders", "w:shd", "w:tblLayout", "w:tblCellMar", "w:tblLook")
    pesos = dados.get("larguras") or [1] * len(colunas)
    larguras = [Cm((LARGURA - 0.2) * p / sum(pesos)) for p in pesos]
    for coluna, largura in zip(t.columns, larguras):
        coluna.width = largura
    for i, valores in enumerate([colunas] + linhas):
        linha = t.add_row()
        trpr = linha._tr.get_or_add_trPr()
        trpr.append(OxmlElement("w:cantSplit"))
        if i == 0:
            trpr.append(OxmlElement("w:tblHeader"))
        for celula, valor, largura in zip(linha.cells, valores, larguras):
            celula.width = largura
            p = celula.paragraphs[0]
            p.paragraph_format.space_before = p.paragraph_format.space_after = Pt(3)
            p.paragraph_format.keep_with_next = i < len(linhas)
            p.add_run(str(valor)).bold = i == 0
    doc.add_paragraph().paragraph_format.space_after = Pt(0)


def vazio(resposta):
    if isinstance(resposta, list):
        return not any(str(r).strip() for r in resposta)
    return resposta is None or not str(resposta).strip()


def item(doc, dados, onde):
    rotulo = dados.get("campo") or dados.get("pergunta") or ""
    nome = f"{onde} > {rotulo or 'tabela'}"

    if "campo" in dados:
        p = doc.add_paragraph()
        p.add_run(f"{rotulo}: ").bold = True
        resposta = dados.get("resposta")
        if vazio(resposta):
            vazios.append(nome)
            linha_de_escrita(p)
        else:
            p.add_run("; ".join(map(str, resposta)) if isinstance(resposta, list) else str(resposta))
        return

    if rotulo:
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(6)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.keep_with_next = True
        p.add_run(rotulo).bold = True

    if "tabela" in dados:
        linhas = dados["tabela"].get("linhas") or []
        if not linhas or any(vazio(c) for linha in linhas for c in linha):
            vazios.append(nome)
        tabela(doc, dados["tabela"])
    elif "opcoes" in dados:
        marcadas = dados.get("marcadas") or []
        if not marcadas:
            vazios.append(nome)
        for opcao in dados["opcoes"]:
            p = doc.add_paragraph(f"({'X' if opcao in marcadas else '  '}) {opcao}")
            p.paragraph_format.space_after = Pt(1)
    elif "escala" in dados:
        e = dados["escala"]
        if not e.get("marca"):
            vazios.append(nome)
        pontos = "   ".join("(X)" if i == e.get("marca") else "(  )"
                            for i in range(1, e.get("pontos", 5) + 1))
        doc.add_paragraph(f"{e['de']}   {pontos}   {e['ate']}")
    else:
        resposta = dados.get("resposta")
        if vazio(resposta):
            vazios.append(nome)
            em_branco(doc, dados.get("linhas_vazias", 2))
        elif isinstance(resposta, list):
            for r in resposta:
                doc.add_paragraph(str(r), style="List Bullet")
        else:
            for trecho in str(resposta).split("\n"):
                if trecho.strip():
                    doc.add_paragraph(trecho.strip())


def conferir(dados):
    erros = []
    if not dados.get("titulo"):
        erros.append("falta 'titulo'")
    if not dados.get("blocos"):
        erros.append("falta 'blocos'")
    partes = [("cabeçalho", dados.get("cabecalho", []))]
    partes += [(b.get("titulo") or f"bloco {i} sem título", b.get("itens", []))
               for i, b in enumerate(dados.get("blocos", []), 1)]
    if dados.get("fechamento"):
        partes.append((dados["fechamento"].get("titulo", "fechamento"), dados["fechamento"].get("itens", [])))
    for onde, itens in partes:
        if onde != "cabeçalho" and not itens:
            erros.append(f"{onde}: sem itens")
        for i in itens:
            nome = i.get("campo") or i.get("pergunta") or "item"
            if not ({"campo", "pergunta", "tabela"} & i.keys()):
                erros.append(f"{onde}: item sem 'campo', 'pergunta' ou 'tabela'")
            for m in i.get("marcadas") or []:
                if m not in i.get("opcoes", []):
                    erros.append(f"{onde} > {nome}: '{m}' não está nas opções")
            if "escala" in i:
                e = i["escala"]
                if not e.get("de") or not e.get("ate"):
                    erros.append(f"{onde} > {nome}: escala precisa de 'de' e 'ate'")
                if e.get("marca") and not 1 <= e["marca"] <= e.get("pontos", 5):
                    erros.append(f"{onde} > {nome}: marca fora da escala")
            if "tabela" in i:
                colunas = i["tabela"].get("colunas") or []
                if not colunas:
                    erros.append(f"{onde} > {nome}: tabela sem colunas")
                for linha in i["tabela"].get("linhas") or []:
                    if len(linha) != len(colunas):
                        erros.append(f"{onde} > {nome}: linha {linha} não tem {len(colunas)} colunas")
    return erros


def main():
    a = argparse.ArgumentParser(description="Gera o Word de um canvas a partir de um JSON.")
    a.add_argument("json")
    a.add_argument("-o", "--saida", default="canvas.docx")
    args = a.parse_args()
    try:
        with open(args.json, encoding="utf-8") as f:
            dados = json.load(f)
    except (OSError, json.JSONDecodeError) as erro:
        sys.exit(f"Não consegui ler o JSON: {erro}")
    erros = conferir(dados)
    if erros:
        sys.exit("Corrija o JSON:\n- " + "\n- ".join(erros))

    doc = preparar()
    doc.core_properties.title = dados["titulo"]
    doc.core_properties.author = ""
    doc.core_properties.comments = ""
    titulo = doc.add_paragraph(dados["titulo"], style="Title")
    ultimo = doc.add_paragraph(dados["subtitulo"]) if dados.get("subtitulo") else titulo
    borda(ultimo)
    for i in dados.get("cabecalho", []):
        item(doc, i, "Cabeçalho")
    for n, bloco in enumerate(dados["blocos"], 1):
        doc.add_paragraph(f"{n}. {bloco['titulo']}", style="Heading 1")
        for i in bloco["itens"]:
            item(doc, i, f"{n}. {bloco['titulo']}")
    if dados.get("fechamento"):
        doc.add_paragraph(dados["fechamento"].get("titulo", ""), style="Heading 1")
        for i in dados["fechamento"]["itens"]:
            item(doc, i, dados["fechamento"].get("titulo", "Fechamento"))
    doc.save(args.saida)

    print(f"Criado: {args.saida}")
    if vazios:
        print("Em branco, para preencher à mão:\n- " + "\n- ".join(vazios))


if __name__ == "__main__":
    main()
