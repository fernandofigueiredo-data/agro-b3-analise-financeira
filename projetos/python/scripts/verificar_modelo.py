# /// script
# requires-python = ">=3.11"
# dependencies = ["pyarrow>=16"]
# ///
"""Confere o modelo TMDL sem o Power BI: referências do DAX, colunas do Power Query, relações e ordenações.

Não substitui abrir no Power BI Desktop (não valida a semântica do DAX), mas pega nomes errados,
colunas que não existem no Parquet e parênteses abertos.

Uso (a partir da raiz do repositório):
    uv run projetos/python/scripts/verificar_modelo.py
"""

import re
import sys
from pathlib import Path

import pyarrow.parquet as pq

RAIZ = Path(__file__).resolve().parents[3]
DEFINICAO = RAIZ / "projetos" / "powerbi" / "AgroDRE.SemanticModel" / "definition"
SAIDAS = RAIZ / "saidas"

NOME = r"'(?:[^']|'')+'|[^\s'=:]+"


def sem_aspas(nome: str) -> str:
    nome = nome.strip()
    return nome[1:-1].replace("''", "'") if nome.startswith("'") else nome


def ler_tabelas() -> dict:
    """Lê cada tabela: colunas (com sourceColumn e sortByColumn), medidas, itens de cálculo e expressões."""
    tabelas = {}
    for arq in sorted((DEFINICAO / "tables").glob("*.tmdl")):
        linhas = arq.read_text(encoding="utf-8").splitlines()
        declaracao = next(linha for linha in linhas if linha.startswith("table "))
        nome = sem_aspas(re.match(rf"^table ({NOME})", declaracao).group(1))
        t = {"colunas": {}, "medidas": set(), "itens": set(), "niveis": [], "expressoes": [], "m": []}
        atual, bloco, linguagem = None, [], None

        def fechar(t=t, objeto=None, bloco=None, linguagem=None):
            if bloco:
                (t["m"] if linguagem == "m" else t["expressoes"]).append((objeto, "\n".join(bloco)))

        objeto_tmdl = r"^(column|measure|calculationItem|partition|hierarchy)"
        for linha in linhas:
            nivel = len(linha) - len(linha.lstrip("\t"))
            corpo = linha.strip()
            if nivel == 1 and (m := re.match(rf"{objeto_tmdl} ({NOME})( =.*)?$", corpo)):
                fechar(objeto=atual, bloco=bloco, linguagem=linguagem)
                tipo, nome_obj, resto = m.group(1), sem_aspas(m.group(2)), (m.group(3) or "")[2:].strip()
                atual, bloco, linguagem = f"{tipo} {nome_obj}", [], None
                if tipo == "column":
                    t["colunas"][nome_obj] = {}
                elif tipo == "measure":
                    t["medidas"].add(nome_obj)
                elif tipo == "partition":
                    linguagem = resto
                if resto and tipo in ("measure",):
                    bloco.append(resto)
            elif nivel == 2 and (m := re.match(rf"^calculationItem ({NOME})( =.*)?$", corpo)):
                fechar(objeto=atual, bloco=bloco, linguagem=linguagem)
                atual, bloco, linguagem = f"item {sem_aspas(m.group(1))}", [], None
                t["itens"].add(sem_aspas(m.group(1)))
                if m.group(2) and m.group(2)[2:].strip():
                    bloco.append(m.group(2)[2:].strip())
            elif nivel >= 3 and corpo and not re.match(r"^\w+:", corpo) and not corpo.startswith("annotation"):
                bloco.append(corpo)
            elif (atual or "").startswith("column ") and (m := re.match(r"^(source|sortBy)Column: (.+)$", corpo)):
                t["colunas"][atual[7:]][m.group(1) + "Column"] = sem_aspas(m.group(2))
            elif re.match(r"^(source|formatStringDefinition) =", corpo):
                resto = corpo.split("=", 1)[1].strip()
                if resto:
                    bloco.append(resto)
            elif re.match(r"^column: ", corpo):
                t["niveis"].append(sem_aspas(corpo[8:]))
        fechar(objeto=atual, bloco=bloco, linguagem=linguagem)
        tabelas[nome] = t
    return tabelas


def main() -> int:
    erros = []
    tabelas = ler_tabelas()
    medidas = {m for t in tabelas.values() for m in t["medidas"]}

    for nome, t in tabelas.items():
        for col, props in t["colunas"].items():
            if "sortByColumn" in props and props["sortByColumn"] not in t["colunas"]:
                erros.append(f"{nome}[{col}]: sortByColumn '{props['sortByColumn']}' não existe")
        for col in t["niveis"]:
            if col not in t["colunas"]:
                erros.append(f"{nome}: nível de hierarquia aponta para coluna inexistente '{col}'")

        for origem, expr in t["expressoes"]:
            if expr.count("(") != expr.count(")"):
                erros.append(f"{nome} · {origem}: parênteses desbalanceados")
            sem_texto = re.sub(r'"[^"]*"', '""', expr)
            for tab, col in re.findall(r"('(?:[^']|'')+'|\b[\wÀ-ú]+)\[([^\]]+)\]", sem_texto):
                tab = sem_aspas(tab)
                if tab not in tabelas:
                    erros.append(f"{nome} · {origem}: tabela '{tab}' não existe")
                elif col not in tabelas[tab]["colunas"] and col not in tabelas[tab]["medidas"]:
                    erros.append(f"{nome} · {origem}: '{tab}'[{col}] não existe")
            sozinhas = re.findall(r"(?<![\w'\]])\[([^\]]+)\]", sem_texto)
            calculada = origem.startswith("partition") or origem.startswith("column")
            for ref in sozinhas:
                if ref not in medidas and not (calculada and ref == "Date"):
                    erros.append(f"{nome} · {origem}: [{ref}] não é uma medida")

        for origem, expr in t["m"]:
            if expr.count("(") != expr.count(")"):
                erros.append(f"{nome} · {origem}: parênteses desbalanceados no M")
            arquivo = re.search(r'PastaSaidas & "([^"]+)"', expr).group(1)
            colunas_parquet = set(pq.read_schema(SAIDAS / arquivo).names)
            lista = re.search(r"Table\.SelectColumns\(Fonte, \{([^}]*)\}", expr).group(1)
            selecionadas = re.findall(r'"([a-z_]+)"', lista)
            for c in selecionadas:
                if c not in colunas_parquet:
                    erros.append(f"{nome}: coluna '{c}' não existe em {arquivo}")
            criadas = set(re.findall(r'Table\.AddColumn\(\w+, "([a-z_]+)"', expr))
            for col, props in t["colunas"].items():
                fonte = props.get("sourceColumn")
                if fonte and fonte not in set(selecionadas) | criadas:
                    erros.append(f"{nome}[{col}]: sourceColumn '{fonte}' não sai do Power Query")

    for rel in re.findall(r"(?:from|to)Column: (.+)", (DEFINICAO / "relationships.tmdl").read_text(encoding="utf-8")):
        tab, col = re.match(rf"^({NOME})\.({NOME})$", rel.strip()).groups()
        tab, col = sem_aspas(tab), sem_aspas(col)
        if tab not in tabelas or col not in tabelas[tab]["colunas"]:
            erros.append(f"relação aponta para coluna inexistente: {rel.strip()}")

    modelo = (DEFINICAO / "model.tmdl").read_text(encoding="utf-8")
    referenciadas = {sem_aspas(r) for r in re.findall(rf"^ref table ({NOME})$", modelo, re.M)}
    if referenciadas != set(tabelas):
        erros.append(f"model.tmdl e pasta tables divergem: {sorted(referenciadas ^ set(tabelas))}")

    for arq in DEFINICAO.rglob("*.tmdl"):
        for n, linha in enumerate(arq.read_text(encoding="utf-8").splitlines(), 1):
            if linha.startswith(" ") or linha != linha.rstrip():
                erros.append(f"{arq.name}:{n}: indentação com espaço ou espaço no fim da linha")

    total = sum(len(t["expressoes"]) for t in tabelas.values())
    print(f"{len(tabelas)} tabelas · {len(medidas)} medidas · {total} expressões DAX conferidas")
    for e in erros:
        print("ERRO:", e)
    print("OK" if not erros else f"{len(erros)} erro(s)")
    return 1 if erros else 0


if __name__ == "__main__":
    sys.exit(main())
