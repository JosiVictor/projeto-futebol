from statsbombpy import sb


def buscar_partida(match_id):
    eventos = sb.events(match_id=match_id)
    return eventos


if __name__ == "__main__":
    eventos = buscar_partida(3869685)
    print(eventos.head())