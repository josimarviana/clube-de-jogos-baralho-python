"""cacheta.py: a Cacheta jogável (aula 18).

Na vez, compra do monte ou do lixo e depois descarta uma carta. Bate quem, ao
descartar, fica com a mão inteira em três jogos (trincas ou sequências).
Se o monte acaba, a partida termina empatada.
"""
from __future__ import annotations

import random
from dataclasses import dataclass

from contrato import Jogada, Regras, Situacao, Visao
from .cartas import novo_baralho
from .jogos import bate
from .motor_base import MotorBase


@dataclass(frozen=True)
class RegrasCacheta(Regras):
    nome: str = "Cacheta"
    jogadores_min: int = 2
    jogadores_max: int = 6
    baralhos: int = 2
    cartas_na_mao: int = 9          # 9: três jogos de três; 10: dois de três e um de quatro


REGRAS = {
    "padrao": RegrasCacheta(),
    "dez-cartas": RegrasCacheta(cartas_na_mao=10),
    "com-coringas": RegrasCacheta(coringas=2),
}


class Cacheta(MotorBase):
    """Aula 18. Jogadas: "comprar monte", "comprar lixo", "descartar X" e "bater X"
    (bater é descartar X e mostrar a mão que sobrou em três jogos)."""

    def __init__(self, regras: RegrasCacheta = REGRAS["padrao"], semente: int = 0,
                 jogadores: int = 2) -> None:
        raise NotImplementedError("aula 18: escreva aqui")

    def jogadores(self):
        raise NotImplementedError("aula 18: escreva aqui")

    def vez(self):
        raise NotImplementedError("aula 18: escreva aqui")

    def visao(self, jogador):
        raise NotImplementedError("aula 18: escreva aqui")

    def jogadas_legais(self):
        raise NotImplementedError("aula 18: escreva aqui")

    def aplicar(self, jogada):
        raise NotImplementedError("aula 18: escreva aqui")

    def situacao(self):
        raise NotImplementedError("aula 18: escreva aqui")

    def cartas_em_jogo(self):
        raise NotImplementedError("aula 18: escreva aqui")

    def escondidas(self, jogador):
        raise NotImplementedError("aula 18: escreva aqui")
