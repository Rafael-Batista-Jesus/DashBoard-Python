"""Exploração dos salários anuais da base utilizada na aula 4."""

import hashlib
import io
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import requests
import streamlit as st
from babel import Locale

st.set_page_config(page_title="Salários em dados", page_icon=":material/analytics:", layout="wide")
URL = "https://raw.githubusercontent.com/vqrca/dashboard_salarios_dados/ed31ff6537ad0e1711466576e5e95a908c43d9c8/dados-imersao-final.csv"
SHA256 = "0d7deffd8739b3f72e26761dce9fc1c67a632daad69848d0f7caf22c94af8d86"
ARQUIVO = Path(__file__).parent / "dados" / "salarios-aula.csv"
VIOLETA, LILAS, ROXO = "#9F72FF", "#E0BBFF", "#6037B8"
ESCALA = ["#563090", "#7643DA", "#A278FF", "#CFA5FF", "#F3DAFF"]
FUNDO = "#16121F"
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
    # As categorias repetidas passam a usar códigos compactos na memória.
    for campo in df.select_dtypes(exclude="number"):
        df[campo] = df[campo].astype("category")
    return df


def numero(n):
    return f"{n:,.0f}".replace(",", ".")


def dinheiro(n):
    return "US$ " + numero(n)


def exibir(fig, altura=290):
    fig.update_layout(
        template="plotly_dark", paper_bgcolor=FUNDO, plot_bgcolor=FUNDO, height=altura, separators=",.",
        font=dict(family="Segoe UI, sans-serif", color="#E6DFF5", size=13),
        margin=dict(l=4, r=12, t=14, b=6), hoverlabel=dict(bgcolor="#261C39", font_color="#FAF7FF", bordercolor="#996BEB"),
        legend=dict(orientation="h", y=1.03, yanchor="bottom", title=None),
    )
    fig.update_xaxes(title=None, automargin=True, showgrid=False)
    fig.update_yaxes(title=None, automargin=True, gridcolor="#332A43", zerolinecolor="#514163", tickformat=",.0f")
    st.plotly_chart(fig, theme=None, config={"displayModeBar": False})


def limpar():
    for chave in ["anos", "faixa", "senioridade", "remoto", "cargo", "residencia", "contrato", "tamanho_empresa"]:
        st.session_state.pop(chave, None)


try:
    base = carregar()
except (ValueError, OSError, requests.RequestException) as erro:
    st.error(f"Não foi possível carregar os salários. {erro}")
    st.stop()

st.html("""
<style>
[data-testid="stMetricValue"] {font-variant-numeric:tabular-nums}
@media(max-width:760px){.stMainBlockContainer h1{font-size:1.65rem}}
.stMainBlockContainer {padding:3.6rem 3.5% 5rem;max-width:1550px}
[data-testid="stMetric"], .st-key-serie, .st-key-niveis, .st-key-cargos,
.st-key-regimes, .st-key-histograma, .st-key-paises, .st-key-mapa, .st-key-bolhas {background:#16121F;color:#F6F2FF}
[data-testid="stMetric"] {background:linear-gradient(115deg,#211731,#16121F 85%)}
[data-testid="stMetricLabel"] [data-testid="stIconMaterial"] {color:#BC96FF}
[data-testid="stMetricValue"] {font-size:clamp(1.3rem,2vw,2.1rem);font-weight:650}
[data-testid="stMetricLabel"] {color:#CFC1E8}
.ano-salarios {font-size:12px;font-weight:700;letter-spacing:1.6px;color:#BD99FF}
</style>
""")

with st.sidebar:
    st.header("Filtros", icon=":material/tune:")
    st.caption("Deixe um campo vazio para incluir todas as opções.")
    inicio, fim = st.slider("Ano de referência", 2020, 2025, (2020, 2025), key="anos")
    selecao = base.ano.between(inicio, fim)
    faixas = {
        "Todas as faixas": (0, float("inf")),
        "Abaixo de 50 mil": (0, 50000),
        "50 mil a menos de 100 mil": (50000, 100000),
        "100 mil a menos de 150 mil": (100000, 150000),
        "150 mil a menos de 200 mil": (150000, 200000),
        "200 mil ou mais": (200000, float("inf")),
    }
    faixa = st.selectbox("Salário anual (US$)", list(faixas), key="faixa")
    selecao &= base.usd.between(*faixas[faixa], inclusive="left")
    for campo, nome in [
        ("cargo", "Cargo"), ("senioridade", "Senioridade"), ("remoto", "Modelo de trabalho"),
        ("residencia", "País de residência"), ("contrato", "Contrato"),
        ("tamanho_empresa", "Porte da empresa"),
    ]:
        opcoes = NIVEIS if campo == "senioridade" else list(base[campo].cat.categories)
        if campo == "residencia":
            opcoes.sort(key=lambda x: PAISES.get(x, x))
        nomes = {x: f"{PAISES.get(x, x)} ({x})" for x in opcoes} if campo == "residencia" else {}
        escolhas = st.multiselect(nome, opcoes, placeholder="Todos", key=campo,
                                  format_func=lambda x, rotulos=nomes: rotulos.get(x, x))
        if escolhas:
            selecao &= base[campo].isin(escolhas)
    st.button("Restaurar filtros", icon=":material/restart_alt:", on_click=limpar, width="stretch")
    st.caption(f"[Base da aula 4]({URL}) · {numero(len(base))} registros")

dados = base.loc[selecao]
periodo = str(inicio) if inicio == fim else f"{inicio} – {fim}"
st.html(f'<div class="ano-salarios">MERCADO DE TRABALHO &nbsp; / &nbsp; {periodo}</div>')
st.title("Salários na área de dados", anchor=False)
if dados.empty:
    st.info("Nenhum registro combina com os filtros. Remova uma seleção ou restaure os filtros.")
    st.stop()

mediana = dados.usd.median()
st.caption(f"Salários anuais em US$ · {faixa} · {numero(len(dados))} de {numero(len(base))} registros")

a, b, c, d = st.columns(4)
a.metric("Salário mediano", dinheiro(mediana), border=True, icon=":material/analytics:",
         help="Metade dos salários fica abaixo ou no valor da mediana.")
b.metric("Salário médio", dinheiro(dados.usd.mean()), border=True, icon=":material/payments:")
c.metric("Registros", numero(len(dados)), border=True, icon=":material/table_rows:")
d.metric("Cargos distintos", numero(dados.cargo.nunique()), border=True, icon=":material/work:")

visao, mapa, distribuicao, tabela = st.tabs(
    ["Visão geral", "Mapa salarial", "Distribuição", "Dados e exportação"],
    key="secao", on_change="rerun",
)
if visao.open or mapa.open:
    paises = dados.groupby(["residencia", "residencia_iso3"], dropna=False).usd.agg(
        ["size", "median", "mean"]
    ).reset_index().sort_values("size", ascending=False)
    paises["País"] = paises.residencia.map(PAISES)
    paises["participacao"] = 100 * paises["size"] / len(dados)
    locais = paises.dropna(subset=["residencia_iso3"])

if visao.open:
    with visao:
        with st.container(border=True, key="bolhas"):
            st.subheader("Concentração mundial de salários", anchor=False)
            st.caption("O tamanho das bolhas indica a quantidade de registros. A cor mostra a mediana anual.")
            if not locais.empty:
                grafico, ranking = st.columns([2.6, 1])
                with grafico:
                    fig = px.scatter_geo(
                        locais, locations="residencia_iso3", locationmode="ISO-3",
                        size="size", size_max=58, color="median", projection="natural earth",
                        color_continuous_scale=ESCALA,
                        range_color=(0, locais["median"].max()),
                        custom_data=["País", "size", "participacao", "median", "mean"],
                    )
                    fig.update_traces(
                        marker=dict(sizemin=4, opacity=0.92, line=dict(width=1, color="#E4D4FF")),
                        hovertemplate="<b>%{customdata[0]}</b><br>%{customdata[1]:,.0f} registros"
                                      " · %{customdata[2]:.2f}% da seleção<br>Mediana US$ %{customdata[3]:,.0f}"
                                      "<br>Média US$ %{customdata[4]:,.0f}<extra></extra>",
                    )
                    fig.update_geos(showframe=False, showcoastlines=False, showland=True,
                                    landcolor="#30293F", showcountries=True, countrycolor=FUNDO, bgcolor=FUNDO)
                    fig.update_layout(coloraxis_colorbar=dict(
                        orientation="h", x=0.5, xanchor="center", y=-0.04, thickness=10,
                        len=0.85, tickformat=",.0f", title="Mediana (US$)",
                    ))
                    exibir(fig, 370)
                with ranking:
                    st.markdown("**Países com mais registros**")
                    for _, linha in paises.head(5).iterrows():
                        parte = f"{linha['participacao']:.2f}".replace(".", ",")
                        st.progress(float(linha["participacao"] / 100),
                                    text=f"{linha['País']} · {numero(linha['size'])} ({parte}%)")
                    st.caption("Percentual dos registros selecionados.")
            if len(locais) < len(paises):
                st.caption("Kosovo entra nos totais, mas não tem código geográfico na base para aparecer no mapa.")
        esquerda, direita = st.columns([1.15, 1])
        with esquerda.container(border=True, key="serie"):
            st.subheader("Evolução salarial", anchor=False)
            serie = dados.groupby("ano").usd.agg(["median", "mean", "size"]).reset_index()
            serie.columns = ["ano", "Mediana", "Média", "registros"]
            fig = px.line(serie, x="ano", y=["Mediana", "Média"], markers=True,
                          color_discrete_sequence=[VIOLETA, LILAS], custom_data=["registros"])
            fig.update_traces(line_width=3, marker_size=8,
                              hovertemplate="%{x} · US$ %{y:,.0f}<br>%{customdata[0]:,.0f} registros")
            fig.update_xaxes(type="category")
            fig.update_yaxes(rangemode="tozero")
            exibir(fig)
        with direita.container(border=True, key="niveis"):
            st.subheader("Mediana por senioridade", anchor=False)
            niveis = dados.groupby("senioridade").usd.agg(["median", "size"]).reset_index()
            fig = px.bar(niveis, x="senioridade", y="median", category_orders={"senioridade": NIVEIS},
                         custom_data=["size"], color_discrete_sequence=[VIOLETA], text=niveis["median"].map(numero))
            fig.update_traces(textposition="outside", cliponaxis=False,
                              hovertemplate="%{x} · US$ %{y:,.0f}<br>%{customdata[0]:,.0f} registros<extra></extra>")
            fig.update_yaxes(range=[0, niveis["median"].max()*1.2], visible=False)
            fig.update_layout(bargap=0.4, barcornerradius=6)
            exibir(fig)

if mapa.open:
    with mapa:
        with st.container(border=True, key="mapa"):
            st.subheader("Salários por país de residência", anchor=False)
            medidas = {"Mediana": "median", "Média": "mean", "Registros": "size"}
            opcao = st.segmented_control("Colorir por", list(medidas), default="Mediana",
                                         required=True, label_visibility="collapsed")
            if not locais.empty:
                st.caption("Passe o mouse sobre um país para comparar os salários anuais e o tamanho da amostra. "
                           "Áreas em cinza não têm valores mapeados neste recorte.")
                fig = px.choropleth(
                    locais, locations="residencia_iso3", locationmode="ISO-3", color=medidas[opcao],
                    projection="natural earth", custom_data=["País", "median", "mean", "size"],
                    color_continuous_scale=ESCALA,
                    range_color=(0, locais[medidas[opcao]].max()),
                )
                fig.update_traces(
                    marker_line_color=FUNDO, marker_line_width=0.6,
                    hovertemplate="<b>%{customdata[0]}</b><br>Mediana US$ %{customdata[1]:,.0f}"
                                  "<br>Média US$ %{customdata[2]:,.0f}<br>%{customdata[3]:,.0f} registros<extra></extra>",
                )
                fig.update_geos(showframe=False, showcoastlines=False, showland=True, landcolor="#30293F",
                                showcountries=True, countrycolor=FUNDO, bgcolor=FUNDO)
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

if distribuicao.open:
    with distribuicao:
        with st.container(border=True, key="histograma"):
            st.subheader("Distribuição dos salários anuais em US$", anchor=False)
            # Envie apenas as contagens ao navegador, em vez de cada salário.
            contagens, limites = np.histogram(dados.usd, bins=min(45, dados.usd.nunique()))
            fig = px.bar(x=(limites[1:] + limites[:-1]) / 2, y=contagens,
                         color_discrete_sequence=[VIOLETA])
            fig.update_traces(customdata=np.column_stack((limites[:-1], limites[1:])),
                              hovertemplate="US$ %{customdata[0]:,.0f} a %{customdata[1]:,.0f}"
                                            "<br>%{y:,.0f} registros<extra></extra>")
            fig.add_vline(x=mediana, line_dash="dash", line_color=LILAS, annotation_text="Mediana")
            fig.update_xaxes(tickformat=",.0f")
            fig.update_layout(bargap=0.04)
            exibir(fig)

        esquerda, direita = st.columns([1.15, 1])
        with esquerda.container(border=True, key="cargos"):
            st.subheader("Cargos mais frequentes", anchor=False)
            cargos = dados.groupby("cargo").usd.agg(["size", "median"]).nlargest(8, "size").sort_values("size")
            fig = px.bar(cargos.reset_index(), x="size", y="cargo", orientation="h",
                         custom_data=["median"], color_discrete_sequence=[LILAS], text=cargos["size"].map(numero))
            fig.update_traces(textposition="outside", cliponaxis=False,
                              hovertemplate="%{y}<br>%{x:,.0f} registros<br>Mediana US$ %{customdata[0]:,.0f}<extra></extra>")
            fig.update_layout(barcornerradius=4, bargap=0.35)
            fig.update_xaxes(visible=False, range=[0, cargos["size"].max()*1.35])
            exibir(fig, 320)
        with direita.container(border=True, key="regimes"):
            st.subheader("Modelo de trabalho", anchor=False)
            regimes = dados.remoto.cat.remove_unused_categories().value_counts().reset_index()
            fig = px.pie(regimes, names="remoto", values="count", hole=0.63, color="remoto",
                         color_discrete_map={"Presencial": VIOLETA, "Remoto": LILAS, "Híbrido": ROXO})
            fig.update_traces(marker_line_color=FUNDO, textinfo="percent", textposition="outside",
                              hovertemplate="%{label} · %{value:,.0f} registros<extra></extra>")
            exibir(fig, 320)

if tabela.open:
    with tabela:
        st.download_button("Baixar CSV filtrado", lambda: dados.to_csv(index=False).encode("utf-8-sig"),
                           file_name="salarios.csv", mime="text/csv", icon=":material/download:")
        st.caption("Prévia de até 500 linhas. O CSV inclui todos os registros selecionados e mantém as colunas originais.")
        st.dataframe(dados.head(500), hide_index=True, width="stretch")
