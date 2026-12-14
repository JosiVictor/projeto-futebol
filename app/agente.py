import truststore
truststore.inject_into_ssl()

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_core.tools import tool
from langchain_groq import ChatGroq

from dados import buscar_partida
from jogador import perfil_jogador

load_dotenv()

estado = {}


@tool
def consultar_eventos(tipo_evento: str, jogador: str = "") -> str:
    """Lista eventos da partida de um tipo, por exemplo Pass, Shot, Foul Committed, Substitution, Interception."""
    eventos = estado["eventos"]
    achados = eventos[eventos["type"] == tipo_evento]
    if jogador != "":
        achados = achados[achados["player"].fillna("").str.contains(jogador, case=False)]
    if len(achados) == 0:
        return "Nenhum evento encontrado."

    linhas = []
    for _, e in achados.head(20).iterrows():
        linhas.append(f"{e['minute']}' - {e['player']} ({e['team']})")
    return f"Total: {len(achados)} eventos. Primeiros:\n" + "\n".join(linhas)


@tool
def ranking_jogadores(tipo_evento: str, parte: int = 0) -> str:
    """Mostra os 5 jogadores com mais eventos de um tipo, por exemplo Pass, Shot, Duel, Foul Committed. O campo parte vale 0 para o jogo todo, 1 para o primeiro tempo e 2 para o segundo tempo."""
    eventos = estado["eventos"]
    achados = eventos[(eventos["type"] == tipo_evento) & (eventos["period"] <= 4)]
    if parte != 0:
        achados = achados[achados["period"] == parte]
    if len(achados) == 0:
        return "Nenhum evento encontrado."

    linhas = []
    for nome, qtd in achados["player"].value_counts().head(5).items():
        linhas.append(f"{nome}: {qtd}")
    return "\n".join(linhas)


@tool
def comparar_jogadores(jogador1: str, jogador2: str) -> str:
    """Compara dois jogadores da partida (passes, finalizações, desarmes e minutos jogados)."""
    eventos = estado["eventos"]
    a = perfil_jogador(eventos, jogador1)
    b = perfil_jogador(eventos, jogador2)
    if a is None or b is None:
        return "Não encontrei um dos jogadores nessa partida."
    return f"{a}\n{b}"


def criar_agente(match_id):
    estado["eventos"] = buscar_partida(match_id)
    modelo = ChatGroq(model="openai/gpt-oss-120b", temperature=0)
    return create_agent(
        model=modelo,
        tools=[consultar_eventos, ranking_jogadores, comparar_jogadores],
        system_prompt=(
            "Você responde perguntas sobre uma partida de futebol, em português. "
            "Use sempre as ferramentas para buscar os dados e nunca invente números. "
            "Os tipos de evento ficam em inglês (Pass, Shot, Duel, Foul Committed...)."
        ),
    )


def perguntar(agente, pergunta):
    resultado = agente.invoke({"messages": [{"role": "user", "content": pergunta}]})
    return resultado["messages"][-1].content


if __name__ == "__main__":
    agente = criar_agente(3869685)
    print(perguntar(agente, "Quem deu mais passes na partida?"))
    print(perguntar(agente, "Qual jogador teve mais finalizações no primeiro tempo?"))