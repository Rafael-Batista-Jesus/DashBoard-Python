"""Preparação e cálculos usados no notebook e no painel."""

from pathlib import Path

import pandas as pd

ARQUIVO = Path(__file__).resolve().parents[1] / "dados" / "exemplo.csv"
MESES = "Jan Fev Mar Abr Mai Jun Jul Ago Set Out Nov Dez".split()


def preparar(df):
    """Valida a base mensal sem descartar vendas silenciosamente."""
    chaves = ["mes", "canal", "categoria"]
    colunas = chaves + ["pedidos", "receita"]
    faltam = set(colunas) - set(df.columns)
    if faltam:
        raise ValueError("Colunas ausentes: " + ", ".join(sorted(faltam)))

    dados = df[colunas].copy()
    for coluna in ["canal", "categoria"]:
        dados[coluna] = dados[coluna].astype("string").str.strip().replace("", pd.NA)
    for coluna in ["mes", "pedidos", "receita"]:
        dados[coluna] = pd.to_numeric(dados[coluna], errors="coerce")

    if dados.empty or dados.isna().any().any():
        raise ValueError("Verifique se há linhas de vendas e se os campos estão preenchidos corretamente.")
    if not dados["mes"].isin(range(1, 13)).all():
        raise ValueError("Use números inteiros de 1 a 12 para os meses.")
    if (dados["pedidos"] < 0).any() or (dados["pedidos"] % 1 != 0).any():
        raise ValueError("A quantidade de pedidos deve ser inteira e não negativa.")
    if not dados["receita"].between(0, float("inf"), inclusive="left").all():
        raise ValueError("A receita deve ser um valor finito e não negativo.")
    if ((dados["pedidos"] == 0) & (dados["receita"] > 0)).any():
        raise ValueError("Há receita sem pedidos. Confira os totais dessa linha.")
    if dados.duplicated(chaves).any():
        raise ValueError("Deve existir só uma linha por mês, canal e categoria.")

    return dados.astype({"mes": int, "pedidos": int})


def resumir(dados, grupo):
    # Somamos primeiro para que cada pedido tenha o mesmo peso no ticket médio.
    resumo = dados.groupby(grupo, as_index=False)[["pedidos", "receita"]].sum()
    resumo["ticket"] = resumo["receita"] / resumo["pedidos"].replace(0, float("nan"))
    return resumo


def numero(valor, casas=0):
    return f"{valor:,.{casas}f}".translate(str.maketrans(",.", ".,"))


def reais(valor):
    return f"R$ {numero(valor, 2)}" if pd.notna(valor) else "—"
