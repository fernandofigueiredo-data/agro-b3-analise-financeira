# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas>=2.2", "matplotlib>=3.8"]
# ///
"""Gera os dois gráficos do README a partir das tabelas de saidas/ (rode antes o resumo_margens.py).

Uso (a partir da raiz do repositório):
    uv run projetos/python/scripts/gerar_graficos.py
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

RAIZ = Path(__file__).resolve().parents[3]
SAIDAS, DESTINO = RAIZ / "saidas", RAIZ / "projetos" / "python"
AZUL, VERMELHO, CINZA, TINTA, GRADE = "#2a78d6", "#e34948", "#a8a69e", "#0b0b0b", "#e6e5e0"


def pct(v: float) -> str:
    return f"{v:.1f}%".replace(".", ",").replace("-", "−")


def moldura(titulo: str, subtitulo: str, nota: str):
    fig, ax = plt.subplots(figsize=(10, 6.2), dpi=150)
    fig.subplots_adjust(left=0.18, right=0.96, top=0.84, bottom=0.12)
    fig.text(0.02, 0.95, titulo, fontsize=15, fontweight="bold", color=TINTA)
    fig.text(0.02, 0.90, subtitulo, fontsize=10.5, color="#52514e")
    fig.text(0.02, 0.025, nota, fontsize=8.5, color="#52514e")
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0)
    ax.set_xticks([])
    ax.axvline(0, color=GRADE, lw=1.5, zorder=0)
    return fig, ax


def margem_liquida() -> None:
    df = pd.read_csv(SAIDAS / "resumo_margens.csv").sort_values("margem_liquida_2025")
    fig, ax = moldura(
        "A margem líquida caiu nas 11 empresas comparadas",
        "12 meses até dez/2022 (cinza) × 12 meses até dez/2025 (azul)",
        "Fonte: CVM (ITR e DFP). * A margem de 2022 da Jalles tem receitas fora do normal e não é base justa.\n"
        "A AgroGalaxy fica fora porque não publicou o 4º trimestre de 2025.",
    )
    for y, r in enumerate(df.itertuples()):
        antes, depois = r.margem_liquida, r.margem_liquida_2025
        ax.plot([depois, antes], [y, y], color=GRADE, lw=3, zorder=1)
        ax.scatter(antes, y, s=70, color=CINZA, zorder=2)
        ax.scatter(depois, y, s=70, color=AZUL, zorder=3)
        ax.annotate(pct(depois), (depois, y), (-9, 0), textcoords="offset points", ha="right", va="center",
                    fontsize=9, color=TINTA)
        ax.annotate(pct(antes), (antes, y), (9, 0), textcoords="offset points", ha="left", va="center",
                    fontsize=9, color="#52514e")
    ax.set_yticks(range(len(df)), [e + ("*" if e == "Jalles Machado" else "") for e in df.empresa])
    ax.set_xlim(-30, 56)
    fig.savefig(DESTINO / "margem_liquida.png")


def folga_preco() -> None:
    df = pd.read_csv(SAIDAS / "folga_preco.csv")
    df["folga"] = -df.preco_que_zera_ebit_pct
    df = df.sort_values("folga")
    fig, ax = moldura(
        "Quanto o preço de venda pode cair antes do prejuízo operacional?",
        "12 meses até dez/2025, com custo e despesas parados. Em vermelho: já precisa de preço maior para empatar",
        "Fonte: CVM (ITR e DFP). Conta simplificada, sem efeito de volume. Nas revendas, preço e custo andam juntos.",
    )
    y = range(len(df))
    ax.barh(y, df.folga, height=0.62, color=[AZUL if v >= 0 else VERMELHO for v in df.folga])
    for i, v in zip(y, df.folga):
        texto = pct(v) if v >= 0 else f"precisa de +{pct(-v)}"
        ax.annotate(texto, (v, i), (6 if v >= 0 else -6, 0), textcoords="offset points",
                    ha="left" if v >= 0 else "right", va="center", fontsize=9, color=TINTA)
    ax.set_yticks(list(y), df.empresa)
    ax.set_xlim(-22, 27)
    fig.savefig(DESTINO / "folga_preco.png")


if __name__ == "__main__":
    margem_liquida()
    folga_preco()
    print("gráficos gravados em", DESTINO.relative_to(RAIZ))
