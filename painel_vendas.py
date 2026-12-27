"""Aula 4 • Execute com Iniciar-Vendas.cmd ou streamlit run painel_vendas.py."""

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from vendas import ARQUIVO, MESES, numero, preparar, reais, resumir

st.set_page_config(page_title="Vendas • 2025", page_icon=":material/monitoring:", layout="wide")
AZUL, VERDE, ROXO = "#2463DC", "#008C83", "#7955C9"

st.html("""
<style>
.stMainBlockContainer {padding: 3.7rem 3.5% 4rem; max-width: 1500px}
[data-testid="stMetric"], .st-key-mensal, .st-key-ranking,
.st-key-canais, .st-key-ticket, .st-key-tabela {background: white}
[data-testid="stMetricValue"] {font-size: clamp(1.2rem, 2.1vw, 2rem); font-weight: 650}
[data-testid="stMetricLabel"] {color: #506580}
[data-testid="stMetricLabel"] span[data-testid="stIconMaterial"] {color: #2160d8}
[data-testid="stMetricValue"] {font-variant-numeric:tabular-nums}
.periodo-vendas {font-size:12px;font-weight:700;letter-spacing:1.6px;color:#2456AE}
@media(max-width:760px){.stMainBlockContainer h1{font-size:1.65rem}}
</style>
""")


def mostrar(figura):
    """Mantém o mesmo estilo nos quatro gráficos."""
    figura.update_layout(
        template="plotly_white", height=260, margin=dict(l=0, r=12, t=12, b=5),
        font=dict(family="Segoe UI, sans-serif", size=13, color="#526782"),
        separators=",.", hoverlabel=dict(bgcolor="white", font_size=14),
    )
    figura.update_xaxes(title=None, showgrid=False, automargin=True, fixedrange=True)
    figura.update_yaxes(title=None, gridcolor="#EAF0F7", automargin=True, fixedrange=True)
    st.plotly_chart(figura, theme=None, config={"displayModeBar": False})


def barras(tabela, coluna, cor):
    """Ordena as categorias e deixa espaço para ler os valores das barras."""
    ordem = tabela.sort_values(coluna)
    rotulos = ordem[coluna].map(numero if coluna == "pedidos" else reais)
    fig = go.Figure(go.Bar(x=ordem[coluna], y=ordem["categoria"], orientation="h", text=rotulos))
    fig.update_traces(marker_color=cor, textposition="outside", cliponaxis=False,
                      hovertemplate="%{y} · %{text}<extra></extra>")
    fig.update_layout(bargap=0.46, barcornerradius=5)
    fig.update_xaxes(visible=False, range=[0, max(1, ordem[coluna].max() * 1.65)])
    fig.update_yaxes(showgrid=False)
    mostrar(fig)


def restaurar():
    for chave in ["periodo", "canais_filtro", "categorias_filtro", "medida"]:
        st.session_state.pop(chave, None)


@st.cache_data(show_spinner=False, max_entries=2)
def carregar(arquivo, modificado_em):
    # A data de alteração invalida o cache assim que o CSV muda.
    return preparar(pd.read_csv(arquivo))


# 1. Dados locais e filtros
try:
    df = carregar(ARQUIVO, ARQUIVO.stat().st_mtime_ns)
except (OSError, ValueError) as erro:
    st.error(f"Não foi possível ler a base de vendas. {erro}")
    st.stop()

canais = df["canal"].unique().tolist()
categorias = sorted(df["categoria"].unique())

with st.sidebar:
    st.header("Filtros", icon=":material/tune:")
    inicio, fim = st.select_slider(
        "Período de 2025", range(1, 13), value=(1, 12),
        format_func=lambda mes: MESES[mes - 1], key="periodo",
    )
    canais_ativos = st.multiselect("Canais de venda", canais, default=canais,
                                   key="canais_filtro", placeholder="Selecione um canal")
    categorias_ativas = st.multiselect("Categorias", categorias, default=categorias,
                                       key="categorias_filtro", placeholder="Selecione uma categoria")
    st.button("Restaurar filtros", icon=":material/restart_alt:", on_click=restaurar, width="stretch")
    st.divider()
    st.caption("Dados fictícios de 2025 · Valores em reais")

dados = df[
    df["mes"].between(inicio, fim)
    & df["canal"].isin(canais_ativos)
    & df["categoria"].isin(categorias_ativas)
].sort_values(["mes", "canal", "categoria"])

periodo = MESES[inicio - 1] if inicio == fim else f"{MESES[inicio - 1]} – {MESES[fim - 1]}"
st.html(f'<div class="periodo-vendas">VENDAS &nbsp; / &nbsp; {periodo.upper()} 2025</div>')
with st.container(horizontal=True, vertical_alignment="center", horizontal_alignment="distribute"):
    st.title("Desempenho de vendas", anchor=False, width="content")
    st.download_button(
        "Baixar CSV", dados.to_csv(index=False).encode("utf-8-sig"),
        file_name="vendas_filtradas.csv", mime="text/csv", icon=":material/download:",
        disabled=dados.empty, on_click="ignore",
    )

if dados.empty:
    st.info("Nenhuma venda para esta seleção. Escolha pelo menos um canal e uma categoria ou restaure os filtros.")
    st.stop()

# 2. Indicadores do período
receita = dados["receita"].sum()
pedidos = dados["pedidos"].sum()
ticket = receita / pedidos if pedidos else None
mensal = resumir(dados, "mes")
mensal["mês"] = mensal["mes"].map(lambda mes: MESES[mes - 1])

col1, col2, col3 = st.columns(3)
col1.metric("Receita total", reais(receita), icon=":material/payments:", border=True)
col2.metric("Pedidos", numero(pedidos), icon=":material/shopping_bag:", border=True)
col3.metric("Ticket médio", reais(ticket), icon=":material/confirmation_number:", border=True,
            help="Receita total dividida pelo número de pedidos no período.")

# 3. O seletor altera os três gráficos de vendas.
with st.container(horizontal=True, vertical_alignment="center", horizontal_alignment="distribute"):
    medida = st.segmented_control("Analisar por", ["Receita", "Pedidos"], default="Receita",
                                  required=True, key="medida", label_visibility="collapsed")
    campo = medida.lower()
    formatar = reais if campo == "receita" else numero
    if len(mensal) > 1 and mensal[campo].nunique() > 1:
        pico = mensal.loc[mensal[campo].idxmax()]
        st.caption(f"Maior {medida.lower() if campo == 'receita' else 'volume de pedidos'} em "
                   f"{pico['mês']} · {formatar(pico[campo])}")
esquerda, direita = st.columns([1.2, 1])

with esquerda.container(border=True, key="mensal"):
    st.subheader(f"{medida} por mês", anchor=False)
    fig = go.Figure(go.Scatter(x=mensal["mês"], y=mensal[campo], mode="lines+markers"))
    fig.update_traces(
        line=dict(width=3, color=AZUL), marker=dict(size=8, line=dict(width=2, color="white")),
        fill="tozeroy", fillcolor="rgba(36,99,220,0.09)",
        text=mensal[campo].map(formatar), hovertemplate="%{x} · %{text}<extra></extra>",
    )
    fig.update_yaxes(rangemode="tozero", tickformat=",.0f", tickprefix="R$ " if campo == "receita" else "")
    mostrar(fig)

with direita.container(border=True, key="ranking"):
    st.subheader(f"{medida} por categoria", anchor=False)
    por_categoria = resumir(dados, "categoria")
    barras(por_categoria, campo, VERDE)

esquerda, direita = st.columns([1.2, 1])
with esquerda.container(border=True, key="canais"):
    st.subheader(f"{medida} por canal", anchor=False)
    por_canal = resumir(dados, "canal")
    if por_canal[campo].sum() > 0:
        cores = {nome: [AZUL, VERDE, ROXO][i % 3] for i, nome in enumerate(canais)}
        fig = go.Figure(go.Pie(labels=por_canal["canal"], values=por_canal[campo],
                               hole=0.62, marker_colors=por_canal["canal"].map(cores).tolist()))
        fig.update_traces(textinfo="percent", textposition="inside", textfont_size=14,
                          marker_line=dict(color="white", width=3), sort=False,
                          customdata=por_canal[campo].map(formatar),
                          hovertemplate="%{label} · %{customdata}<extra></extra>")
        fig.update_layout(legend_title=None, legend=dict(orientation="h", x=0.5, xanchor="center", y=-0.03))
        mostrar(fig)
    else:
        st.info("O total é zero. Não há participação para calcular.")

with direita.container(border=True, key="ticket"):
    st.subheader("Ticket médio por categoria", anchor=False)
    por_ticket = por_categoria.dropna(subset=["ticket"])
    if por_ticket.empty:
        st.info("Sem pedidos para calcular o ticket médio.")
    else:
        barras(por_ticket, "ticket", ROXO)

# 4. A tabela e o download usam exatamente as linhas filtradas.
with st.container(border=True, key="tabela"):
    st.subheader("Dados detalhados", anchor=False)
    st.caption(f"{len(dados)} registros · Cada linha reúne as vendas de uma categoria em um canal e mês.")
    tabela = dados.copy()
    tabela["mes"] = tabela["mes"].map(lambda mes: MESES[mes - 1])
    tabela["receita"] = tabela["receita"].map(reais)
    tabela.columns = ["Mês", "Canal", "Categoria", "Pedidos", "Receita"]
    st.dataframe(tabela, hide_index=True, width="stretch")
