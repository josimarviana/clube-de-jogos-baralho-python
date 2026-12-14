"""cartas.py: pontos, baralho e a soma do 21 (aulas 01 a 05)."""
from __future__ import annotations

import random

from contrato import VALORES, Carta, Naipe

FIGURAS = ("J", "Q", "K")
SEM_8_9_10 = tuple(v for v in VALORES if v not in ("8", "9", "10"))


def valor_da_carta(valor: str) -> int:
    """Aula 02. Pontos de um valor: A vale 1, 2 a 10 pelo número, J, Q e K valem 10.

    ValueError se o valor não está em VALORES.
    """
    raise NotImplementedError("aula 02: escreva aqui")


def pontos(mao: list[str]) -> int:
    """Aula 01. Soma os pontos de uma mão escrita como texto ("7♥", "10♠", "K♣").

    ValueError se alguma carta está malformada.
    """
    raise NotImplementedError("aula 01: escreva aqui")


def novo_baralho(cartas_por_baralho: int = 52, baralhos: int = 1, coringas: int = 0) -> list[Carta]:
    """Aula 03. Lista com as cartas em ordem: naipe por naipe, do A ao K, e os coringas no fim.

    cartas_por_baralho é 52 ou 40 (sem 8, 9 e 10). ValueError para outro número.
    """
    raise NotImplementedError("aula 03: escreva aqui")


class BaralhoVazio(IndexError):
    """Comprar de um baralho sem cartas."""


class Baralho:
    """Aula 04. Um baralho como lista: o topo é o fim da lista.

    Com semente, embaralha com random.Random(semente): a mesma semente dá a mesma ordem.
    Sem semente (None), fica na ordem de novo_baralho.
    """

    def __init__(self, semente: int | None = None, cartas_por_baralho: int = 52,
                 baralhos: int = 1, coringas: int = 0) -> None:
        raise NotImplementedError("aula 04: escreva aqui")

    def comprar(self) -> Carta:
        raise NotImplementedError("aula 04: escreva aqui")

    def __len__(self) -> int:
        raise NotImplementedError("aula 04: escreva aqui")


def soma_21(mao: list[Carta]) -> int:
    """Aula 05. Pontos da mão no 21: figuras valem 10, ás vale 11 se não estourar, senão 1."""
    raise NotImplementedError("aula 05: escreva aqui")


def soma_21_contando(mao: list[Carta]) -> tuple[int, int]:
    """Aula 05. Devolve (pontos, operações): uma operação por carta olhada. O(n)."""
    raise NotImplementedError("aula 05: escreva aqui")
