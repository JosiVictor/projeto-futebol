import truststore
truststore.inject_into_ssl()

import os
from dotenv import load_dotenv
from groq import Groq
from dados import buscar_partida
from eventos import eventos_principais

load_dotenv()
cliente = Groq(api_key=os.getenv("GROQ_API_KEY"))


def resumir_partida(match_id):
    eventos = buscar_partida(match_id)
    lista = eventos_principais(eventos)
    texto_eventos = "\n".join(lista)

    pedido = (
        "Escreva um resumo curto e amigável, em português, de uma partida de futebol. "
        "Escreva em um ou dois parágrafos, sem listas e sem tópicos, com no máximo 6 frases. "
        "Diga quem venceu e o placar, e destaque só os gols e as assistências. "
        "Não precisa citar todos os cartões. "
        "Se houver disputa de pênaltis, o time com mais gols nela venceu. "
        "Conte os fatos na ordem dos minutos. "
        "Não invente nada e não cite outros times além dos que aparecem na lista. "
        "Use o placar informado em cada gol e não faça contas por conta própria. "
        "O tempo normal termina aos 90 minutos. Lances entre 91 e 120 minutos foram na prorrogação. "
        "Use só estas informações:\n" + texto_eventos
    )
    resposta = cliente.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[{"role": "user", "content": pedido}],
        temperature=0,
    )
    
    return resposta.choices[0].message.content


if __name__ == "__main__":
    print(resumir_partida(3869685))