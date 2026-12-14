import altair as alt
import pandas as pd
import streamlit as st

from agente import criar_agente, perguntar
from dados import buscar_partida
from eventos import eventos_principais
from jogador import perfil_jogador
from narracao import narrar_partida
from resumo import resumir_partida

st.set_page_config(page_title="Análise de Futebol", page_icon="⚽", layout="wide")

VERMELHO = "#dc2626"
AZUL = "#38bdf8"

FILTROS = {
    "Gols": "Gol de",
    "Assistências": "Assistência",
    "Cartões": "Card",
    "Pênaltis": "pênaltis",
}


@st.cache_data
def carregar(match_id):
    return buscar_partida(match_id)


@st.cache_data
def tabela_jogadores(match_id):
    eventos = carregar(match_id)
    linhas = []
    for nome in sorted(eventos["player"].dropna().unique()):
        linhas.append(perfil_jogador(eventos, nome))
    return pd.DataFrame(linhas)


def pegar_placar(eventos):
    times = eventos["team"].unique()
    chutes = eventos[(eventos["type"] == "Shot") & (eventos["shot_outcome"] == "Goal")]
    normais = chutes[chutes["period"] <= 4]
    penaltis = chutes[chutes["period"] == 5]
    return {
        "time_a": times[0],
        "time_b": times[1],
        "gols_a": len(normais[normais["team"] == times[0]]),
        "gols_b": len(normais[normais["team"] == times[1]]),
        "pen_a": len(penaltis[penaltis["team"] == times[0]]),
        "pen_b": len(penaltis[penaltis["team"] == times[1]]),
    }


def com_emoji(linha):
    if "pênaltis" in linha:
        return "🥅 " + linha
    if "Gol de" in linha:
        return "⚽ " + linha
    if "Assistência" in linha:
        return "👟 " + linha
    if "Red Card" in linha or "Second Yellow" in linha:
        return "🟥 " + linha
    if "Yellow Card" in linha:
        return "🟨 " + linha
    return linha


def traduzir(time):
    if time == "France":
        return "França"
    return time


def cor_do_time(time):
    if time == "France":
        return VERMELHO
    return AZUL


with st.sidebar:
    st.header("⚽ Partida")
    match_id = st.number_input("ID da partida", value=3869685, step=1)
    if st.button("Carregar partida"):
        st.session_state["match_id"] = int(match_id)

st.title("Análise de Partidas de Futebol")

if "match_id" not in st.session_state:
    st.info("Escolha o ID da partida na barra lateral e clique em Carregar partida.")
    st.stop()

id_partida = st.session_state["match_id"]
eventos = carregar(id_partida)
jogadores = sorted(eventos["player"].dropna().unique())
p = pegar_placar(eventos)

st.markdown(
    f"<h2 style='text-align: center'>{traduzir(p['time_a'])} {p['gols_a']} x {p['gols_b']} {traduzir(p['time_b'])}</h2>",
    unsafe_allow_html=True,
)
if p["pen_a"] + p["pen_b"] > 0:
    st.markdown(
        f"<p style='text-align: center'>Pênaltis: {p['pen_a']} x {p['pen_b']}</p>",
        unsafe_allow_html=True,
    )

aba_resumo, aba_narracao, aba_eventos, aba_jogador, aba_stats, aba_comparar, aba_agente = st.tabs(
    ["📝 Resumo", "🎙️ Narração", "📋 Eventos", "👤 Jogador", "📊 Estatísticas", "⚔️ Comparação", "🤖 Agente"]
)

with aba_eventos:
    escolhidos = st.multiselect(
        "O que mostrar?", list(FILTROS.keys()), default=list(FILTROS.keys())
    )
    for linha in eventos_principais(eventos):
        for nome in escolhidos:
            if FILTROS[nome] in linha:
                st.write(com_emoji(linha).replace("France", "França"))
                break

with aba_jogador:
    escolhido = st.selectbox("Escolha um jogador", jogadores)
    perfil = perfil_jogador(eventos, escolhido)

    st.subheader(f"{perfil['nome']} ({traduzir(perfil['time'])})")
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Passes", perfil["passes"])
    col2.metric("Finalizações", perfil["finalizacoes"])
    col3.metric("Desarmes", perfil["desarmes"])
    col4.metric("Minutos jogados", perfil["minutos_jogados"])

    grafico = pd.DataFrame(
        {"Quantidade": [perfil["passes"], perfil["finalizacoes"], perfil["desarmes"]]},
        index=["Passes", "Finalizações", "Desarmes"],
    )
    st.bar_chart(grafico, color=cor_do_time(perfil["time"]))

with aba_stats:
    tabela = tabela_jogadores(id_partida)

    st.subheader("Top 10 em passes")
    top = tabela.sort_values("passes", ascending=False).head(10)
    times_top = list(top["time"].unique())
    cores_top = [cor_do_time(t) for t in times_top]
    nomes_top = [traduzir(t) for t in times_top]
    top = top.copy()
    top["time"] = top["time"].apply(traduzir)
    grafico_top = (
        alt.Chart(top)
        .mark_bar()
        .encode(
            x=alt.X("passes:Q", title="Passes"),
            y=alt.Y("nome:N", sort="-x", title=""),
            color=alt.Color(
                "time:N",
                title="Time",
                scale=alt.Scale(domain=nomes_top, range=cores_top),
            ),
        )
    )
    st.altair_chart(grafico_top)

    st.subheader("Todos os jogadores")
    st.caption("Clique no título de uma coluna para ordenar.")
    tabela_exibida = tabela.copy()
    tabela_exibida["time"] = tabela_exibida["time"].apply(traduzir)
    st.dataframe(tabela_exibida)

with aba_comparar:
    c1, c2 = st.columns(2)
    nome_a = c1.selectbox("Jogador 1", jogadores, index=0)
    nome_b = c2.selectbox("Jogador 2", jogadores, index=1)

    perfil_a = perfil_jogador(eventos, nome_a)
    perfil_b = perfil_jogador(eventos, nome_b)

    for coluna, pf in [(c1, perfil_a), (c2, perfil_b)]:
        coluna.subheader(f"{pf['nome']} ({traduzir(pf['time'])})")
        coluna.metric("Passes", pf["passes"])
        coluna.metric("Finalizações", pf["finalizacoes"])
        coluna.metric("Desarmes", pf["desarmes"])
        coluna.metric("Minutos jogados", pf["minutos_jogados"])

    cor_a = cor_do_time(perfil_a["time"])
    cor_b = cor_do_time(perfil_b["time"])
    if cor_a == cor_b:
        if cor_b == VERMELHO:
            cor_b = "#7f1d1d"
        else:
            cor_b = "#0369a1"

    dados_comparacao = pd.DataFrame(
        {
            "Estatística": ["Passes", "Finalizações", "Desarmes"] * 2,
            "Jogador": [perfil_a["nome"]] * 3 + [perfil_b["nome"]] * 3,
            "Quantidade": [
                perfil_a["passes"], perfil_a["finalizacoes"], perfil_a["desarmes"],
                perfil_b["passes"], perfil_b["finalizacoes"], perfil_b["desarmes"],
            ],
        }
    )
    grafico_comparacao = (
        alt.Chart(dados_comparacao)
        .mark_bar()
        .encode(
            x=alt.X("Quantidade:Q", title="Quantidade"),
            y=alt.Y("Estatística:N", sort=["Passes", "Finalizações", "Desarmes"], title=""),
            yOffset="Jogador:N",
            color=alt.Color(
                "Jogador:N",
                title="Jogador",
                scale=alt.Scale(domain=[perfil_a["nome"], perfil_b["nome"]], range=[cor_a, cor_b]),
            ),
        )
    )
    st.altair_chart(grafico_comparacao)

with aba_agente:
    st.write("Pergunte algo sobre a partida. Exemplo: *Quem deu mais passes na partida?*")
    pergunta = st.text_input("Sua pergunta")
    if st.button("Perguntar") and pergunta:
        with st.spinner("Pensando..."):
            agente = criar_agente(id_partida)
            resposta = perguntar(agente, pergunta)
        st.write(resposta)

with aba_resumo:
    if st.button("Gerar resumo"):
        with st.spinner("Escrevendo o resumo..."):
            st.write(resumir_partida(id_partida))

with aba_narracao:
    estilos = {"Formal": "formal", "Humorístico": "humoristico", "Técnico": "tecnico"}
    escolha = st.radio("Estilo da narração", list(estilos.keys()), horizontal=True)
    if st.button("Gerar narração"):
        with st.spinner("Escrevendo a narração..."):
            st.write(narrar_partida(id_partida, estilos[escolha]))