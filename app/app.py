import streamlit as st

from dados import buscar_partida
from eventos import eventos_principais
from jogador import perfil_jogador

st.set_page_config(page_title="Análise de Futebol", page_icon="⚽", layout="wide")


@st.cache_data
def carregar(match_id):
    return buscar_partida(match_id)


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


with st.sidebar:
    st.header("⚽ Partida")
    match_id = st.number_input("ID da partida", value=3869685, step=1)
    if st.button("Carregar partida", use_container_width=True):
        st.session_state["match_id"] = int(match_id)

st.title("Análise de Partidas de Futebol")

if "match_id" not in st.session_state:
    st.info("Escolha o ID da partida na barra lateral e clique em Carregar partida.")
    st.stop()

eventos = carregar(st.session_state["match_id"])
p = pegar_placar(eventos)

st.markdown(
    f"<h2 style='text-align: center'>{p['time_a']} {p['gols_a']} x {p['gols_b']} {p['time_b']}</h2>",
    unsafe_allow_html=True,
)
if p["pen_a"] + p["pen_b"] > 0:
    st.markdown(
        f"<p style='text-align: center'>Pênaltis: {p['pen_a']} x {p['pen_b']}</p>",
        unsafe_allow_html=True,
    )

aba_eventos, aba_jogador = st.tabs(["📋 Eventos principais", "👤 Perfil do jogador"])

with aba_eventos:
    for linha in eventos_principais(eventos):
        st.write(com_emoji(linha))

with aba_jogador:
    jogadores = sorted(eventos["player"].dropna().unique())
    escolhido = st.selectbox("Escolha um jogador", jogadores)
    perfil = perfil_jogador(eventos, escolhido)

    st.subheader(f"{perfil['nome']} ({perfil['time']})")
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Passes", perfil["passes"])
    col2.metric("Finalizações", perfil["finalizacoes"])
    col3.metric("Desarmes", perfil["desarmes"])
    col4.metric("Minutos jogados", perfil["minutos_jogados"])