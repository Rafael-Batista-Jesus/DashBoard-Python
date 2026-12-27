"""Exploração dos salários anuais da base utilizada na aula 4."""

import hashlib
import io
from pathlib import Path

import pandas as pd
import plotly.express as px
import requests
import streamlit as st
from babel import Locale

st.set_page_config(page_title="Salários em dados", page_icon=":material/analytics:", layout="wide")
URL = "https://raw.githubusercontent.com/vqrca/dashboard_salarios_dados/ed31ff6537ad0e1711466576e5e95a908c43d9c8/dados-imersao-final.csv"
SHA256 = "0d7deffd8739b3f72e26761dce9fc1c67a632daad69848d0f7caf22c94af8d86"
ARQUIVO = Path(__file__).parent / "dados" / "salarios-aula.csv"
AZUL, VERDE, LILAS = "#305BD2", "#008779", "#8653BD"
NIVEIS = ["Júnior", "Pleno", "Sênior", "Executivo"]
PAISES = Locale.parse("pt_BR").territories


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
.st-key-regimes, .st-key-histograma, .st-key-paises, .st-key-mapa {background:white}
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
        nomes = {x: f"{PAISES.get(x, x)} ({x})" for x in opcoes} if campo == "residencia" else {}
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

visao, mapa, distribuicao, tabela = st.tabs(
    ["Visão geral", "Mapa salarial", "Distribuição", "Dados e exportação"]
)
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

with mapa:
    paises = dados.groupby(["residencia", "residencia_iso3"], dropna=False).usd.agg(
        ["size", "median", "mean"]
    ).reset_index().sort_values("size", ascending=False)
    paises["País"] = paises.residencia.map(PAISES)
    with st.container(border=True, key="mapa"):
        st.subheader("Salários por país de residência", anchor=False)
        medidas = {"Mediana": "median", "Média": "mean", "Registros": "size"}
        opcao = st.segmented_control("Colorir por", list(medidas), default="Mediana",
                                     required=True, label_visibility="collapsed")
        locais = paises.dropna(subset=["residencia_iso3"])
        if not locais.empty:
            st.caption("Passe o mouse sobre um país para comparar os salários anuais e o tamanho da amostra. "
                       "Áreas em cinza não têm valores mapeados neste recorte.")
            fig = px.choropleth(
                locais, locations="residencia_iso3", locationmode="ISO-3", color=medidas[opcao],
                projection="natural earth", custom_data=["País", "median", "mean", "size"],
                color_continuous_scale=["#C5EDE8", "#48BAAF", "#197FA4", "#334CB8", "#252465"],
                range_color=(0, locais[medidas[opcao]].max()),
            )
            fig.update_traces(
                marker_line_color="white", marker_line_width=0.6,
                hovertemplate="<b>%{customdata[0]}</b><br>Mediana US$ %{customdata[1]:,.0f}"
                              "<br>Média US$ %{customdata[2]:,.0f}<br>%{customdata[3]:,.0f} registros<extra></extra>",
            )
            fig.update_geos(showframe=False, showcoastlines=False, showland=True, landcolor="#E3E9F1",
                            showcountries=True, countrycolor="white", bgcolor="white")
            fig.update_layout(coloraxis_colorbar=dict(
                orientation="h", x=0.5, xanchor="center", y=-0.04, thickness=12, len=0.8,
                tickformat=",.0f", title="Registros" if opcao == "Registros" else f"{opcao} (US$)",
            ))
            exibir(fig, 490)
        if len(locais) < len(paises):
            st.info("Kosovo não tem código ISO de três letras na base. Os registros aparecem na tabela abaixo.")
    with st.container(border=True, key="paises"):
        st.subheader("Comparação entre países", anchor=False)
        resumo = paises[["País", "size", "median", "mean"]].copy()
        resumo.columns = ["País", "Registros", "Mediana (US$)", "Média (US$)"]
        st.dataframe(resumo.round(0), hide_index=True, width="stretch")

with distribuicao:
    with st.container(border=True, key="histograma"):
        st.subheader("Distribuição dos salários anuais em US$", anchor=False)
        fig = px.histogram(dados, x="usd", nbins=45, color_discrete_sequence=[AZUL])
        fig.add_vline(x=dados.usd.median(), line_dash="dash", line_color=VERDE, annotation_text="Mediana")
        fig.update_xaxes(tickformat=",.0f")
        fig.update_layout(bargap=0.04)
        exibir(fig)

with tabela:
    st.download_button("Baixar CSV filtrado", lambda: dados.to_csv(index=False).encode("utf-8-sig"),
                       file_name="salarios.csv", mime="text/csv", icon=":material/download:")
    st.caption("Prévia de até 500 linhas. O CSV inclui todos os registros selecionados e mantém as colunas originais.")
    st.dataframe(dados.head(500), hide_index=True, width="stretch")
