# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas>=2.2", "pyarrow>=16"]
# ///
"""Baixa e trata a DRE consolidada da CVM (DFP anual + ITR trimestral) das empresas do agro.

Uso (a partir da raiz do repositório):
    uv run projetos/python/scripts/pipeline_cvm.py                 # baixa o que falta e trata
    uv run projetos/python/scripts/pipeline_cvm.py --sem-download  # só trata o que já está em dados/

Os arquivos brutos ficam em dados/ e nunca são alterados. As tabelas para o Power BI vão para saidas/:
    d_empresa, d_conta, d_ipca, f_dre_anual, f_dre_trimestral, f_dre_contas_livres,
    f_valor_justo_trimestral, f_venda_fazenda_trimestral (Parquet)
    checagens.csv com as conferências de qualidade
"""

import argparse
import json
import urllib.request
import zipfile
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[3]
DADOS = RAIZ / "dados"
SAIDAS = RAIZ / "saidas"

URL_CVM = "https://dados.cvm.gov.br/dados/CIA_ABERTA"
URL_IPCA = "https://api.bcb.gov.br/dados/serie/bcdata.sgs.433/dados?formato=json&dataInicial=01/01/2019"
ANOS_DFP = range(2020, 2027)
# O ITR de 2019 entra para derivar o 4º trimestre fiscal das empresas que fecham o ano em março de 2020.
ANOS_ITR = range(2019, 2027)

EMPRESAS = {
    "08.070.508/0001-78": ("Raízen Energia", "Cana"),
    "51.466.860/0001-56": ("São Martinho", "Cana"),
    "02.635.522/0001-95": ("Jalles Machado", "Cana"),
    "08.322.396/0001-03": ("Cerradinho Bio", "Cana"),
    "89.096.457/0001-55": ("SLC Agrícola", "Grãos e terras"),
    "07.628.528/0001-59": ("BrasilAgro", "Grãos e terras"),
    "94.813.102/0001-70": ("Três Tentos", "Insumos e revenda"),
    "45.365.558/0001-09": ("Vittia", "Insumos e revenda"),
    "51.128.999/0001-90": ("Nutriplant", "Insumos e revenda"),
    "10.807.374/0001-77": ("Boa Safra", "Insumos e revenda"),
    "21.240.146/0001-84": ("AgroGalaxy", "Insumos e revenda"),
    "91.983.056/0001-69": ("Kepler Weber", "Armazenagem"),
}

NOMES_CURTOS = {
    "3.01": "Receita líquida",
    "3.02": "Custo dos produtos vendidos",
    "3.03": "Lucro bruto",
    "3.04": "Despesas operacionais",
    "3.05": "EBIT",
    "3.06": "Resultado financeiro",
    "3.07": "Lucro antes dos impostos",
    "3.08": "IR e CSLL",
    "3.09": "Lucro das operações continuadas",
    "3.10": "Operações descontinuadas",
    "3.11": "Lucro líquido",
}
SUBTOTAIS = {"3.03", "3.05", "3.07", "3.09", "3.11"}
# Contas livres de valor justo de ativo biológico (cada empresa dá um nome; o código muda entre documentos).
VALOR_JUSTO = r"justo|biol[oó]gic|bol[oó]gic"
# Ganho com venda de fazenda (só a BrasilAgro abre essa conta, dentro da receita).
VENDA_FAZENDA = r"venda de fazenda"


def baixar(url: str, destino: Path) -> None:
    if destino.exists():
        return
    destino.parent.mkdir(parents=True, exist_ok=True)
    print(f"baixando {url}")
    urllib.request.urlretrieve(url, destino)


def baixar_tudo() -> None:
    for ano in ANOS_DFP:
        baixar(f"{URL_CVM}/DOC/DFP/DADOS/dfp_cia_aberta_{ano}.zip", DADOS / "cvm" / f"dfp_cia_aberta_{ano}.zip")
    for ano in ANOS_ITR:
        baixar(f"{URL_CVM}/DOC/ITR/DADOS/itr_cia_aberta_{ano}.zip", DADOS / "cvm" / f"itr_cia_aberta_{ano}.zip")
    baixar(f"{URL_CVM}/CAD/DADOS/cad_cia_aberta.csv", DADOS / "cvm" / "cad_cia_aberta.csv")
    baixar(URL_IPCA, DADOS / "bcb" / "ipca_433.json")


def ler_dre(doc: str, ano: int) -> pd.DataFrame:
    """Lê as DREs consolidada e individual de dentro do zip, sem extrair."""
    partes = []
    with zipfile.ZipFile(DADOS / "cvm" / f"{doc}_cia_aberta_{ano}.zip") as z:
        for tipo, demonstracao in [("con", "consolidada"), ("ind", "individual")]:
            nome = f"{doc}_cia_aberta_DRE_{tipo}_{ano}.csv"
            if nome in z.namelist():
                with z.open(nome) as f:
                    df = pd.read_csv(f, sep=";", encoding="latin1", dtype=str)
                partes.append(df.assign(demonstracao=demonstracao))
    return pd.concat(partes, ignore_index=True)


def limpar(df: pd.DataFrame, ordens: tuple[str, ...] = ("ÚLTIMO",)) -> pd.DataFrame:
    """Filtra o recorte, fica com a última versão de cada documento e põe tudo em reais.

    Usa a DRE consolidada. Quando o documento não tem consolidada (empresa ainda sem
    controladas, como Três Tentos e Boa Safra até o 1º tri de 2022), usa a individual.
    """
    df = df[df.CNPJ_CIA.isin(EMPRESAS.keys()) & df.ORDEM_EXERC.isin(ordens)].copy()
    df["VERSAO"] = df.VERSAO.astype(int)
    df = df[df.VERSAO == df.groupby(["CNPJ_CIA", "DT_REFER"]).VERSAO.transform("max")]
    documento = pd.MultiIndex.from_frame(df[["CNPJ_CIA", "DT_REFER"]])
    com_consolidada = documento[df.demonstracao == "consolidada"].unique()
    df = df[(df.demonstracao == "consolidada") | ~documento.isin(com_consolidada)]
    # Lucro por ação (3.99) não é aditivo e não entra na DRE em valores.
    df = df[~df.CD_CONTA.str.startswith("3.99")]

    escala = df.ESCALA_MOEDA.map({"MIL": 1000, "UNIDADE": 1})
    assert escala.notna().all(), f"escala desconhecida: {df.ESCALA_MOEDA.unique()}"

    return pd.DataFrame({
        "cnpj": df.CNPJ_CIA,
        "cd_conta": df.CD_CONTA,
        "ds_conta": df.DS_CONTA.str.strip(),
        "conta_fixa": df.ST_CONTA_FIXA == "S",
        "dt_ini": pd.to_datetime(df.DT_INI_EXERC),
        "dt_fim": pd.to_datetime(df.DT_FIM_EXERC),
        "valor": df.VL_CONTA.astype(float) * escala,
        "demonstracao": df.demonstracao,
        "versao": df.VERSAO,
        "ordem": df.ORDEM_EXERC,
    })


def ler_tudo(doc: str, anos: range, ordens: tuple[str, ...] = ("ÚLTIMO",)) -> pd.DataFrame:
    df = pd.concat([limpar(ler_dre(doc, ano), ordens) for ano in anos], ignore_index=True)
    df["meses"] = ((df.dt_fim - df.dt_ini).dt.days / 30.4).round().astype(int)
    return df


def atributos_fiscais(df: pd.DataFrame, mes_fim: pd.Series) -> pd.DataFrame:
    """Ano fiscal (safra) e trimestre fiscal de cada período, pelo mês em que a empresa fecha o ano."""
    m = df.cnpj.map(mes_fim)
    mes, ano = df.dt_fim.dt.month, df.dt_fim.dt.year
    ano_fim = ano.where(mes <= m, ano + 1)
    df["trimestre_fiscal"] = ((mes - m - 1) % 12) // 3 + 1
    df["ano_fiscal"] = ano_fim.astype(str).where(
        m == 12, (ano_fim - 1).astype(str) + "/" + ano_fim.astype(str).str[2:]
    )
    return df


def corrigir_9m(itr: pd.DataFrame, checagens: list) -> pd.DataFrame:
    """Troca o acumulado de 9 meses errado pelo valor corrigido no ITR do ano seguinte.

    O 9 meses é a base do 4º trimestre (ano da DFP menos 9 meses). Ele é tratado como erro quando
    não bate com a soma dos 3 trimestres isolados do mesmo ITR e o ITR seguinte (PENÚLTIMO) traz
    um 9 meses que bate. Caso real: BrasilAgro mar/2022, IR com sinal trocado no acumulado.
    Quando o 9 meses original já estava certo e os trimestres é que foram refeitos depois, nada muda.
    Devolve só as linhas ÚLTIMO, como o resto do pipeline espera.
    """
    chave = ["cnpj", "cd_conta", "dt_ini", "dt_fim"]
    ultimo = itr[itr.ordem == "ÚLTIMO"].drop(columns="ordem")
    ytd9 = ultimo[ultimo.meses == 9]

    tri = ultimo[ultimo.meses == 3][["cnpj", "cd_conta", "dt_ini", "dt_fim", "valor"]]
    m = ytd9[chave].merge(tri, on=["cnpj", "cd_conta"], suffixes=("", "_q"))
    m = m[(m.dt_ini_q >= m.dt_ini) & (m.dt_fim_q <= m.dt_fim)]
    soma = m.groupby(chave).valor.agg(["size", "sum"]).reset_index()
    soma = soma[soma["size"] == 3].drop(columns="size").rename(columns={"sum": "soma_q"})

    depois = (itr[(itr.ordem == "PENÚLTIMO") & (itr.meses == 9)][chave + ["valor"]]
              .drop_duplicates(chave, keep="last").rename(columns={"valor": "valor_depois"}))
    c = ytd9[chave + ["valor"]].merge(soma, on=chave).merge(depois, on=chave)

    def tolerancia(v: pd.Series) -> pd.Series:
        return (v.abs() * 0.001).clip(lower=1000)

    erro = ((c.valor - c.soma_q).abs() > tolerancia(c.valor)) & ((c.valor_depois - c.soma_q).abs() <= tolerancia(c.soma_q))
    corrigido = c[erro]
    for _, r in corrigido.iterrows():
        checagens.append(("9 meses do ITR corrigido pelo ITR seguinte", r.cnpj, r.dt_fim.date(),
                          f"conta {r.cd_conta}: R$ {r.valor:,.0f} → R$ {r.valor_depois:,.0f}"))

    ultimo = ultimo.merge(corrigido[chave + ["valor_depois"]], on=chave, how="left")
    ultimo["valor"] = ultimo.valor_depois.fillna(ultimo.valor)
    return ultimo.drop(columns="valor_depois")


def montar_trimestral(dfp: pd.DataFrame, itr: pd.DataFrame, checagens: list) -> pd.DataFrame:
    """Q1–Q3 vêm isolados do ITR; o Q4 fiscal é o ano da DFP menos o acumulado de 9 meses do ITR."""
    trimestres = itr[itr.meses == 3].assign(origem="ITR")

    # O acumulado de 9 meses é casado pela data de fim, e não pela de início: a DFP 2021 da
    # Jalles declara o início do ano fiscal um dia antes do que o ITR declara.
    ytd9 = itr[itr.meses == 9][["cnpj", "cd_conta", "dt_ini", "dt_fim", "valor"]]
    anual = dfp[dfp.meses == 12].assign(fim_9m=lambda d: d.dt_fim - pd.offsets.MonthEnd(3))
    q4 = anual.merge(ytd9, left_on=["cnpj", "cd_conta", "fim_9m"], right_on=["cnpj", "cd_conta", "dt_fim"],
                     suffixes=("", "_9m"))
    q4 = q4.assign(
        dt_ini=q4.dt_fim_9m + pd.Timedelta(days=1),
        valor=q4.valor - q4.valor_9m,
        origem="DFP - 9 meses do ITR",
    )

    receita =anual[anual.cd_conta == "3.01"].merge(
        ytd9[ytd9.cd_conta == "3.01"], left_on=["cnpj", "fim_9m"], right_on=["cnpj", "dt_fim"],
        how="left", suffixes=("", "_9m"), indicator=True,
    )
    for _, r in receita[receita._merge == "left_only"].iterrows():
        checagens.append(("Q4 não derivado: falta o ITR de 9 meses", r.cnpj, r.dt_fim.date(), ""))
    for _, r in receita[(receita._merge == "both") & (receita.dt_ini != receita.dt_ini_9m)].iterrows():
        checagens.append(("Início do ano fiscal diferente entre DFP e ITR", r.cnpj, r.dt_fim.date(),
                          f"DFP {r.dt_ini.date()} × ITR {r.dt_ini_9m.date()}"))

    colunas = ["cnpj", "cd_conta", "ds_conta", "conta_fixa", "demonstracao", "dt_ini", "dt_fim", "valor", "origem"]
    return pd.concat([trimestres[colunas], q4[colunas]], ignore_index=True)


def conferir_itr(itr: pd.DataFrame, checagens: list) -> None:
    """Q1 + Q2 + Q3 isolados devem bater com o acumulado de 9 meses informado no mesmo ITR."""
    receita = itr[itr.cd_conta == "3.01"]
    # Anos fiscais que começam antes do primeiro ITR baixado não têm os trimestres anteriores.
    ytd9 = receita[(receita.meses == 9) & (receita.dt_ini >= pd.Timestamp(ANOS_ITR.start, 1, 1))]
    for _, r in ytd9.iterrows():
        q = receita[(receita.cnpj == r.cnpj) & (receita.meses == 3)
                    & (receita.dt_ini >= r.dt_ini) & (receita.dt_fim <= r.dt_fim)]
        diferenca = q.valor.sum() - r.valor
        if len(q) != 3 or abs(diferenca) > max(1000, abs(r.valor) * 0.001):
            checagens.append(("Q1+Q2+Q3 ≠ acumulado 9 meses (receita)", r.cnpj, r.dt_fim.date(),
                              f"{len(q)} trimestres, diferença R$ {diferenca:,.0f}"))


def conferir_soma_anual(trimestral: pd.DataFrame, anual: pd.DataFrame, checagens: list) -> None:
    """Os 4 trimestres devem somar o ano da DFP. Quando não somam, a empresa refez um trimestre
    num ITR posterior: o isolado ficou como foi publicado, o acumulado de 9 meses já veio refeito."""
    contas = ["3.01", "3.05", "3.11"]
    soma = (trimestral[trimestral.cd_conta.isin(contas)]
            .groupby(["cnpj", "ano_fiscal", "cd_conta"]).valor.agg(["size", "sum"]).reset_index())
    m = soma[soma["size"] == 4].merge(anual, on=["cnpj", "ano_fiscal", "cd_conta"])
    dif = m["sum"] - m.valor
    for _, r in m[dif.abs() > (m.valor.abs() * 0.01).clip(lower=1e6)].iterrows():
        checagens.append(("4 trimestres ≠ anual (trimestre refeito depois)", r.cnpj, r.ano_fiscal,
                          f"conta {r.cd_conta}: diferença R$ {r['sum'] - r.valor:,.0f}"))


def montar_conta_livre(dfp: pd.DataFrame, itr: pd.DataFrame, padrao: str) -> pd.DataFrame:
    """Valor de uma conta livre da receita ou do custo, por empresa, trimestre e linha da DRE.

    A conta é achada pela descrição (`padrao`) dentro de cada documento, porque o código de uma conta
    livre muda de sentido entre documentos (na BrasilAgro, 3.01.02 é ora venda de fazenda, ora valor justo).
    Q1–Q3 vêm do ITR; o Q4 é a DFP menos os 9 meses do ITR, como na DRE trimestral.
    `linha` diz se o valor está dentro da receita (3.01) ou do custo (3.02).
    """
    def achar(df: pd.DataFrame) -> pd.DataFrame:
        c = df[~df.conta_fixa & df.cd_conta.str.match(r"3\.0[12]\.") & df.ds_conta.str.contains(padrao, case=False)]
        c = c.assign(linha=c.cd_conta.str[:4].map({"3.01": "receita", "3.02": "custo"}))
        return c.groupby(["cnpj", "linha", "dt_ini", "dt_fim", "meses"]).valor.sum().reset_index()

    trimestres, anual = achar(itr), achar(dfp[dfp.meses == 12])
    ytd9 = trimestres[trimestres.meses == 9]
    # Só deriva o Q4 quando o ITR de 9 meses existe; sem a conta nele, o 9 meses vale zero.
    docs_9m = itr[itr.meses == 9][["cnpj", "dt_fim"]].drop_duplicates().rename(columns={"dt_fim": "fim_9m"})
    anual = anual.assign(fim_9m=anual.dt_fim - pd.offsets.MonthEnd(3)).merge(docs_9m, on=["cnpj", "fim_9m"])
    q4 = anual.merge(ytd9[["cnpj", "linha", "dt_fim", "valor"]], left_on=["cnpj", "linha", "fim_9m"],
                     right_on=["cnpj", "linha", "dt_fim"], how="left", suffixes=("", "_9m"))
    q4 = q4.assign(dt_ini=q4.fim_9m + pd.Timedelta(days=1), valor=q4.valor - q4.valor_9m.fillna(0),
                   origem="DFP - 9 meses do ITR")
    tri = trimestres[trimestres.meses == 3].assign(origem="ITR")
    colunas = ["cnpj", "linha", "dt_ini", "dt_fim", "valor", "origem"]
    return pd.concat([tri[colunas], q4[colunas]], ignore_index=True)


def montar_d_conta(fato: pd.DataFrame) -> pd.DataFrame:
    fixas = fato[fato.conta_fixa]
    d = fixas.groupby("cd_conta").ds_conta.agg(lambda s: s.mode().iat[0]).reset_index()
    d["nivel"] = d.cd_conta.str.count(r"\.")
    d["conta_pai"] = d.cd_conta.str.rsplit(".", n=1).str[0].where(d.nivel > 1)
    d["nome_curto"] = d.cd_conta.map(NOMES_CURTOS).fillna(d.ds_conta)
    d["subtotal"] = d.cd_conta.isin(SUBTOTAIS)
    d["ordem"] = d.cd_conta.rank(method="dense").astype(int)
    # Hierarquia de dois níveis para a matriz da DRE: Grupo (nível 1) → Linha (nível 2).
    nivel1 = d.set_index("cd_conta")
    grupo = d.cd_conta.str[:4]
    d["grupo"] = grupo.map(nivel1.nome_curto)
    d["ordem_grupo"] = grupo.map(nivel1.ordem)
    d["linha"] = d.cd_conta.str[:7].map(nivel1.nome_curto).where(d.nivel >= 2)
    return d


def montar_d_empresa(mes_fim: pd.Series) -> pd.DataFrame:
    cad = pd.read_csv(DADOS / "cvm" / "cad_cia_aberta.csv", sep=";", encoding="latin1", dtype=str)
    cad = cad[cad.CNPJ_CIA.isin(EMPRESAS.keys())].drop_duplicates("CNPJ_CIA")
    d = pd.DataFrame({
        "cnpj": cad.CNPJ_CIA,
        "cd_cvm": cad.CD_CVM,
        "razao_social": cad.DENOM_SOCIAL,
        "empresa": cad.CNPJ_CIA.map(lambda c: EMPRESAS[c][0]),
        "segmento": cad.CNPJ_CIA.map(lambda c: EMPRESAS[c][1]),
        "setor_cvm": cad.SETOR_ATIV,
        "situacao_emissor": cad.SIT_EMISSOR,
    })
    d["mes_fim_exercicio"] = d.cnpj.map(mes_fim)
    return d


def montar_d_ipca() -> pd.DataFrame:
    serie = pd.DataFrame(json.loads((DADOS / "bcb" / "ipca_433.json").read_text()))
    d = pd.DataFrame({
        "mes": pd.to_datetime(serie.data, format="%d/%m/%Y"),
        "ipca_mes_pct": serie.valor.astype(float),
    })
    d["indice"] = (1 + d.ipca_mes_pct / 100).cumprod() * 100
    return d


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--sem-download", action="store_true", help="não baixa nada, usa só o que está em dados/")
    if not parser.parse_args().sem_download:
        baixar_tudo()

    checagens: list[tuple] = []
    dfp = ler_tudo("dfp", ANOS_DFP).drop(columns="ordem")
    # O PENÚLTIMO do ITR entra só para corrigir o acumulado de 9 meses (ver corrigir_9m).
    itr = corrigir_9m(ler_tudo("itr", ANOS_ITR, ("ÚLTIMO", "PENÚLTIMO")), checagens)

    anual = dfp[dfp.meses == 12]
    mes_fim = anual.groupby("cnpj").dt_fim.agg(lambda s: s.dt.month.mode().iat[0])
    for cnpj, meses in anual.groupby("cnpj").dt_fim.agg(lambda s: s.dt.month.nunique()).items():
        if meses > 1:
            checagens.append(("Empresa mudou o mês de fechamento do ano", cnpj, "", f"{meses} meses diferentes"))

    conferir_itr(itr, checagens)
    trimestral = atributos_fiscais(montar_trimestral(dfp, itr, checagens), mes_fim)
    anual = atributos_fiscais(anual.drop(columns=["versao", "meses"]), mes_fim)
    conferir_soma_anual(trimestral, anual, checagens)

    SAIDAS.mkdir(exist_ok=True)
    montar_d_empresa(mes_fim).to_parquet(SAIDAS / "d_empresa.parquet", index=False)
    montar_d_conta(trimestral).to_parquet(SAIDAS / "d_conta.parquet", index=False)
    montar_d_ipca().to_parquet(SAIDAS / "d_ipca.parquet", index=False)
    anual[anual.conta_fixa].drop(columns="conta_fixa").to_parquet(SAIDAS / "f_dre_anual.parquet", index=False)
    trimestral[trimestral.conta_fixa].drop(columns=["conta_fixa", "ds_conta"]).to_parquet(
        SAIDAS / "f_dre_trimestral.parquet", index=False)
    trimestral[~trimestral.conta_fixa].drop(columns="conta_fixa").to_parquet(
        SAIDAS / "f_dre_contas_livres.parquet", index=False)
    atributos_fiscais(montar_conta_livre(dfp, itr, VALOR_JUSTO), mes_fim).to_parquet(
        SAIDAS / "f_valor_justo_trimestral.parquet", index=False)
    atributos_fiscais(montar_conta_livre(dfp, itr, VENDA_FAZENDA), mes_fim).to_parquet(
        SAIDAS / "f_venda_fazenda_trimestral.parquet", index=False)

    chk = pd.DataFrame(checagens, columns=["checagem", "cnpj", "periodo", "detalhe"])
    chk.insert(2, "empresa", chk.cnpj.map(lambda c: EMPRESAS.get(c, ("",))[0]))
    chk.to_csv(SAIDAS / "checagens.csv", index=False)

    receita = trimestral[trimestral.cd_conta == "3.01"]
    print(f"\n{receita.cnpj.nunique()} empresas · {len(trimestral):,} linhas trimestrais · "
          f"{len(anual):,} linhas anuais · {len(chk)} checagens com alerta (ver saidas/checagens.csv)")


if __name__ == "__main__":
    main()
