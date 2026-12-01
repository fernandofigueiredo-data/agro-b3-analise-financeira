# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas>=2.2", "pyarrow>=16"]
# ///
"""Calcula, fora do Power BI, os valores que as medidas devem retornar, para conferir o modelo.

Replica as regras do grupo de cálculo "Últimos 12 meses" (4 trimestres terminando na data,
só empresas com os 4), da medida "CAGR Receita", da margem bruta da operação e do simulador
(cenário de teste: preço −10%, custo +5%, despesas −5%, IR de 34% sobre a diferença). Compare com o resultado de projetos/powerbi/conferencia.dax.

Uso (a partir da raiz do repositório):
    uv run projetos/python/scripts/gerar_conferencia.py
"""

from pathlib import Path

import pandas as pd

SAIDAS = Path(__file__).resolve().parents[3] / "saidas"
DATA_REF = pd.Timestamp("2025-12-31")
CENARIO = {"preco": -0.10, "custo": 0.05, "despesas": -0.05}
ALIQUOTA_IR = 0.34


def ultimos_12_meses(trimestral: pd.DataFrame, fim: pd.Timestamp) -> pd.DataFrame:
    """Soma por empresa e conta dos 4 trimestres que terminam em `fim`; descarta empresas incompletas."""
    janela = trimestral[(trimestral.dt_fim > fim - pd.DateOffset(months=12)) & (trimestral.dt_fim <= fim)]
    completas = janela.groupby("cnpj").dt_fim.nunique().loc[lambda s: s == 4].index
    janela = janela[janela.cnpj.isin(completas)]
    return janela.pivot_table(index="cnpj", columns="cd_conta", values="valor", aggfunc="sum")


def soma_12_meses(df: pd.DataFrame, fim: pd.Timestamp, linha: str | None = None) -> pd.Series:
    janela = df[(df.dt_fim > fim - pd.DateOffset(months=12)) & (df.dt_fim <= fim)]
    if linha:
        janela = janela[janela.linha == linha]
    return janela.groupby("cnpj").valor.sum()


def main() -> None:
    trimestral = pd.read_parquet(SAIDAS / "f_dre_trimestral.parquet")
    valor_justo = pd.read_parquet(SAIDAS / "f_valor_justo_trimestral.parquet")
    venda_fazenda = pd.read_parquet(SAIDAS / "f_venda_fazenda_trimestral.parquet")
    empresa = pd.read_parquet(SAIDAS / "d_empresa.parquet").set_index("cnpj")[["empresa", "segmento"]]

    atual = ultimos_12_meses(trimestral, DATA_REF)
    c = empresa.join(atual[["3.01", "3.02", "3.03", "3.04.01", "3.04.02", "3.05", "3.11"]], how="inner")
    c["receita_12m_mi"] = c["3.01"] / 1e6
    c["lucro_liquido_12m_mi"] = c["3.11"] / 1e6
    c["margem_ebit_12m"] = c["3.05"] / c["3.01"]
    c["mediana_ebit_segmento"] = c.groupby("segmento").margem_ebit_12m.transform("median")

    vj_receita = c.index.map(soma_12_meses(valor_justo, DATA_REF, "receita")).fillna(0)
    vj_custo = c.index.map(soma_12_meses(valor_justo, DATA_REF, "custo")).fillna(0)
    vj = c.index.map(soma_12_meses(valor_justo, DATA_REF)).fillna(0)
    vf = c.index.map(soma_12_meses(venda_fazenda, DATA_REF)).fillna(0)
    c["margem_bruta_operacao_12m"] = (c["3.03"] - vj - vf) / c["3.01"]
    receita_vendas = c["3.01"] - vj_receita - vf
    c["preco_que_zera_ebit"] = -c["3.05"] / receita_vendas
    efeito = (receita_vendas * CENARIO["preco"] + (c["3.02"] - vj_custo) * CENARIO["custo"]
              + (c["3.04.01"] + c["3.04.02"]) * CENARIO["despesas"])
    c["lucro_simulado_cenario_mi"] = (c["3.11"] + efeito * (1 - ALIQUOTA_IR)) / 1e6

    inicial = ultimos_12_meses(trimestral, pd.Timestamp("2021-12-31"))["3.01"]
    c["cagr_receita_2021_2025"] = (c["3.01"] / c.index.map(inicial)) ** (1 / 4) - 1

    saida = c[["empresa", "segmento", "receita_12m_mi", "lucro_liquido_12m_mi", "margem_ebit_12m",
               "mediana_ebit_segmento", "cagr_receita_2021_2025", "margem_bruta_operacao_12m",
               "preco_que_zera_ebit", "lucro_simulado_cenario_mi"]].sort_values(["segmento", "empresa"])
    saida.round(4).to_csv(SAIDAS / "conferencia.csv", index=False)
    print(f"Últimos 12 meses até {DATA_REF.date()} · {len(saida)} empresas completas")
    print(saida.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
