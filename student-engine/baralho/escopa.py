"""escopa.py: recursão (aula 19), subconjuntos que somam 15 (aula 20)
e memoização com a Escopa jogável (aula 21)."""
from __future__ import annotations

import random
from dataclasses import dataclass
from functools import lru_cache

from contrato import Carta, Jogada, Naipe, Regras, Situacao, Visao
from .cartas import novo_baralho
from .motor_base import MotorBase

VALOR_NA_ESCOPA = {"A": 1, "2": 2, "3": 3, "4": 4, "5": 5, "6": 6, "7": 7, "Q": 8, "J": 9, "K": 10}


@dataclass(frozen=True)
class RegrasEscopa(Regras):
    nome: str = "Escopa"
    jogadores_min: int = 2
    jogadores_max: int = 4
    cartas_por_baralho: int = 40
    soma: int = 15
    meta: int = 15


REGRAS = {
    "padrao": RegrasEscopa(),
    "a-21": RegrasEscopa(meta=21),
}


def valor_na_escopa(carta: Carta) -> int:
    """Aula 19. A = 1, 2 a 7 pelo número, Q = 8, J = 9, K = 10. ValueError fora do baralho de 40."""
    raise NotImplementedError("aula 19: escreva aqui")


def soma_na_escopa(cartas: list[Carta]) -> int:
    """Aula 19. A soma dos valores na escopa: a primeira carta mais a soma do resto.
    A lista vazia soma 0. Não muda a lista recebida."""
    raise NotImplementedError("aula 19: escreva aqui")


def contar_combinacoes(mesa: list[Carta]) -> int:
    """Aula 19. Quantos grupos não vazios dá para formar com as cartas da mesa (2^n − 1),
    contados por recursão: cada carta entra ou não entra. Uma chamada por carta:
    a resposta para as 40 sai na hora."""
    raise NotImplementedError("aula 19: escreva aqui")


def subconjuntos_que_somam(cartas: list[Carta], alvo: int) -> list[tuple[Carta, ...]]:
    """Aula 20. Todos os grupos não vazios de cartas cuja soma (valor na escopa) é o alvo.
    Recursão: com a primeira carta (o alvo diminui) ou sem ela. Quando o alvo passa, desiste:
    as 40 cartas saem em até 2 s. Não muda a lista recebida."""
    raise NotImplementedError("aula 20: escreva aqui")


def capturas(carta: Carta, mesa: list[Carta], soma: int = 15) -> list[tuple[Carta, ...]]:
    """Aula 20. As cartas da mesa que a carta da mão leva: grupos que, com ela, somam `soma`."""
    raise NotImplementedError("aula 20: escreva aqui")


def subconjuntos_que_somam_memo(cartas: list[Carta], alvo: int) -> list[tuple[Carta, ...]]:
    """Aula 21. Os mesmos grupos da aula 20, com um caderno: cada pergunta (posição, falta)
    é calculada uma vez só. O caderno vale para uma mesa: outra chamada começa outro.
    Não muda a lista recebida."""
    raise NotImplementedError("aula 21: escreva aqui")


class Escopa(MotorBase):
    """Aula 21. Jogada: "jogar" com a carta da mão e, se capturar, as cartas da mesa.

    Só a carta da mão: ela fica na mesa. Com cartas da mesa: a soma tem de dar 15.
    Levar a mesa inteira é escopa (menos na última jogada da rodada).
    No fim da rodada: 1 ponto por escopa, 1 para mais cartas, 1 para mais ouros e 1 para o 7♦.
    O que sobra na mesa é de quem capturou por último.

    Os testes olham e montam estes atributos: mesa e monte (listas de cartas), maos e
    capturadas (uma lista por jogador), escopas e placar (um número por jogador) e ultimo_a_capturar.
    """

    def __init__(self, regras: RegrasEscopa = REGRAS["padrao"], semente: int = 0,
                 jogadores: int = 2) -> None:
        raise NotImplementedError("aula 21: escreva aqui")

    def jogadores(self):
        raise NotImplementedError("aula 21: escreva aqui")

    def vez(self):
        raise NotImplementedError("aula 21: escreva aqui")

    def visao(self, jogador):
        raise NotImplementedError("aula 21: escreva aqui")

    def jogadas_legais(self):
        raise NotImplementedError("aula 21: escreva aqui")

    def motivo(self, jogada):
        raise NotImplementedError("aula 21: escreva aqui")

    def aplicar(self, jogada):
        raise NotImplementedError("aula 21: escreva aqui")

    def pontos_da_rodada(self) -> list[int]:
        """Escopas + mais cartas + mais ouros + 7♦ de cada jogador (empate no "mais" não pontua)."""
        raise NotImplementedError("aula 21: escreva aqui")

    def situacao(self):
        raise NotImplementedError("aula 21: escreva aqui")

    def baralho_completo(self):
        raise NotImplementedError("aula 21: escreva aqui")

    def cartas_em_jogo(self):
        raise NotImplementedError("aula 21: escreva aqui")

    def escondidas(self, jogador):
        raise NotImplementedError("aula 21: escreva aqui")
