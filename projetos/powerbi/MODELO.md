# Detalhes do modelo Power BI

[← voltar](README.md)

## Tabelas

| Tabela | Tipo | Conteúdo |
|---|---|---|
| `DRE Trimestral` | fato | Valor por empresa × conta × trimestre fiscal, ligado ao calendário pela data de fim |
| `DRE Anual` | fato | Valor por empresa × conta × ano fiscal, como publicado na DFP |
| `Valor Justo` | fato | Ganho ou perda com valor justo de ativo biológico por empresa × trimestre, e se ele está na receita ou no custo |
| `Venda de Fazenda` | fato | Ganho com venda de fazenda por trimestre (só a BrasilAgro, dentro da receita) |
| `Empresa` | dimensão | 12 empresas, segmento, mês de fechamento do ano, situação |
| `Conta` | dimensão | 25 contas fixas da CVM, hierarquia `DRE` (Grupo → Linha) |
| `Calendário` | dimensão (DAX) | 2019–2026, ano-trimestre, índice do IPCA do mês |
| `IPCA` | apoio (oculta) | IPCA mensal e índice de base 100 em jan/2019 |
| `Período` | grupo de cálculo | Período selecionado · Últimos 12 meses · 12 meses, ano anterior · Variação 12 meses · Variação 12 meses % · 12 meses, 3 anos antes · Variação 3 anos |
| `Indicador` | parâmetro de campo | Margem bruta · Margem EBIT · Margem líquida |
| `Moeda` | seletor | Nominal · Real (IPCA) |
| `Variação de preço`, `Variação do custo`, `Variação das despesas` | parâmetros (DAX) | De −30% a +30%, de 1 em 1, para o simulador |
| `Efeito do cenário` | apoio (DAX) | Etapas do gráfico em cascata: lucro atual, preço, custo, despesas, IR |
| `Medidas` | medidas | 61 medidas em 10 pastas (o simulador tem 3 subpastas) |

## Medidas principais

- **Base:** `Valor` (troca entre nominal e corrigido pelo IPCA conforme a tabela `Moeda`), `Valor Anual (DFP)`, `Data de referência`, `Empresas com dados`.
- **Unidade:** as tabelas fato guardam reais; as medidas de valor devolvem **R$ milhões** (a divisão por 1e6 está nas 4 medidas base: `Valor`, `Valor Anual (DFP)`, `Valor Justo` e `Venda de Fazenda`). O formato é `#,##0`, sem o `,,` de escala: com a cultura pt-BR, o Power BI não aplica essa escala nas tabelas e aplica duas vezes nos cartões.
- **DRE:** `Valor DRE` e `AV %` para a matriz com a hierarquia `Conta[DRE]`; versões "(ano fiscal)" e `AH % (ano fiscal)`.
- **Linhas da DRE:** Receita, Custo, Lucro Bruto, Despesas Operacionais, EBIT, Resultado Financeiro, Lucro antes dos Impostos, IR e CSLL, Lucro Líquido.
- **Margens:** bruta, EBIT, líquida, custo/receita, despesas/receita.
- **Crescimento:** `CAGR Receita`, com o período lido do filtro. Corrige o CAGR com anos fixos do case da WEG.
- **Comparação:** `Indicador selecionado`, `Mediana do segmento`, `Diferença para a mediana`, `Posição no segmento`.
- **Valor justo:** `Valor Justo` e `Margem Bruta sem Valor Justo`.
- **Venda de fazenda:** `Venda de Fazenda` e `Margem Bruta da Operação` (sem valor justo e sem venda de fazenda).
- **Ponte da margem:** `Ponte: Bruta da operação`, `Ponte: Valor justo`, `Ponte: Venda de fazenda`, `Ponte: Despesas`, `Ponte: Financeiro`, `Ponte: IR`. As seis, em % da receita, somadas dão a margem líquida. Com o item "Variação 3 anos", mostram quanto cada parcela mudou em pontos percentuais.
- **Simulador:** premissas (`Cenário: preço`, `Cenário: custo`, `Cenário: despesas`, `Alíquota do IR no cenário`), bases (`Receita de vendas`, `Custo de produção`, `Despesas com vendas e administrativas`), efeitos (`Efeito do preço`, `Efeito do custo`, `Efeito das despesas`, `Efeito no IR`, `Efeito no lucro`) e resultados (`Receita simulada`, `EBIT simulado`, `Lucro Líquido simulado`, margens simuladas, `Variação do lucro líquido` e `Preço que zera o EBIT`).

## Páginas do relatório

| Página | Filtro fixo (oculto) | O que mostra |
|---|---|---|
| Resumo | Últimos 12 meses | Receita e margens do grupo, margem líquida por empresa e tabela com margem bruta da operação. Filtros: trimestre (padrão 2025 T4) e segmento |
| Onde a margem se perdeu | Variação 3 anos | Barra empilhada e tabela com as seis parcelas da ponte por empresa, em pontos percentuais. Com 2025 T4, compara com os 12 meses até dez/2022. O total só inclui empresas com as duas janelas completas |
| DRE por empresa | — | Matriz da DRE (Grupo → Linha) por ano fiscal da DFP, receita por ano e as ressalvas de leitura. Filtro de empresa (padrão São Martinho) |
| Evolução | Últimos 12 meses, de 2020 T1 a 2026 T2 | Margem líquida e margem bruta da operação de 12 meses, trimestre a trimestre, por empresa. Filtro de segmento (padrão Cana) |
| Simulador | Últimos 12 meses | Três controles deslizantes (preço, custo, despesas), cartões com lucro e margens simulados e o preço que zera o EBIT, cascata do lucro atual ao simulado e tabela com todas as empresas no mesmo cenário. Filtros: trimestre (padrão 2025 T4) e empresa (padrão SLC Agrícola; a tabela ignora esse filtro) |

## Regras de uso

- **Comparar empresas:** use o item **Últimos 12 meses** do grupo `Período`. Ele soma os 4 trimestres que terminam na data e descarta empresas sem os 4. É isso que permite comparar a São Martinho (ano fiscal até março) com a SLC (até dezembro).
- **Visão anual:** use as medidas "(ano fiscal)", que leem a DFP. Os 4 trimestres podem não somar o ano quando a empresa refez um trimestre depois (`../../saidas/checagens.csv`).
- **Variação 3 anos:** só entra empresa com as duas janelas completas, e a margem líquida e as seis parcelas da ponte saem em pontos percentuais (multiplicadas por 100, com o sufixo "pp"). A consulta 5 de `conferencia.dax` confere o total.
- **Margens:** a variação que faz sentido é **Variação 12 meses**, em pontos percentuais. A "Variação 12 meses %" mede a variação relativa da própria margem.
- **Simulador:** a variação de preço vale para a receita de vendas, sem valor justo e sem venda de fazenda, e não muda o volume. O imposto sobre a diferença usa 34% fixo, sem prejuízo fiscal acumulado nem incentivos. Nas revendas, preço e custo andam juntos: mexa nos dois.
- **Total de segmento no CAGR:** o conjunto de empresas pode mudar entre o início e o fim (a Cerradinho, por exemplo, não tem 2021 completo).

## Conferências feitas

- `../python/scripts/verificar_modelo.py` confere que:
  - todas as referências `Tabela[Coluna]` e `[Medida]` do DAX existem;
  - as colunas lidas pelo Power Query existem no Parquet;
  - as relações, ordenações e hierarquias apontam para colunas que existem;
  - os parênteses fecham e a indentação é por tabs.
- Testado com erros plantados de propósito: pegou os 6.
- Os 7 arquivos JSON do projeto (`.pbip`, `.pbir`, `.pbism`, `report.json`, `version.json`, `pages.json` e `page.json`) foram validados contra os schemas oficiais da Microsoft. A primeira abertura acusou `layoutOptimization` ausente em `report.json`, e isso já foi corrigido.
- `../python/scripts/gerar_conferencia.py` calcula em pandas os valores esperados de quatro medidas: receita e lucro dos 12 meses, margem EBIT, mediana do segmento e CAGR. O resultado vai para `../../saidas/conferencia.csv`.
- As medidas de valor justo e da ponte foram conferidas no motor DAX do pbix-mcp, com os dados carregados numa cópia do modelo. Nos 12 meses de 2025, os valores das 12 empresas batem com `../python/scripts/resumo_margens.py`.
- Os 44 arquivos JSON do relatório (páginas, visuais, filtros) passam nos schemas oficiais da Microsoft, e os 77 campos usados nos visuais existem no modelo. O pbix-mcp abre o projeto e lê as 5 páginas.
- As medidas de venda de fazenda e do simulador foram conferidas no motor DAX do pbix-mcp, numa cópia com os dados. A margem bruta da operação da BrasilAgro em 2025 (1,9%) bate com `resumo_margens.py`. Na SLC, o cenário de teste (preço −10%, custo +5%, despesas −5%) dá lucro de −R$ 152 mi no DAX e em `gerar_conferencia.py`, e o preço que zera o EBIT (−21,2%) bate com `../../saidas/folga_preco.csv`. A consulta 4 de `conferencia.dax` repete essa conferência no Desktop.
- **No Power BI Desktop:** as 5 consultas de `conferencia.dax` batem com o pandas (conferido em 01/12/2026).
- **No link publicado:** com preço −10%, custo +5% e despesas −5%, o lucro simulado da SLC dá −152 e a cascata mostra as quatro etapas.

## Como o relatório foi montado

As páginas foram criadas com o pbix-mcp (`pbix_open_pbip`, `pbix_add_page`, `pbix_add_visual`, `pbix_set_filters`, `pbix_format_visual`). Ao salvar, o pbix-mcp reescreve o modelo TMDL inteiro, troca o `sourceColumn` pelos nomes das colunas do modelo (o que quebraria a leitura dos Parquet) e apaga os comentários. Por isso só o relatório foi aproveitado do pbix-mcp: o modelo em `AgroDRE.SemanticModel/` é a versão escrita à mão.

A página Simulador foi gerada por `../python/scripts/gerar_pagina_simulador.py`, direto no formato PBIR, seguindo o mesmo formato das páginas do pbix-mcp. Assim o modelo não passou pelo save do pbix-mcp. Depois, o projeto foi aberto no pbix-mcp para conferir que ele lê as 5 páginas e os 13 visuais do simulador.

## Tema visual (Safra)

O relatório usa o tema personalizado **Safra · Agro DRE** (`tema/safra-agro-dre.json`, registrado em `AgroDRE.Report/StaticResources/RegisteredResources/SafraAgroDRE.json`), aplicado com o `pbix_set_theme` do pbix-mcp. Cores do campo (lavoura, soja, terra roxa, irrigação, ipê) numa ordem validada para daltonismo, Segoe UI, fundo de página `#FAF9F5`, visuais brancos com borda de 1px e cabeçalho de tabela verde-mata `#1E4D36`. Os visuais não têm cor fixa, exceto a ponte da margem, que fixa uma cor por parcela. O tema passa no schema oficial `reportThemeSchema-2.159.json`.
