"""Gera a página Simulador do relatório Power BI direto no formato PBIR.

Segue o mesmo formato das páginas montadas com o pbix-mcp, sem passar pelo save dele (que reescreve o
modelo TMDL). Rodar de novo sobrescreve a página.

Uso (a partir da raiz do repositório):
    python3 projetos/python/scripts/gerar_pagina_simulador.py projetos/powerbi
"""
import json, sys
from pathlib import Path

base = Path(sys.argv[1]) / "AgroDRE.Report/definition/pages"
pasta = base / "simulador"
VC = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.11.0/schema.json"
PG = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/1.3.0/schema.json"

def lit(v): return {"expr": {"Literal": {"Value": v}}}
def col(tab, c): return {"Column": {"Expression": {"SourceRef": {"Entity": tab}}, "Property": c}}
def med(m): return {"Measure": {"Expression": {"SourceRef": {"Entity": "Medidas"}}, "Property": m}}
def proj_col(tab, c, **kw): return {"field": col(tab, c), "queryRef": f"{tab}.{c}", **kw}
def proj_med(m, **kw): return {"field": med(m), "queryRef": f"Medidas.{m}", **kw}
def filtro_in(tab, c, valor):
    return {"Version": 2, "From": [{"Name": "f", "Entity": tab, "Type": 0}],
            "Where": [{"Condition": {"In": {"Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "f"}}, "Property": c}}],
                                            "Values": [[{"Literal": {"Value": valor}}]]}}}]}
def filtro_igual(tab, c, valor):
    return {"Version": 2, "From": [{"Name": "f", "Entity": tab, "Type": 0}],
            "Where": [{"Condition": {"Comparison": {"ComparisonKind": 0,
                       "Left": {"Column": {"Expression": {"SourceRef": {"Source": "f"}}, "Property": c}},
                       "Right": {"Literal": {"Value": valor}}}}}]}
def titulo(texto):
    # sem subtítulo: ligado, o Power BI escreve um automático ("Efeito no lucro por Etapa")
    return {"title": [{"properties": {"show": lit("true"), "text": lit(f"'{texto}'"), "fontSize": lit("13D"), "bold": lit("true")}}],
            "subTitle": [{"properties": {"show": lit("false")}}]}

visuais = []
def visual(nome, pos, v):
    x, y, w, h = pos
    n = len(visuais) + 1
    visuais.append({"$schema": VC, "name": nome,
                    "position": {"x": float(x), "y": float(y), "z": n * 1000, "width": float(w), "height": float(h), "tabOrder": n * 1000},
                    "visual": {**v, "drillFilterOtherVisuals": True}})

# título
visual("51a0c0de00000001", (20, 10, 860, 64), {"visualType": "textbox", "objects": {"general": [{"properties": {"paragraphs": [
    {"textRuns": [{"value": "E se o preço, o custo ou as despesas mudarem?", "textStyle": {"fontSize": "20pt", "fontWeight": "bold", "color": "#1F2A22"}}]},
    {"textRuns": [{"value": "Últimos 12 meses. O preço vale para a receita de vendas e o custo para o custo de produção; IR de 34% sobre a diferença.",
                   "textStyle": {"fontSize": "11pt", "color": "#56605A"}}]}]}}]}})

def slicer_lista(nome, pos, tab, c, cabecalho, padrao):
    visual(nome, pos, {"visualType": "slicer", "objects": {
        "data": [{"properties": {"mode": lit("'Dropdown'")}}],
        "selection": [{"properties": {"singleSelect": lit("true"), "strictSingleSelect": lit("true")}}],
        "header": [{"properties": {"text": lit(f"'{cabecalho}'")}}],
        "general": [{"properties": {"filter": {"filter": filtro_in(tab, c, padrao)}}}]},
        "query": {"queryState": {"Values": {"projections": [proj_col(tab, c, active=True)]}}}})

slicer_lista("51a0c0de00000002", (900, 14, 170, 60), "Calendário", "Ano-Trimestre", "Trimestre", "'2025 T4'")
slicer_lista("51a0c0de00000003", (1080, 14, 180, 60), "Empresa", "Empresa", "Empresa", "'SLC Agrícola'")

# padrão em 0D (decimal), como o Desktop grava: com 0L (inteiro) o Desktop ignorou o padrão,
# o slider aparecia em −30% e a medida usava 0%.
def slider(nome, pos, tab, cabecalho):
    visual(nome, pos, {"visualType": "slicer", "objects": {
        "data": [{"properties": {"mode": lit("'Single'"), "numericStart": lit("0D")}}],
        "header": [{"properties": {"text": lit(f"'{cabecalho}'")}}],
        "general": [{"properties": {"filter": {"filter": filtro_igual(tab, tab, "0D")}}}]},
        "query": {"queryState": {"Values": {"projections": [proj_col(tab, tab, active=True)]}}}})

slider("51a0c0de00000004", (20, 90, 300, 90), "Variação de preço", "Preço de venda")
slider("51a0c0de00000005", (335, 90, 300, 90), "Variação do custo", "Custo de produção")
slider("51a0c0de00000006", (650, 90, 300, 90), "Variação das despesas", "Despesas com vendas e administrativas")

def card(nome, pos, m, rotulo=None, dinheiro=False):
    # valores em R$ mi: sem unidade automática, senão o cartão mostra "123 Mil" para 123 mil milhões
    v = {"visualType": "card", "query": {"queryState": {"Values": {"projections": [proj_med(m, **({"displayName": rotulo} if rotulo else {}))]}}}}
    if dinheiro: v["objects"] = {"labels": [{"properties": {"labelDisplayUnits": lit("1D"), "labelPrecision": lit("0L")}}]}
    visual(nome, pos, v)

card("51a0c0de00000007", (965, 90, 295, 90), "Preço que zera o EBIT")
card("51a0c0de00000008", (20, 195, 295, 100), "Lucro Líquido", "Lucro líquido (R$ mi)", dinheiro=True)
card("51a0c0de00000009", (335, 195, 295, 100), "Lucro Líquido simulado", "Lucro líquido simulado (R$ mi)", dinheiro=True)
card("51a0c0de0000000a", (650, 195, 295, 100), "Margem Líquida simulada", "Margem líquida simulada")
card("51a0c0de0000000b", (965, 195, 295, 100), "Margem EBIT simulada", "Margem EBIT simulada")

etapa = col("Efeito do cenário", "Etapa")
visual("51a0c0de0000000c", (20, 310, 600, 390), {"visualType": "waterfallChart",
    "query": {"queryState": {"Category": {"projections": [proj_col("Efeito do cenário", "Etapa", active=True)]},
                             "Y": {"projections": [proj_med("Efeito no lucro")]}},
              "sortDefinition": {"sort": [{"field": etapa, "direction": "Ascending"}], "isDefaultSort": False}},
    "objects": {"labels": [{"properties": {"show": lit("true"), "labelDisplayUnits": lit("1D"), "labelPrecision": lit("0L")}}],
                "valueAxis": [{"properties": {"labelDisplayUnits": lit("1D")}}]},
    "visualContainerObjects": titulo("Do lucro líquido atual ao simulado (R$ mi)")})

empresa = col("Empresa", "Empresa")
# cabeçalhos curtos e largura fixa: com os nomes das medidas a tabela não cabia em 620px
colunas = [("Margem EBIT", "EBIT", 70), ("Margem EBIT simulada", "EBIT simulada", 80), ("Margem Líquida", "Líquida", 70),
           ("Margem Líquida simulada", "Líquida simulada", 80), ("Preço que zera o EBIT", "Preço que zera o EBIT", 92)]
larguras = [{"properties": {"value": lit(f"{px}D")}, "selector": {"metadata": ref}}
            for ref, px in [("Empresa.Empresa", 112)] + [(f"Medidas.{m}", px) for m, _, px in colunas]]
visual("51a0c0de0000000d", (640, 310, 620, 390), {"visualType": "tableEx",
    "query": {"queryState": {"Values": {"projections": [proj_col("Empresa", "Empresa")] + [proj_med(m, displayName=r) for m, r, _ in colunas]}},
              "sortDefinition": {"sort": [{"field": med("Preço que zera o EBIT"), "direction": "Ascending"}], "isDefaultSort": False}},
    "objects": {"columnWidth": larguras},
    "visualContainerObjects": titulo("Margens de todas as empresas no mesmo cenário")})

filtro_periodo = {"name": "filtroPeriodoSim", "field": col("Período", "Visão"), "type": "Categorical",
                  "filter": filtro_in("Período", "Visão", "'Últimos 12 meses'"),
                  "howCreated": "User", "isHiddenInViewMode": True, "isLockedInViewMode": True}
pagina = {"$schema": PG, "name": "simulador", "displayName": "Simulador", "displayOption": "FitToPage",
          "height": 720, "width": 1280, "filterConfig": {"filters": [filtro_periodo]},
          # a tabela mostra todas as empresas: o filtro de empresa não se aplica a ela
          "visualInteractions": [{"source": "51a0c0de00000003", "target": "51a0c0de0000000d", "type": "NoFilter"}]}

pasta.mkdir(exist_ok=True)
(pasta / "page.json").write_text(json.dumps(pagina, ensure_ascii=False, indent=2), encoding="utf-8")
for v in visuais:
    d = pasta / "visuals" / v["name"]; d.mkdir(parents=True, exist_ok=True)
    (d / "visual.json").write_text(json.dumps(v, ensure_ascii=False, indent=2), encoding="utf-8")
pj = base / "pages.json"; p = json.loads(pj.read_text(encoding="utf-8"))
if "simulador" not in p["pageOrder"]: p["pageOrder"].append("simulador")
pj.write_text(json.dumps(p, ensure_ascii=False, indent=2), encoding="utf-8")
print(len(visuais), "visuais")
