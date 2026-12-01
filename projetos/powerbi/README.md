# Dashboard Power BI · DRE do agro listado

![Power BI](https://img.shields.io/badge/Power%20BI-F2C811?style=flat&logo=powerbi&logoColor=black)
![DAX](https://img.shields.io/badge/DAX-61%20medidas-1E4D36?style=flat)

## Resumo

Modelo e relatório em formato **PBIP** (texto, versionável no GitHub): 16 tabelas, 61 medidas DAX e 5 páginas sobre a DRE de 12 empresas do agro, com um simulador de preço, custo e despesas.

🌐 **[Abrir o painel interativo](https://app.powerbi.com/view?r=eyJrIjoiNDJjNzUxMmMtNzc1NC00YWM4LTlhMDctMDgyNTcyOWM1YjlhIiwidCI6IjI2MGZmOWM5LTM4OGYtNDdiYi04NjlhLTc3YTk1N2JmNzA4MiJ9)**

> **Status:** publicado. As 5 consultas DAX de conferência batem com o pandas no Power BI Desktop, e o Simulador foi testado no link (SLC, preço −10%, custo +5%, despesas −5%: lucro de −R$ 152 mi).

![Página Resumo](imagens/1_resumo.png)

## Objetivos

- Comparar empresas com anos fiscais diferentes pelos mesmos últimos 12 meses.
- Decompor a variação da margem líquida em seis parcelas.
- Simular quanto o preço pode cair antes do prejuízo operacional.

## Perguntas respondidas pelo painel

| Página | Pergunta |
|---|---|
| Resumo | Qual a receita e a margem do grupo e de cada empresa nos últimos 12 meses? |
| Onde a margem se perdeu | A queda veio do custo, das despesas, do financeiro ou do imposto? |
| DRE por empresa | Como cada linha da DRE evoluiu por ano fiscal? |
| Evolução | Como a margem andou trimestre a trimestre? |
| Simulador | O que acontece com o lucro se preço, custo ou despesas mudarem? |

## Páginas

**Onde a margem se perdeu:** cada parcela da margem, em pontos percentuais, 12 meses até dez/2025 × até dez/2022.

![Onde a margem se perdeu](imagens/2_onde_a_margem_se_perdeu.png)

**Simulador:** preço, custo e despesas de −30% a +30%, com o caminho do lucro atual ao simulado.

![Simulador](imagens/5_simulador.png)

<details>
<summary>DRE por empresa e Evolução</summary>

![DRE por empresa](imagens/3_dre_por_empresa.png)

![Evolução](imagens/4_evolucao.png)

</details>

## Principais resultados

- A margem líquida caiu nas 11 empresas comparáveis (12 meses até dez/2022 contra dez/2025).
- Cerradinho Bio, SLC e São Martinho suportam queda de preço de 18% a 23% antes do prejuízo operacional.
- Jalles Machado e Raízen Energia já têm resultado operacional negativo.

## Medidas DAX (exemplos)

```dax
Margem Líquida = DIVIDE ( [Lucro Líquido], [Receita] )

Preço que zera o EBIT =
    VAR receitaVendas = [Receita de vendas]
    RETURN
        IF (
            receitaVendas > 0,
            DIVIDE ( - ( [EBIT] + [Efeito do custo] + [Efeito das despesas] ), receitaVendas )
        )
```

A lista completa de tabelas, medidas, páginas e conferências está em [MODELO.md](MODELO.md).

## Como abrir

1. No Windows, abra `AgroDRE.pbip` no Power BI Desktop. O modelo abre sem dados.
2. Em **Transformar dados → Editar parâmetros**, troque `PastaSaidas` pelo caminho da pasta `saidas/` do repositório na sua máquina, terminando em `\`.
3. Clique em **Atualizar**. As tabelas tratadas já vêm no repositório.
4. Para conferir, cole [`conferencia.dax`](conferencia.dax) na exibição de consulta DAX e compare com [`conferencia.csv`](../../saidas/conferencia.csv).

## Arquivos

| Arquivo | Descrição |
|---|---|
| `AgroDRE.pbip` | Abre o projeto |
| [`AgroDRE.SemanticModel/`](AgroDRE.SemanticModel/definition/) | Modelo em TMDL: tabelas, medidas e relações |
| `AgroDRE.Report/` | Páginas e visuais |
| [`tema/`](tema/) | Tema visual Safra |
| [`imagens/`](imagens/) | Prints das 5 páginas |
| [`MODELO.md`](MODELO.md) | Documentação técnica |

## Fonte dos dados

CVM (DFP e ITR) e Banco Central (IPCA). O tratamento está em [Python](../python/README.md).
