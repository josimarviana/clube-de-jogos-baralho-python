"""burro.py: o Burro jogável (aula 13).

Quem sai joga uma carta e os outros seguem o naipe. Quem não tem o naipe compra
(até ter, ou uma só, conforme a regra); sem monte, passa. A maior do naipe leva a
vaza e sai na próxima. Quem fica sem cartas sai da roda; o último com cartas é o burro.
A vez gira numa RodaDupla (roda.py) com quem ainda tem cartas, na ordem da mesa.
"""
from __future__ import annotations

import random
from dataclasses import dataclass

from contrato import Carta, Jogada, Regras, Situacao, Visao
from .cartas import novo_baralho
from .motor_base import MotorBase
from .roda import RodaDupla

ORDEM_BURRO = ("2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K", "A")


@dataclass(frozen=True)
class RegrasBurro(Regras):
    nome: str = "Burro"
    jogadores_min: int = 3
    jogadores_max: int = 6
    cartas_iniciais: int = 5
    sem_naipe: str = "compra_ate_ter"     # ou "compra_uma"


REGRAS = {
    "padrao": RegrasBurro(),
    "compra-uma": RegrasBurro(sem_naipe="compra_uma"),
}


def forca_no_burro(carta: Carta) -> int:
    """Dentro do naipe, o ás é a maior e o 2 a menor."""
    raise NotImplementedError("aula 13: escreva aqui")


class Burro(MotorBase):
    """Aula 13. Jogadas: "jogar X", "comprar" e "passar"."""

    def __init__(self, regras: RegrasBurro = REGRAS["padrao"], semente: int = 0,
                 jogadores: int = 4) -> None:
        raise NotImplementedError("aula 13: escreva aqui")

    def jogadores(self):
        raise NotImplementedError("aula 13: escreva aqui")

    def vez(self):
        raise NotImplementedError("aula 13: escreva aqui")

    def visao(self, jogador):
        raise NotImplementedError("aula 13: escreva aqui")

    def jogadas_legais(self):
        raise NotImplementedError("aula 13: escreva aqui")

    def aplicar(self, jogada):
        raise NotImplementedError("aula 13: escreva aqui")

    def situacao(self):
        raise NotImplementedError("aula 13: escreva aqui")

    def burro(self) -> int | None:
        """O jogador que ficou com cartas, no fim; None se ninguém ficou."""
        raise NotImplementedError("aula 13: escreva aqui")

    def cartas_em_jogo(self):
        raise NotImplementedError("aula 13: escreva aqui")

    def escondidas(self, jogador):
        raise NotImplementedError("aula 13: escreva aqui")
