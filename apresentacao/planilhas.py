"""Reescreve a planilha embutida de cada gráfico do .pptx com openpyxl.

A planilha que o pptxgenjs grava (com um objeto de tabela) faz o gráfico sair em branco no
Quick Look e na pré-visualização do macOS. Os dados vêm do cache do próprio gráfico, no mesmo
lugar que as fórmulas do gráfico apontam (Sheet1, categorias na coluna A, uma série por coluna).
"""
import io, re, sys, zipfile, posixpath
from defusedxml import ElementTree as ET
from openpyxl import Workbook

NS = {"c": "http://schemas.openxmlformats.org/drawingml/2006/chart",
      "r": "http://schemas.openxmlformats.org/package/2006/relationships"}

def planilha(chart_xml: bytes) -> bytes:
    raiz = ET.fromstring(chart_xml)
    series = raiz.findall(".//c:ser", NS)
    cats = [pt.findtext("c:v", namespaces=NS) for pt in series[0].findall("c:cat//c:pt", NS)]
    wb = Workbook(); ws = wb.active; ws.title = "Sheet1"
    for i, cat in enumerate(cats, start=2):
        ws.cell(row=i, column=1, value=cat)
    for j, ser in enumerate(series, start=2):
        ws.cell(row=1, column=j, value=ser.findtext("c:tx//c:v", namespaces=NS))
        for pt in ser.findall("c:val//c:pt", NS):
            ws.cell(row=2 + int(pt.get("idx")), column=j, value=float(pt.findtext("c:v", namespaces=NS)))
    buf = io.BytesIO(); wb.save(buf); return buf.getvalue()

def ordenar_pontos(xml: bytes) -> bytes:
    """Põe os <c:dPt> antes de <c:dLbls> em cada série, como manda o schema (o pptxgenjs grava depois)."""
    txt = xml.decode("utf-8")
    def serie(m):
        corpo = m.group(0)
        pontos = re.findall(r"<c:dPt>.*?</c:dPt>", corpo, flags=re.S)
        if not pontos or "<c:dLbls>" not in corpo:
            return corpo
        corpo = re.sub(r"\s*<c:dPt>.*?</c:dPt>", "", corpo, flags=re.S)
        return corpo.replace("<c:dLbls>", "".join(pontos) + "<c:dLbls>", 1)
    return re.sub(r"<c:ser>.*?</c:ser>", serie, txt, flags=re.S).encode("utf-8")

def main(caminho):
    with zipfile.ZipFile(caminho) as z:
        itens = {n: z.read(n) for n in z.namelist()}
        infos = {n: z.getinfo(n) for n in z.namelist()}
    trocas = 0
    for nome in [n for n in itens if n.startswith("ppt/charts/chart") and n.endswith(".xml")]:
        rels = posixpath.join("ppt/charts/_rels", posixpath.basename(nome) + ".rels")
        for rel in ET.fromstring(itens[rels]).findall("r:Relationship", NS):
            if rel.get("Type").endswith("/package"):
                alvo = posixpath.normpath(posixpath.join("ppt/charts", rel.get("Target")))
                itens[alvo] = planilha(itens[nome]); trocas += 1
        itens[nome] = ordenar_pontos(itens[nome])
    with zipfile.ZipFile(caminho, "w", zipfile.ZIP_DEFLATED) as z:
        for n, dados in itens.items():
            z.writestr(infos[n], dados, compress_type=zipfile.ZIP_DEFLATED)
    print(f"{trocas} planilhas reescritas em {caminho}")

if __name__ == "__main__":
    main(sys.argv[1])
