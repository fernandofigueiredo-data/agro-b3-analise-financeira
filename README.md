# DRE do agro listado: quem segurou margem depois do boom?

![Python](https://img.shields.io/badge/Python-3776AB?style=flat&logo=python&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-150458?style=flat&logo=pandas&logoColor=white)
![Power BI](https://img.shields.io/badge/Power%20BI-F2C811?style=flat&logo=powerbi&logoColor=black)
![Dados](https://img.shields.io/badge/dados-CVM%20%2B%20Banco%20Central-1B3F7A?style=flat)

Análise da DRE (Demonstração do Resultado) de **12 empresas do agro com registro na CVM**, de 2019 a 2026, com dados públicos da CVM. O projeto vai do arquivo bruto da CVM até um modelo de Power BI com 61 medidas DAX e um simulador de cenários de preço e custo.

> **Status:** dados tratados e conferidos; modelo do Power BI e as 5 páginas do painel (com o simulador) prontos em formato PBIP e conferidos no Power BI Desktop (as 4 consultas DAX de conferência batem com o pandas). Falta publicar o link do painel.

**Apresentação dos resultados:** [`apresentacao/agro-dre-cvm.pptx`](apresentacao/agro-dre-cvm.pptx), 10 slides com a pergunta de negócio, as respostas (quem segurou margem, onde ela se perdeu, quanto o preço pode cair, o peso da Raízen na média) e o que fazer com elas.

---

> **Sobre a Raízen Energia:** ela ainda não tem ações negociadas na B3 e está em processo para entrar na bolsa como empresa separada. Quem tem ações negociadas hoje é a Raízen S.A.

## Pergunta de negócio

2021 e 2022 foram anos de preço alto para as commodities agrícolas. **Depois do boom, quem segurou margem e onde ela se perdeu: no custo, nas despesas ou no resultado financeiro?**

Quem usa a resposta: um analista de crédito ou de FP&A que precisa saber se a queda de lucro de uma empresa é do ciclo (preço) ou da gestão (despesa e dívida).

## Primeiros resultados

Margens dos **12 meses até dez/2022** comparadas com os **12 meses até dez/2025**. Usar a mesma janela de calendário para todas é o que permite comparar uma usina, que fecha o ano em março, com a SLC, que fecha em dezembro. São 11 empresas: a AgroGalaxy fica fora porque não publicou o 4º trimestre de 2025. A tabela está em ordem da maior para a menor queda de margem líquida.

| Empresa | Segmento | Receita 2025 (R$ bi) | Margem líquida 2022 → 2025 | Bruta da operação | Valor justo | Venda de fazenda | Despesas | Financeiro | IR |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Raízen Energia*** | Cana | 77,0 | 0,2% → −21,9% | −3,5 | — | 0,0 | −8,5 | −5,2 | −4,8 |
| Vittia | Insumos e revenda | 0,8 | 19,9% → 8,1% | −8,6 | 0,0 | 0,0 | −3,8 | −1,3 | +1,9 |
| BrasilAgro** | Grãos e terras | 1,0 | 11,0% → −0,2% | +5,6 | −19,7 | +5,7 | −5,0 | −4,7 | +7,0 |
| Kepler Weber | Armazenagem | 1,5 | 21,1% → 10,5% | −12,2 | 0,0 | 0,0 | −3,4 | −0,4 | +5,4 |
| SLC Agrícola | Grãos e terras | 9,8 | 13,9% → 5,8% | −2,7 | +0,1 | 0,0 | −4,9 | −4,0 | +3,4 |
| Boa Safra | Insumos e revenda | 2,6 | 10,3% → 3,7% | −3,0 | 0,0 | 0,0 | −4,2 | −0,8 | +1,5 |
| São Martinho*** | Cana | 6,9 | 17,3% → 11,1% | −10,0 | — | 0,0 | −7,1 | +2,5 | +8,4 |
| Cerradinho Bio | Cana | 4,2 | 13,5% → 7,7% | +0,4 | +3,0 | 0,0 | −1,1 | −6,7 | −1,3 |
| Três Tentos | Insumos e revenda | 16,4 | 8,3% → 4,9% | 0,0 | 0,0 | 0,0 | −4,5 | +3,0 | −1,8 |
| Nutriplant | Insumos e revenda | 0,2 | 4,8% → 3,2% | −2,8 | 0,0 | 0,0 | −3,2 | −0,7 | +5,1 |
| Jalles Machado* | Cana | 2,3 | 47,5% → 2,0% | −17,0 | −5,0 | 0,0 | −31,9 | +4,3 | +4,1 |

*As seis últimas colunas são a variação em pontos percentuais da receita, e somadas dão a variação da margem líquida. Um número negativo quer dizer que a linha comeu mais da receita em 2025 do que em 2022. "Bruta da operação" é a margem bruta sem dois itens que não vêm de produzir e vender: o valor justo (ganho ou perda com a reavaliação da lavoura e do gado) e o ganho com venda de fazenda, que só a BrasilAgro tem. Empresas de insumos, revenda e armazenagem não têm valor justo.*

- **A margem líquida caiu nas 11 empresas.** Não há exceção.
- **Sem o valor justo e a venda de fazenda, a margem bruta caiu em 8 das 11.** A perda de margem começa no custo de produção ou no preço de venda. As exceções são BrasilAgro (+5,6 pp), Cerradinho (+0,4 pp) e Três Tentos (estável em 15%).
- **Na BrasilAgro, a queda nesta janela veio do valor justo.** O ganho de reavaliação caiu de 25,4% para 5,7% da receita (−19,7 pp) e levou a margem líquida de 11,0% para −0,2%. A margem bruta da operação subiu 5,6 pp, mas continua perto de zero (1,9%). Na visão por ano fiscal, a história é outra: o lucro dependia da venda de terra (veja "BrasilAgro: o lucro de vender fazenda").
- **As despesas operacionais pesaram mais em todas as 11.** Mesmo em quem segurou o custo, a margem líquida caiu por despesa e, na Cerradinho, pelo financeiro (−6,7 pp).
- **Raízen:** a maior empresa do grupo foi de lucro quase zero para prejuízo de 21,9% da receita. A perda vem de todas as linhas ao mesmo tempo: despesas, financeiro, imposto e custo.
- **Três Tentos:** a receita foi de R$ 6,9 bi para 16,4 bi com a margem bruta parada em 15%. Foi a empresa que mais cresceu e a segunda que menos perdeu margem líquida (−3,4 pp).

\* *Jalles Machado: nos 12 meses até dez/2022 a empresa teve R$ 681 mi de "outras receitas operacionais", 37% da receita. R$ 526 mi vieram de um trimestre só (out–dez/2022), quando nos outros o normal é perto de R$ 50 mi. A CVM não detalha essa linha. A margem de 47,5% não é uma base justa de comparação.*

\*\* *BrasilAgro: o custo já inclui o valor justo realizado na venda da safra, parte que a CVM não abre. Por isso a margem bruta da operação de 2022 fica negativa (−3,7%), e a leitura dessa coluna para a BrasilAgro é aproximada. A venda de fazenda se concentra no 4º trimestre do ano fiscal (abr–jun), então a janela de 12 meses até dezembro pega pouco dela.*

\*\*\* *São Martinho e Raízen não abrem o valor justo na DRE da CVM. Nas duas, o valor justo fica dentro da margem bruta e não dá para separar com estes dados.*

### Valor justo dos ativos biológicos

Empresas de cana e grãos reavaliam a lavoura e o gado a preço de mercado, e esse ganho ou perda entra na receita ou no custo. Peso na receita, pela DFP anual:

| Empresa | Onde entra | Efeito líquido |
|---|---|---|
| BrasilAgro | Receita | De 43,2% (2020/21) para 3,5% (2025/26) |
| Jalles Machado | Custo | De +16,3 pp (2020/21) a −16,2 pp (2025/26). Sem ele, a margem bruta de 2025/26 seria perto de 18%, e não 1,9% |
| SLC Agrícola | Ganho na receita, realização no custo | Pequeno: entre −2,1 e +2,1 pp, com exceção de 2021 (+8,5 pp) |
| Cerradinho Bio | Custo | Pequeno: entre −3,3 e +1,9 pp |
| São Martinho e Raízen | Não abrem a linha na CVM | Não é possível separar com estes dados |

**Limites desta leitura:** os números são de 12 meses montados com trimestres do ITR. O valor justo e a venda de fazenda por trimestre estão em `saidas/f_valor_justo_trimestral.parquet` e `saidas/f_venda_fazenda_trimestral.parquet`, achados pela descrição da conta em cada documento. Os números saem de `scripts/resumo_margens.py`.

### BrasilAgro: o lucro de vender fazenda

A BrasilAgro compra terra barata, desenvolve a fazenda e vende depois. O ganho com a venda entra na receita, numa linha que a CVM traz como conta livre ("Ganho com venda de fazenda"). Como a venda acontece em poucos trimestres, a leitura justa é por ano fiscal (julho a junho), pela DFP:

| Ano fiscal | Receita (R$ mi) | Ganho com venda de fazenda | Lucro antes dos impostos | Lucro antes dos impostos sem a venda | Margem líquida publicada |
|---|---:|---:|---:|---:|---:|
| 2019/20 | 705 | 61 | 134 | 72 | 17,0% |
| 2020/21 | 1.221 | 53 | 298 | 245 | 26,0% |
| 2021/22 | 1.919 | 252 | 637 | 386 | 27,1% |
| 2022/23 | 1.280 | 346 | 282 | −64 | 21,0% |
| 2023/24 | 1.059 | 248 | 192 | −57 | 21,4% |
| 2024/25 | 1.172 | 180 | 125 | −55 | 11,8% |
| 2025/26 | 925 | 2 | −147 | −149 | −9,7% |

- **De 2022/23 a 2024/25, a venda de fazenda deu mais que o lucro inteiro.** Sem ela, a empresa teria prejuízo antes dos impostos nos três anos, de R$ 55 a 64 mi. A margem líquida de 21% em 2022/23 e 2023/24 veio de vender terra, não de plantar.
- **Em 2025/26 quase não houve venda (R$ 2 mi)**, e o prejuízo da operação apareceu inteiro: −R$ 147 mi antes dos impostos.
- **Conferido com a empresa:** o ganho de R$ 346,1 mi em 2022/23 é o mesmo que a BrasilAgro divulgou no release do ano-safra ([InfoMoney](https://www.infomoney.com.br/?p=2235671)).
- O "sem a venda" tira o ganho bruto e não desconta o imposto sobre ele, que a CVM não separa. Os números saem de `saidas/f_venda_fazenda_trimestral.parquet` e `saidas/f_dre_anual.parquet`.

### Simulador: quanto o preço pode cair?

A página "Simulador" do painel muda o preço de venda, o custo de produção e as despesas com vendas e administrativas (de −30% a +30%) e recalcula a DRE dos últimos 12 meses. O imposto sobre a diferença usa a alíquota nominal de 34% (IRPJ e CSLL). Um gráfico em cascata mostra o caminho do lucro atual ao simulado.

A medida "Preço que zera o EBIT" diz quanto o preço pode cair, com custo e despesas parados, até o resultado operacional chegar a zero. Nos 12 meses até dez/2025:

| Empresa | Folga de preço até o EBIT zerar |
|---|---:|
| Cerradinho Bio | −23,4% |
| SLC Agrícola | −21,2% |
| São Martinho | −18,1% |
| Kepler Weber | −13,0% |
| Vittia | −8,8% |
| Nutriplant | −3,6% |
| Boa Safra | −3,5% |
| Três Tentos | −3,3% |
| BrasilAgro | −2,3% |
| Jalles Machado | já negativo (+0,9%) |
| Raízen Energia | já negativo (+10,5%) |

- **Cerradinho, SLC e São Martinho aguentam uma queda de preço de 18% a 23%** antes do prejuízo operacional.
- **Nas revendas (Três Tentos, Boa Safra, Nutriplant), a folga é de 3% a 4%.** Mas nelas preço e custo andam juntos: quando o preço do insumo cai, o custo de compra também cai. Para elas, o cenário que faz sentido mexe nos dois ao mesmo tempo.
- **Jalles e Raízen já operam com EBIT negativo:** precisariam de preço 0,9% e 10,5% maior só para empatar.
- **Exemplo:** na SLC, com preço −10%, custo +5% e despesas −5%, o lucro de 12 meses vai de R$ 565 mi para um prejuízo de R$ 152 mi.

**Simplificações:** o preço vale para toda a receita de vendas, sem efeito no volume; o imposto de 34% não considera prejuízo fiscal acumulado nem incentivos. Os números saem de `scripts/resumo_margens.py` (`saidas/folga_preco.csv`).

## Como os dados foram tratados

| Etapa | Onde | O que mostra |
|---|---|---|
| Limpeza passo a passo | [`notebooks/01_limpeza_dre.ipynb`](notebooks/01_limpeza_dre.ipynb) | A DRE anual limpa em pandas, um passo por célula, com o motivo de cada decisão. O resultado bate linha a linha com o do pipeline (1.867 linhas, diferença de R$ 0) |
| Pipeline completo | [`scripts/pipeline_cvm.py`](scripts/pipeline_cvm.py) | Baixa os dados, monta a DRE trimestral e grava as tabelas do Power BI |
| Conferências | [`saidas/checagens.csv`](saidas/checagens.csv) | 17 alertas, como trimestres refeitos depois, falta de ITR antes do IPO e acumulados corrigidos |
| Painel Power BI | [`powerbi/`](powerbi/README.md) | Modelo em TMDL (texto): 16 tabelas, 61 medidas, grupo de cálculo "Últimos 12 meses" e "Variação 3 anos" e parâmetros de cenário. Relatório com 5 páginas: Resumo, Onde a margem se perdeu, DRE por empresa, Evolução e Simulador |

Decisões principais:

- **DRE consolidada**, com a individual só quando a empresa ainda não tinha controladas (Boa Safra e Três Tentos em 2020 e 2021).
- **4º trimestre calculado:** a CVM não publica o 4º trimestre isolado. Ele é o ano da DFP menos os 9 meses do ITR.
- **Erro na fonte corrigido:** no ITR de mar/2022 da BrasilAgro, o acumulado de 9 meses traz o imposto com o sinal trocado (+R$ 126 mi, quando a soma dos trimestres dá −R$ 126 mi). Sem a correção, o 4º trimestre sairia com prejuízo de R$ 222 mi, quando o certo é um lucro de R$ 31 mi. O pipeline confere o acumulado com a soma dos trimestres e, quando o ITR seguinte traz o valor corrigido, usa esse valor.
- **Ano fiscal da safra:** as usinas fecham o ano em março e a BrasilAgro em junho. Comparações entre empresas usam sempre os mesmos 12 meses do calendário.
- **Visão anual × trimestral:** quando uma empresa refaz um trimestre depois, os 4 trimestres deixam de somar o ano. A visão anual usa a DFP, e a trimestral usa o ITR. As diferenças estão em `checagens.csv`.

## Estrutura

```
agro-dre-cvm/
├── README.md
├── notebooks/
│   └── 01_limpeza_dre.ipynb     ← limpeza da DRE anual em pandas
├── scripts/
│   ├── pipeline_cvm.py          ← baixa e trata tudo
│   ├── resumo_margens.py        ← números de "Primeiros resultados" e do simulador
│   ├── gerar_conferencia.py     ← valores esperados das medidas DAX
│   ├── gerar_pagina_simulador.py ← página Simulador do relatório (PBIR)
│   └── verificar_modelo.py      ← confere a estrutura do modelo TMDL
├── saidas/                      ← tabelas tratadas (Parquet e CSV)
├── powerbi/                     ← projeto PBIP em AgroDRE_reorganizado/ (modelo + relatório)
├── apresentacao/                ← apresentação dos resultados (.pptx) e o script que a gera
└── dados/                       ← brutos, fora do GitHub (veja abaixo)
```

## Como rodar

Precisa do [uv](https://docs.astral.sh/uv/), que instala o Python e as bibliotecas sozinho.

```bash
uv run scripts/pipeline_cvm.py
```

Na primeira vez, esse comando baixa cerca de 300 MB da CVM e do Banco Central para `dados/`. Depois disso, o tratamento leva uns 15 segundos.

```bash
uv run scripts/resumo_margens.py
```

```bash
uv run --with pandas --with pyarrow --with jupyterlab jupyter lab notebooks/01_limpeza_dre.ipynb
```

Para abrir o modelo no Power BI Desktop, siga [`powerbi/README.md`](powerbi/README.md).

## Fontes

| Dado | Fonte | Período |
|---|---|---|
| DRE anual (DFP) | [CVM, dados abertos](https://dados.cvm.gov.br/dataset/cia_aberta-doc-dfp) | 2020–2026 |
| DRE trimestral (ITR) | [CVM, dados abertos](https://dados.cvm.gov.br/dataset/cia_aberta-doc-itr) | 2019–2026 |
| Cadastro das empresas | [CVM, dados abertos](https://dados.cvm.gov.br/dataset/cia_aberta-cad) | atual |
| IPCA mensal (série 433) | [Banco Central, SGS](https://www3.bcb.gov.br/sgspub) | jan/2019–set/2026 |

**As 12 empresas:** Raízen Energia, São Martinho, Jalles Machado e Cerradinho Bio (cana); SLC Agrícola e BrasilAgro (grãos e terras); Três Tentos, Vittia, Nutriplant, Boa Safra e AgroGalaxy (insumos e revenda); Kepler Weber (armazenagem). Holdings, bancos e empresas de royalties ou arrendamento ficaram de fora.

## Próximos passos

- [x] Separar o valor justo dos ativos biológicos da margem bruta.
- [x] Montar as páginas do painel.
- [ ] Abrir no Power BI Desktop, conferir as páginas, pôr os prints aqui e publicar o link.
- [x] Simulador de cenários (preço, custo e despesas) no Power BI.
- [x] Separar o ganho com venda de fazenda da BrasilAgro.
