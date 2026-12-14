from dados import buscar_partida
from eventos import eventos_principais
from resumo import cliente

ESTILOS = {
    "formal": "formal, técnico e objetivo, como um comunicado oficial",
    "humoristico": "descontraído, divertido e criativo, com bom humor",
    "tecnico": "técnico, com análise detalhada de cada evento, como um comentarista tático",
}


def narrar_partida(match_id, estilo):
    eventos = buscar_partida(match_id)
    texto_eventos = "\n".join(eventos_principais(eventos))

    pedido = (
        f"Escreva uma narração, em português, de uma partida de futebol, em estilo {ESTILOS[estilo]}. "
        "Escreva em texto corrido, com no máximo 3 parágrafos. "
        "Use o placar informado em cada gol e não faça contas por conta própria. "
        "Conte os fatos na ordem dos minutos. "
        "Se houver disputa de pênaltis, o time com mais gols nela venceu. "
        "Não invente nada e não cite outros times além dos que aparecem na lista. "
        "O tempo normal termina aos 90 minutos. Lances entre 91 e 120 minutos foram na prorrogação. "
        "Use só estas informações:\n" + texto_eventos
    )

    resposta = cliente.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[{"role": "user", "content": pedido}],
        temperature=0.3,
    )
    return resposta.choices[0].message.content


if __name__ == "__main__":
    print(narrar_partida(3869685, "humoristico"))