# Reorganização de layout · AgroDRE

Skill `reorganizar-layout-power-bi` (repositório powerbi-layout-agent-automation). Grid 1280×720: unidade 8, margens 24, calha 16, 12 colunas de 88 px.

Nota de layout: 54,8 → 95,9.

## Resumo

| Visual | Antes (x, y · L×A) | Depois (x, y · L×A) |
|---|---|---|
| Título e subtítulo (textbox) | 20, 10 · 900×64 | 24, 24 · 816×64 |
| Filtro Ano-Trimestre (slicer) | 940, 14 · 150×60 | 856, 24 · 192×64 |
| Filtro Segmento (slicer) | 1100, 14 · 160×60 | 1064, 24 · 192×64 |
| Receita (card) | 20, 90 · 295×100 | 24, 104 · 296×96 |
| Margem bruta da operação (card) | 335, 90 · 295×100 | 336, 104 · 296×96 |
| Margem EBIT (card) | 650, 90 · 295×100 | 648, 104 · 296×96 |
| Margem líquida (card) | 965, 90 · 295×100 | 960, 104 · 296×96 |
| Margem líquida por empresa (clusteredBarChart) | 20, 210 · 560×490 | 24, 216 · 504×480 |
| Margens dos últimos 12 meses, por empresa (tableEx) | 600, 210 · 660×490 | 544, 216 · 712×480 |

## Onde a margem se perdeu

| Visual | Antes (x, y · L×A) | Depois (x, y · L×A) |
|---|---|---|
| Título e subtítulo (textbox) | 20, 10 · 900×64 | 24, 24 · 816×64 |
| Filtro Ano-Trimestre (slicer) | 940, 14 · 150×60 | 856, 24 · 192×64 |
| Filtro Segmento (slicer) | 1100, 14 · 160×60 | 1064, 24 · 192×64 |
| Variação de cada parcela da margem (pp da receita) (barChart) | 20, 90 · 620×610 | 24, 104 · 608×592 |
| Margem líquida e parcelas: variação em pontos percentuais (tableEx) | 660, 90 · 600×610 | 648, 104 · 608×592 |

## DRE por empresa

| Visual | Antes (x, y · L×A) | Depois (x, y · L×A) |
|---|---|---|
| Título e subtítulo (textbox) | 20, 10 · 1000×64 | 24, 24 · 816×64 |
| Filtro Empresa (slicer) | 1060, 14 · 200×60 | 1064, 24 · 192×64 |
| DRE consolidada (R$ milhões) (pivotTable) | 20, 90 · 840×610 | 24, 104 · 816×592 |
| Receita líquida por ano fiscal (R$ mi) (clusteredColumnChart) | 880, 90 · 380×300 | 856, 104 · 400×296 |
| Como ler com cuidado (textbox) | 880, 410 · 380×290 | 856, 416 · 400×280 |

## Evolução

| Visual | Antes (x, y · L×A) | Depois (x, y · L×A) |
|---|---|---|
| Título e subtítulo (textbox) | 20, 10 · 1000×64 | 24, 24 · 816×64 |
| Filtro Segmento (slicer) | 1060, 14 · 200×60 | 1064, 24 · 192×64 |
| Margem líquida, últimos 12 meses (lineChart) | 20, 90 · 1240×300 | 24, 104 · 1232×288 |
| Margem bruta da operação, últimos 12 meses (lineChart) | 20, 400 · 1240×300 | 24, 408 · 1232×288 |

## Simulador

| Visual | Antes (x, y · L×A) | Depois (x, y · L×A) |
|---|---|---|
| Título e subtítulo (textbox) | 20, 10 · 860×64 | 24, 24 · 816×64 |
| Filtro Ano-Trimestre (slicer) | 900, 14 · 170×60 | 856, 24 · 192×64 |
| Filtro Empresa (slicer) | 1080, 14 · 180×60 | 1064, 24 · 192×64 |
| Preço de venda (slicer) | 20, 90 · 300×90 | 24, 104 · 296×96 |
| Custo de produção (slicer) | 335, 90 · 300×90 | 336, 104 · 296×96 |
| Despesas (slicer) | 650, 90 · 300×90 | 648, 104 · 296×96 |
| Preço que zera o EBIT (card) | 965, 90 · 295×90 | 960, 104 · 296×96 |
| Lucro líquido (card) | 20, 195 · 295×100 | 24, 216 · 296×96 |
| Lucro líquido simulado (card) | 335, 195 · 295×100 | 336, 216 · 296×96 |
| Margem líquida simulada (card) | 650, 195 · 295×100 | 648, 216 · 296×96 |
| Margem EBIT simulada (card) | 965, 195 · 295×100 | 960, 216 · 296×96 |
| Do lucro líquido atual ao simulado (R$ mi) (waterfallChart) | 20, 310 · 600×390 | 24, 328 · 608×368 |
| Margens de todas as empresas no mesmo cenário (tableEx) | 640, 310 · 620×390 | 648, 328 · 608×368 |
