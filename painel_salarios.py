"""Exploração dos salários anuais da base utilizada na aula 4."""

import hashlib
import io
from pathlib import Path

import pandas as pd
import plotly.express as px
import requests
import streamlit as st

st.set_page_config(page_title="Salários em dados", page_icon=":material/analytics:", layout="wide")
URL = "https://raw.githubusercontent.com/vqrca/dashboard_salarios_dados/ed31ff6537ad0e1711466576e5e95a908c43d9c8/dados-imersao-final.csv"
SHA256 = "0d7deffd8739b3f72e26761dce9fc1c67a632daad69848d0f7caf22c94af8d86"
ARQUIVO = Path(__file__).parent / "dados" / "salarios-aula.csv"
AZUL, VERDE, LILAS = "#305BD2", "#008779", "#8653BD"
NIVEIS = ["Júnior", "Pleno", "Sênior", "Executivo"]


@st.cache_data(show_spinner="Carregando os salários da aula…")
def carregar():
    # O CSV fica fora do Git. Valide a versão antes de salvar ou ler.
    if ARQUIVO.exists():
        conteudo = ARQUIVO.read_bytes()
    else:
        resposta = requests.get(URL, timeout=45)
        resposta.raise_for_status()
        conteudo = resposta.content
    if hashlib.sha256(conteudo).hexdigest() != SHA256:
        raise ValueError("A base não corresponde à edição da aula. Confira dados/salarios-aula.csv.")
    if not ARQUIVO.exists():
        ARQUIVO.parent.mkdir(exist_ok=True)
        ARQUIVO.write_bytes(conteudo)
    df = pd.read_csv(io.BytesIO(conteudo))
    for campo in ["senioridade", "contrato", "remoto", "tamanho_empresa"]:
        df[campo] = df[campo].str.capitalize().replace({
            "Junior": "Júnior", "Senior": "Sênior", "Hibrido": "Híbrido", "Media": "Média",
        })
    return df


def numero(n):
    return f"{n:,.0f}".replace(",", ".")


def dinheiro(n):
    return "US$ " + numero(n)


def exibir(fig, altura=290):
    fig.update_layout(
        template="plotly_white", height=altura, separators=",.",
        font=dict(family="Segoe UI, sans-serif", color="#465975", size=13),
        margin=dict(l=4, r=12, t=14, b=6), hoverlabel=dict(bgcolor="white"),
        legend=dict(orientation="h", y=1.03, yanchor="bottom", title=None),
    )
    fig.update_xaxes(title=None, automargin=True, showgrid=False)
    fig.update_yaxes(title=None, automargin=True, gridcolor="#EAF0F7", tickformat=",.0f")
    st.plotly_chart(fig, theme=None, config={"displayModeBar": False})


def limpar():
    for chave in ["anos", "senioridade", "remoto", "cargo", "residencia", "contrato", "tamanho_empresa"]:
        st.session_state.pop(chave, None)


try:
    base = carregar()
except (ValueError, OSError, requests.RequestException) as erro:
    st.error(f"Não foi possível carregar os salários. {erro}")
    st.stop()

st.html("""
<style>
.stMainBlockContainer {padding:3.6rem 3.5% 5rem;max-width:1550px}
[data-testid="stMetric"], .st-key-serie, .st-key-niveis, .st-key-cargos,
.st-key-regimes, .st-key-histograma, .st-key-paises {background:white}
[data-testid="stMetricValue"] {font-size:clamp(1.3rem,2vw,2.1rem);font-weight:650}
[data-testid="stMetricLabel"] {color:#526783}
.ano-salarios {font-size:12px;font-weight:700;letter-spacing:1.6px;color:#345ac1}
</style>
""")

with st.sidebar:
    st.header("Filtros", icon=":material/tune:")
    inicio, fim = st.slider("Ano de referência", 2020, 2025, (2020, 2025), key="anos")
    dados = base[base.ano.between(inicio, fim)]
    for campo, nome in [
        ("cargo", "Cargo"), ("senioridade", "Senioridade"), ("remoto", "Modelo de trabalho"),
        ("residencia", "País de residência"), ("contrato", "Contrato"),
        ("tamanho_empresa", "Porte da empresa"),
    ]:
        opcoes = NIVEIS if campo == "senioridade" else sorted(base[campo].unique())
        nomes = {"BR": "Brasil (BR)", "US": "Estados Unidos (US)", "GB": "Reino Unido (GB)",
                 "CA": "Canadá (CA)", "PT": "Portugal (PT)"} if campo == "residencia" else {}
        escolhas = st.multiselect(nome, opcoes, placeholder="Todos", key=campo,
                                  format_func=lambda x, rotulos=nomes: rotulos.get(x, x))
        if escolhas:
            dados = dados[dados[campo].isin(escolhas)]
    st.button("Restaurar filtros", icon=":material/restart_alt:", on_click=limpar, width="stretch")
    st.caption(f"[Base da aula 4]({URL}) · {numero(len(base))} registros")

periodo = str(inicio) if inicio == fim else f"{inicio} – {fim}"
st.html(f'<div class="ano-salarios">MERCADO DE TRABALHO &nbsp; / &nbsp; {periodo}</div>')
st.title("Salários na área de dados", anchor=False)
if dados.empty:
    st.info("Nenhum registro combina com os filtros. Remova uma seleção ou restaure os filtros.")
    st.stop()

participacao = dados.residencia.eq("US").mean() * 100
percentual = f"{participacao:.1f}".replace(".", ",")
st.caption(f"Valores anuais em dólares americanos. {percentual}% dos registros selecionados são de residentes nos EUA.")

a, b, c, d = st.columns(4)
a.metric("Salário mediano", dinheiro(dados.usd.median()), border=True, icon=":material/analytics:",
         help="Metade dos salários fica abaixo ou no valor da mediana.")
b.metric("Salário médio", dinheiro(dados.usd.mean()), border=True, icon=":material/payments:")
c.metric("Registros", numero(len(dados)), border=True, icon=":material/table_rows:")
d.metric("Cargos distintos", numero(dados.cargo.nunique()), border=True, icon=":material/work:")

visao, distribuicao, tabela = st.tabs(["Visão geral", "Distribuição e países", "Dados e exportação"])
with visao:
    esquerda, direita = st.columns([1.15, 1])
    with esquerda.container(border=True, key="serie"):
        st.subheader("Evolução salarial", anchor=False)
        serie = dados.groupby("ano").usd.agg(["median", "mean", "size"]).reset_index()
        serie.columns = ["ano", "Mediana", "Média", "registros"]
        fig = px.line(serie, x="ano", y=["Mediana", "Média"], markers=True,
                      color_discrete_sequence=[AZUL, VERDE], custom_data=["registros"])
        fig.update_traces(line_width=3, marker_size=8,
                          hovertemplate="%{x} · US$ %{y:,.0f}<br>%{customdata[0]:,.0f} registros")
        fig.update_xaxes(type="category")
        fig.update_yaxes(rangemode="tozero")
        exibir(fig)
    with direita.container(border=True, key="niveis"):
        st.subheader("Mediana por senioridade", anchor=False)
        niveis = dados.groupby("senioridade").usd.agg(["median", "size"]).reset_index()
        fig = px.bar(niveis, x="senioridade", y="median", category_orders={"senioridade": NIVEIS},
                     custom_data=["size"], color_discrete_sequence=[AZUL], text=niveis["median"].map(numero))
        fig.update_traces(textposition="outside", cliponaxis=False,
                          hovertemplate="%{x} · US$ %{y:,.0f}<br>%{customdata[0]:,.0f} registros<extra></extra>")
        fig.update_yaxes(range=[0, niveis["median"].max()*1.2], visible=False)
        fig.update_layout(bargap=0.4, barcornerradius=6)
        exibir(fig)

    esquerda, direita = st.columns([1.15, 1])
    with esquerda.container(border=True, key="cargos"):
        st.subheader("Cargos mais frequentes", anchor=False)
        cargos = dados.groupby("cargo").usd.agg(["size", "median"]).nlargest(8, "size").sort_values("size")
        fig = px.bar(cargos.reset_index(), x="size", y="cargo", orientation="h",
                     custom_data=["median"], color_discrete_sequence=[VERDE], text=cargos["size"].map(numero))
        fig.update_traces(textposition="outside", cliponaxis=False,
                          hovertemplate="%{y}<br>%{x:,.0f} registros<br>Mediana US$ %{customdata[0]:,.0f}<extra></extra>")
        fig.update_layout(barcornerradius=4, bargap=0.35)
        fig.update_xaxes(visible=False, range=[0, cargos["size"].max()*1.35])
        exibir(fig, 320)
    with direita.container(border=True, key="regimes"):
        st.subheader("Modelo de trabalho", anchor=False)
        regimes = dados.remoto.value_counts().reset_index()
        fig = px.pie(regimes, names="remoto", values="count", hole=0.63, color="remoto",
                     color_discrete_map={"Presencial": AZUL, "Remoto": VERDE, "Híbrido": LILAS})
        fig.update_traces(textinfo="percent", textposition="outside",
                          hovertemplate="%{label} · %{value:,.0f} registros<extra></extra>")
        exibir(fig, 320)

with distribuicao:
    with st.container(border=True, key="histograma"):
        st.subheader("Distribuição dos salários anuais em US$", anchor=False)
        fig = px.histogram(dados, x="usd", nbins=45, color_discrete_sequence=[AZUL])
        fig.add_vline(x=dados.usd.median(), line_dash="dash", line_color=VERDE, annotation_text="Mediana")
        fig.update_xaxes(tickformat=",.0f")
        fig.update_layout(bargap=0.04)
        exibir(fig)
    with st.container(border=True, key="paises"):
        st.subheader("Salários por país de residência", anchor=False)
        st.caption("Códigos de duas letras. Compare o número de registros antes de interpretar as diferenças.")
        paises = dados.groupby("residencia").usd.agg(["size", "median", "mean"]).sort_values("size", ascending=False)
        paises.columns = ["Registros", "Mediana (US$)", "Média (US$)"]
        paises.index.name = "País"
        st.dataframe(paises.round(0), width="stretch")

with tabela:
    st.download_button("Baixar CSV filtrado", lambda: dados.to_csv(index=False).encode("utf-8-sig"),
                       file_name="salarios.csv", mime="text/csv", icon=":material/download:")
    st.caption("Prévia de até 500 linhas. O CSV inclui todos os registros selecionados e mantém as colunas originais.")
    st.dataframe(dados.head(500), hide_index=True, width="stretch")
