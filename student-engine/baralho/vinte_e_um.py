"""vinte_e_um.py: o 21 jogável, com o sapato numa deque (aula 06).

Um jogador (0) contra a banca. Na vitória da banca, vencedores é ("banca",).
"""
from __future__ import annotations

import random
from collections import deque
from dataclasses import dataclass

from contrato import Jogada, Regras, Situacao, Visao
from .cartas import novo_baralho, soma_21
from .motor_base import MotorBase


@dataclass(frozen=True)
class RegrasVinteEUm(Regras):
    nome: str = "21"
    jogadores_min: int = 1
    jogadores_max: int = 1
    banca_para_em: int = 17
    paga_vinte_e_um: tuple[int, int] = (3, 2)


REGRAS = {
    "padrao": RegrasVinteEUm(),
    "sapato": RegrasVinteEUm(baralhos=6),
}


class VinteEUm(MotorBase):
    """Aula 06. Jogadas: "pedir" e "parar". A banca joga sozinha quando o jogador para."""

    def __init__(self, regras: RegrasVinteEUm = REGRAS["padrao"], semente: int = 0) -> None:
        raise NotImplementedError("aula 06: escreva aqui")

    def jogadores(self):
        raise NotImplementedError("aula 06: escreva aqui")

    def vez(self):
        raise NotImplementedError("aula 06: escreva aqui")

    def visao(self, jogador):
        raise NotImplementedError("aula 06: escreva aqui")

    def jogadas_legais(self):
        raise NotImplementedError("aula 06: escreva aqui")

    def aplicar(self, jogada):
        raise NotImplementedError("aula 06: escreva aqui")

    def situacao(self):
        raise NotImplementedError("aula 06: escreva aqui")

    def pagamento(self, aposta: int) -> int:
        """Quanto o jogador ganha (ou perde, negativo) com a aposta, no fim da partida."""
        raise NotImplementedError("aula 06: escreva aqui")

    def cartas_em_jogo(self):
        raise NotImplementedError("aula 06: escreva aqui")

    def escondidas(self, jogador):
        raise NotImplementedError("aula 06: escreva aqui")
