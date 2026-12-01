# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas>=2.2", "pyarrow>=16"]
# ///
"""Gera os números do README: como as margens de 12 meses mudaram entre dez/2022 e dez/2025.

Usa a mesma regra do painel ("Últimos 12 meses": 4 trimestres terminando na data, só
empresas com os 4). Cada linha vira % da receita publicada; a variação é em pontos percentuais.
O valor justo dos ativos biológicos e o ganho com venda de fazenda (só a BrasilAgro) saem da
margem bruta e viram colunas à parte, então
margem líquida = bruta da operação + valor justo + venda de fazenda + despesas + financeiro + IR.

Também grava saidas/folga_preco.csv: quanto o preço pode cair até o EBIT zerar (a mesma conta do
simulador do painel, sem mudar custo e despesas).

Uso (a partir da raiz do repositório):
    uv run projetos/python/scripts/resumo_margens.py
"""

from pathlib import Path

import pandas as pd

SAIDAS = Path(__file__).resolve().parents[3] / "saidas"
INICIO, FIM = pd.Timestamp("2022-12-31"), pd.Timestamp("2025-12-31")
LINHAS = {"margem_bruta": "3.03", "despesas": "3.04", "financeiro": "3.06", "ir": "3.08", "margem_liquida": "3.11"}
COMPONENTES = ["margem_bruta_operacao", "valor_justo", "venda_fazenda", "despesas", "financeiro", "ir",
               "margem_liquida"]


def janela(df: pd.DataFrame, fim: pd.Timestamp) -> pd.DataFrame:
    return df[(df.dt_fim > fim - pd.DateOffset(months=12)) & (df.dt_fim <= fim)]


def ultimos_12_meses(trimestral: pd.DataFrame, valor_justo: pd.DataFrame, venda_fazenda: pd.DataFrame,
                     fim: pd.Timestamp) -> pd.DataFrame:
    j = janela(trimestral, fim)
    completas = j.groupby("cnpj").dt_fim.nunique().loc[lambda s: s == 4].index
    p = j[j.cnpj.isin(completas)].pivot_table(index="cnpj", columns="cd_conta", values="valor", aggfunc="sum")
    vj = janela(valor_justo, fim).groupby("cnpj").valor.sum().reindex(p.index, fill_value=0)
    pct = pd.DataFrame({nome: p[conta] / p["3.01"] * 100 for nome, conta in LINHAS.items()})
    vf = janela(venda_fazenda, fim).groupby("cnpj").valor.sum().reindex(p.index, fill_value=0)
    pct["valor_justo"] = vj / p["3.01"] * 100
    pct["venda_fazenda"] = vf / p["3.01"] * 100
    pct["margem_bruta_operacao"] = pct.margem_bruta - pct.valor_justo - pct.venda_fazenda
    return pct.assign(receita_bi=p["3.01"] / 1e9)


def folga_de_preco(trimestral: pd.DataFrame, valor_justo: pd.DataFrame, venda_fazenda: pd.DataFrame,
                   fim: pd.Timestamp) -> pd.DataFrame:
    """Mesma conta da medida 'Preço que zera o EBIT' do painel, sem cenário de custo e despesas:
    quanto a receita de vendas (sem valor justo e sem venda de fazenda) pode cair até o EBIT zerar."""
    j = janela(trimestral, fim)
    completas = j.groupby("cnpj").dt_fim.nunique().loc[lambda s: s == 4].index
    p = j[j.cnpj.isin(completas)].pivot_table(index="cnpj", columns="cd_conta", values="valor", aggfunc="sum")
    vj = janela(valor_justo, fim)
    vj_receita = vj[vj.linha == "receita"].groupby("cnpj").valor.sum().reindex(p.index, fill_value=0)
    vf = janela(venda_fazenda, fim).groupby("cnpj").valor.sum().reindex(p.index, fill_value=0)
    receita_vendas = p["3.01"] - vj_receita - vf
    return pd.DataFrame({"receita_vendas_bi": receita_vendas / 1e9, "ebit_bi": p["3.05"] / 1e9,
                         "preco_que_zera_ebit_pct": -p["3.05"] / receita_vendas * 100})


def main() -> None:
    trimestral = pd.read_parquet(SAIDAS / "f_dre_trimestral.parquet")
    valor_justo = pd.read_parquet(SAIDAS / "f_valor_justo_trimestral.parquet")
    venda_fazenda = pd.read_parquet(SAIDAS / "f_venda_fazenda_trimestral.parquet")
    empresa = pd.read_parquet(SAIDAS / "d_empresa.parquet").set_index("cnpj")[["empresa", "segmento"]]
    antes = ultimos_12_meses(trimestral, valor_justo, venda_fazenda, INICIO)
    depois = ultimos_12_meses(trimestral, valor_justo, venda_fazenda, FIM)
    r = empresa.join(antes, how="inner").join(depois.add_suffix("_2025"), how="inner")
    for nome in COMPONENTES:
        r[f"var_{nome}_pp"] = r[f"{nome}_2025"] - r[nome]

    colunas = (["empresa", "segmento", "receita_bi", "receita_bi_2025", "margem_liquida", "margem_liquida_2025",
                "margem_bruta_operacao", "margem_bruta_operacao_2025", "valor_justo", "valor_justo_2025",
                "venda_fazenda", "venda_fazenda_2025"]
               + [f"var_{n}_pp" for n in COMPONENTES])
    r = r[colunas].sort_values("var_margem_liquida_pp").round(1)
    r.to_csv(SAIDAS / "resumo_margens.csv", index=False)

    print(f"12 meses até {INICIO.date()} × 12 meses até {FIM.date()} · {len(r)} empresas com os dois períodos")
    print(f"Margem líquida caiu em {(r.var_margem_liquida_pp < 0).sum()}; "
          f"margem bruta da operação caiu em {(r.var_margem_bruta_operacao_pp < 0).sum()}")
    print(r.to_string(index=False))

    folga = empresa.join(folga_de_preco(trimestral, valor_justo, venda_fazenda, FIM), how="inner")
    folga = folga.sort_values("preco_que_zera_ebit_pct").round(1)
    folga.to_csv(SAIDAS / "folga_preco.csv", index=False)
    print(f"\nQuanto o preço pode cair até o EBIT de 12 meses zerar (até {FIM.date()}):")
    print(folga.to_string(index=False))


if __name__ == "__main__":
    main()
