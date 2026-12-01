# DRE do agro listado: quem segurou margem depois do boom?

![Python](https://img.shields.io/badge/Python-3776AB?style=flat&logo=python&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-150458?style=flat&logo=pandas&logoColor=white)
![Power BI](https://img.shields.io/badge/Power%20BI-F2C811?style=flat&logo=powerbi&logoColor=black)
![Dados](https://img.shields.io/badge/dados-CVM%20%2B%20Banco%20Central-1B3F7A?style=flat)

**[▶ Abrir o painel interativo no Power BI](https://app.powerbi.com/view?r=eyJrIjoiNDJjNzUxMmMtNzc1NC00YWM4LTlhMDctMDgyNTcyOWM1YjlhIiwidCI6IjI2MGZmOWM5LTM4OGYtNDdiYi04NjlhLTc3YTk1N2JmNzA4MiJ9)**

2021 e 2022 foram anos de preço alto para as commodities agrícolas. **Depois do boom, a margem se perdeu no custo, nas despesas ou nos juros?** A pergunta interessa a quem analisa crédito ou faz FP&A e precisa separar o que é ciclo de preço do que é gestão e dívida.

## In English

Did listed Brazilian agribusiness companies keep their margins after the 2021–2022 commodity boom? Income statements of 12 companies (CVM DFP and ITR filings, 2019–2026) plus IPCA inflation, processed in Python and modeled in Power BI (61 DAX measures, 5 pages, interactive report linked above), with a 10-slide deck.

Comparing the 12 months to Dec/2022 with the 12 months to Dec/2025 across 11 companies:

- **Net margin fell in all 11** (smallest drops: Nutriplant −1.6 pp, Três Tentos −3.4 pp), and operating expenses weighed more in all 11.
- **Gross margin fell in 8**, pointing to costs or selling prices, and **the financial result worsened in 8**.
- Q4 is derived as annual filing minus the 9-month filing, fiscal years are aligned to calendar windows, and a sign error in the source data is corrected. The analysis describes what changed; it does not prove causes.

## A resposta

Comparando os 12 meses até dez/2022 com os 12 meses até dez/2025, em 11 empresas:

- **A margem líquida caiu nas 11.** Quem menos perdeu foi a Nutriplant (−1,6 ponto percentual) e a Três Tentos (−3,4).
- **As despesas operacionais pesaram mais nas 11.**
- **A margem bruta da operação caiu em 8**, o que aponta para custo ou preço de venda.
- **O resultado financeiro piorou em 8.**

![Margem líquida por empresa, 2022 e 2025](projetos/python/margem_liquida.png)

> A margem de 2022 da Jalles Machado inclui receitas fora do normal. A Raízen Energia ainda não tem ações negociadas na B3 e está em processo para entrar na bolsa; quem tem ações negociadas hoje é a Raízen S.A.

## Projetos

### 🐍 Tratamento e análise em Python
**Ferramentas:** Python, pandas, matplotlib, Jupyter  
**Dados:** CVM (DFP e ITR, 2019–2026) e IPCA, 12 empresas  
**Resultado principal:** o notebook e o pipeline chegam às mesmas 1.867 linhas da DRE anual, com diferença de R$ 0  
📁 [Ver projeto](projetos/python/README.md)

### 📈 Dashboard em Power BI
**Ferramentas:** Power BI Desktop (PBIP/TMDL), DAX  
**Dados:** tabelas tratadas em [`saidas/`](saidas/)  
**Resultado principal:** 61 medidas e 5 páginas; as 5 consultas de conferência batem com o pandas  
📁 [Ver projeto](projetos/powerbi/README.md) | 🌐 [Ver painel online](https://app.powerbi.com/view?r=eyJrIjoiNDJjNzUxMmMtNzc1NC00YWM4LTlhMDctMDgyNTcyOWM1YjlhIiwidCI6IjI2MGZmOWM5LTM4OGYtNDdiYi04NjlhLTc3YTk1N2JmNzA4MiJ9)

![Painel: onde a margem se perdeu](projetos/powerbi/imagens/2_onde_a_margem_se_perdeu.png)

### 🖥️ Apresentação
10 slides com a pergunta, as respostas e o que fazer com elas: [`agro-dre-cvm.pptx`](apresentacao/agro-dre-cvm.pptx)

## Como o projeto funciona

```
CVM + Banco Central → pipeline em Python → saidas/ (Parquet e CSV) → modelo e painel no Power BI
```

Três cuidados mudam o resultado:

- **4º trimestre calculado:** ano da DFP menos os 9 meses do ITR.
- **Anos fiscais diferentes:** a comparação usa sempre os mesmos 12 meses do calendário.
- **Erro na fonte:** o acumulado de 9 meses da BrasilAgro em mar/2022 traz o imposto com o sinal trocado, e o pipeline corrige.

## Limites

- São 12 empresas escolhidas, não o setor inteiro. A AgroGalaxy fica fora da comparação por falta do 4º trimestre de 2025.
- A comparação usa duas janelas de 12 meses e descreve o que mudou; não prova a causa.
- São Martinho e Raízen não separam o valor justo da lavoura na DRE.
- O simulador não considera efeito no volume vendido.

## Stack

| Categoria | Ferramentas |
|---|---|
| Linguagens | Python 3.11+, DAX |
| Análise | pandas, Jupyter |
| Visualização | Power BI, matplotlib |
| Reprodutibilidade | uv, Git |

## Como rodar

```bash
uv run projetos/python/scripts/pipeline_cvm.py
```

Os demais comandos estão em [Python](projetos/python/README.md) e o painel em [Power BI](projetos/powerbi/README.md).

## Estrutura

```
├── README.md
├── projetos/
│   ├── python/          ← notebook, scripts, gráficos e resultados
│   └── powerbi/         ← projeto PBIP, tema e documentação do modelo
├── saidas/              ← tabelas tratadas
├── apresentacao/        ← slides e o script que os gera
└── dados/               ← brutos, baixados pelo pipeline (fora do GitHub)
```

## Contato

[![LinkedIn](https://img.shields.io/badge/LinkedIn-0077B5?style=flat&logo=linkedin&logoColor=white)](https://www.linkedin.com/in/fernandofigueiredoalves/)

- LinkedIn: [linkedin.com/in/fernandofigueiredoalves](https://www.linkedin.com/in/fernandofigueiredoalves/)
- GitHub: [fernandofigueiredo-data](https://github.com/fernandofigueiredo-data)

---

*Dados: [CVM, dados abertos](https://dados.cvm.gov.br/) e [Banco Central do Brasil](https://www3.bcb.gov.br/sgspub).*
