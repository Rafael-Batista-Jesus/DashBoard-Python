"""Dashboard local com dados fictícios de vendas."""

import sys
import webbrowser
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
from dash import Dash, Input, Output, dcc, html
from werkzeug.serving import make_server

ARQUIVO = Path(__file__).resolve().parents[1] / "dados" / "exemplo.csv"
vendas = pd.read_csv(ARQUIVO)
MESES = "Jan Fev Mar Abr Mai Jun Jul Ago Set Out Nov Dez".split()
app = Dash(__name__, title="Vendas | Painel anual", update_title=None)


def numero(valor, casas=0):
    return f"{valor:,.{casas}f}".translate(str.maketrans(",.", ".,"))


def indicador(rotulo, chave):
    return html.Article([html.Span(rotulo), html.Strong(id=chave)])


app.layout = html.Main([
    html.Header([
        html.Div([
            html.Small("RELATÓRIO ANUAL   /   2025"),
            html.H1("Visão geral de vendas"),
        ]),
        dcc.RadioItems(
            id="canal", options=["Todos", *vendas.canal.unique()], value="Todos",
            className="filtros", inputClassName="opcao",
        ),
    ]),
    html.Section([
        indicador("Receita total", "receita"),
        indicador("Pedidos", "pedidos"),
        indicador("Ticket médio", "ticket"),
    ], className="resumo"),
    html.Section([
        html.Article([
            html.H2("Receita mensal"),
            dcc.Graph(id="serie", responsive=True, config={"displayModeBar": False}),
        ]),
        html.Article([
            html.H2("Receita por categoria"),
            html.Div(id="ranking"),
        ]),
    ], className="graficos"),
    html.Footer("Dados fictícios de janeiro a dezembro de 2025 • Valores em reais"),
])


@app.callback(
    Output("receita", "children"), Output("pedidos", "children"),
    Output("ticket", "children"), Output("serie", "figure"),
    Output("ranking", "children"), Input("canal", "value"),
)
def atualizar(canal):
    dados = vendas if canal == "Todos" else vendas[vendas.canal == canal]
    receita = dados.receita.sum()
    pedidos = dados.pedidos.sum()
    ticket = receita / pedidos if pedidos else 0
    mensal = dados.groupby("mes").receita.sum().reindex(range(1, 13), fill_value=0)
    figura = go.Figure(go.Scatter(
        x=MESES, y=mensal, mode="lines+markers",
        line=dict(color="#087d72", width=3), marker=dict(size=7),
        fill="tozeroy", fillcolor="rgba(8,125,114,0.09)",
        text=[f"R$ {numero(v)}" for v in mensal],
        hovertemplate="%{x} · %{text}<extra></extra>",
    ))
    figura.update_layout(
        template="plotly_white", margin=dict(l=0, r=15, t=18, b=0),
        font=dict(family="Segoe UI, sans-serif", color="#53697a"),
        xaxis=dict(showgrid=False, fixedrange=True, automargin=True),
        yaxis=dict(rangemode="tozero", fixedrange=True, gridcolor="#e8eef2",
                   tickprefix="R$ ", tickformat="~s", automargin=True),
    )
    categorias = dados.groupby("categoria").receita.sum().sort_values(ascending=False)
    ranking = []
    for nome, valor in categorias.items():
        percentual = valor / receita * 100 if receita else 0
        ranking.append(html.Div([
            html.Div([html.Span(nome), html.B(f"R$ {numero(valor)}")]),
            html.Progress(value=percentual, max=100, title=f"{numero(percentual, 1)}%"),
        ]))
    return f"R$ {numero(receita)}", numero(pedidos), f"R$ {numero(ticket, 2)}", figura, ranking


if __name__ == "__main__":
    with make_server("127.0.0.1", 8050, app.server, threaded=True) as servidor:
        url = "http://127.0.0.1:8050/"
        print(f"Dashboard em {url}  |  Ctrl+C para encerrar.", flush=True)
        if "--sem-navegador" not in sys.argv:
            webbrowser.open(url)
        servidor.serve_forever()
