from dados import buscar_partida


def eventos_principais(eventos):
    lista = []

    times = eventos["team"].unique()
    contagem = {times[0]: 0, times[1]: 0}

    gols = eventos[(eventos["type"] == "Shot") & (eventos["shot_outcome"] == "Goal") & (eventos["period"] <= 4)]
    for _, e in gols.iterrows():
        contagem[e["team"]] += 1
        placar = f"{times[0]} {contagem[times[0]]} x {contagem[times[1]]} {times[1]}"
        lista.append((e["minute"], f"Gol de {e['player']} ({e['team']}), placar: {placar}"))

    assistencias = eventos[eventos["pass_goal_assist"] == True]
    for _, e in assistencias.iterrows():
        lista.append((e["minute"], f"Assistência de {e['player']} ({e['team']})"))

    for coluna in ["foul_committed_card", "bad_behaviour_card"]:
        cartoes = eventos[eventos[coluna].notna()]
        for _, e in cartoes.iterrows():
            lista.append((e["minute"], f"{e[coluna]} para {e['player']} ({e['team']})"))

    lista.sort()
    frases = [f"{minuto}' - {texto}" for minuto, texto in lista]

    penaltis = eventos[(eventos["type"] == "Shot") & (eventos["shot_outcome"] == "Goal") & (eventos["period"] == 5)]
    for _, e in penaltis.iterrows():
        frases.append(f"Disputa de pênaltis - gol de {e['player']} ({e['team']})")

    return frases


if __name__ == "__main__":
    eventos = buscar_partida(3869685)
    for linha in eventos_principais(eventos):
        print(linha)