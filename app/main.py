from typing import Literal

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from dados import buscar_partida
from resumo import resumir_partida
from jogador import perfil_jogador
from narracao import narrar_partida

app = FastAPI(title="Análise de Partidas de Futebol")


class PedidoResumo(BaseModel):
    match_id: int


class RespostaResumo(BaseModel):
    match_id: int
    resumo: str


class PedidoJogador(BaseModel):
    match_id: int
    nome: str


class RespostaJogador(BaseModel):
    nome: str
    time: str
    passes: int
    finalizacoes: int
    desarmes: int
    minutos_jogados: int


class PedidoNarracao(BaseModel):
    match_id: int
    estilo: Literal["formal", "humoristico", "tecnico"]


class RespostaNarracao(BaseModel):
    match_id: int
    estilo: str
    narracao: str


@app.post("/match_summary", response_model=RespostaResumo)
def match_summary(pedido: PedidoResumo):
    texto = resumir_partida(pedido.match_id)
    return {"match_id": pedido.match_id, "resumo": texto}

@app.post("/player_profile", response_model=RespostaJogador)
def player_profile(pedido: PedidoJogador):
    try:
        eventos = buscar_partida(pedido.match_id)
    except Exception:
        raise HTTPException(status_code=404, detail="Partida não encontrada")
    perfil = perfil_jogador(eventos, pedido.nome)
    if perfil is None:
        raise HTTPException(status_code=404, detail="Jogador não encontrado nessa partida")
    return perfil

@app.post("/narration", response_model=RespostaNarracao)
def narration(pedido: PedidoNarracao):
    texto = narrar_partida(pedido.match_id, pedido.estilo)
    return {"match_id": pedido.match_id, "estilo": pedido.estilo, "narracao": texto}