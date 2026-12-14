from dados import buscar_partida


def minutos_jogados(eventos, jogador):
    inicio = 0
    fim = eventos["minute"].max()

    trocas = eventos[eventos["type"] == "Substitution"]
    saiu = trocas[trocas["player"] == jogador]
    entrou = trocas[trocas["substitution_replacement"] == jogador]

    if len(entrou) > 0:
        inicio = entrou.iloc[0]["minute"]
    if len(saiu) > 0:
        fim = saiu.iloc[0]["minute"]

    return int(fim - inicio)


def perfil_jogador(eventos, nome):
    jogadores = eventos["player"].dropna().unique()
    achados = [j for j in jogadores if nome.lower() in j.lower()]
    if len(achados) == 0:
        return None

    jogador = achados[0]
    dele = eventos[eventos["player"] == jogador]

    passes = len(dele[dele["type"] == "Pass"])
    finalizacoes = len(dele[(dele["type"] == "Shot") & (dele["period"] <= 4)])
    desarmes = len(dele[(dele["type"] == "Duel") & (dele["duel_type"] == "Tackle")])

    return {
        "nome": jogador,
        "time": dele["team"].iloc[0],
        "passes": passes,
        "finalizacoes": finalizacoes,
        "desarmes": desarmes,
        "minutos_jogados": minutos_jogados(eventos, jogador),
    }


if __name__ == "__main__":
    eventos = buscar_partida(3869685)
    print(perfil_jogador(eventos, "Messi"))