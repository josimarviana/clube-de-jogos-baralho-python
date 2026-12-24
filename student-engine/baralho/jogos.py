"""jogos.py: trincas e sequências (aula 17) e bater com backtracking (aula 18)."""
from __future__ import annotations

from itertools import combinations

from contrato import VALORES, Carta
from .ordenacao import chave_da_carta


def eh_trinca(cartas: list[Carta]) -> bool:
    """Aula 17. Três ou quatro cartas do mesmo valor e de naipes diferentes.
    O coringa ("*") vale por qualquer carta, mas o jogo precisa de uma carta de verdade."""
    raise NotImplementedError("aula 17: escreva aqui")


def eh_sequencia(cartas: list[Carta]) -> bool:
    """Aula 17. Três ou mais cartas seguidas do mesmo naipe (o ás vem antes do 2: A-2-3).
    O coringa ("*") tapa um buraco ou estica a ponta."""
    raise NotImplementedError("aula 17: escreva aqui")


def eh_jogo(cartas: list[Carta]) -> bool:
    """Aula 17. Um jogo da Cacheta: trinca ou sequência."""
    raise NotImplementedError("aula 17: escreva aqui")


def formas_de_bater(mao: list[Carta], jogos: int = 3) -> list[tuple[tuple[Carta, ...], ...]]:
    """Aula 18. Todas as maneiras de dividir a mão inteira em `jogos` jogos de 3 ou mais cartas.

    Backtracking: pega a primeira carta que sobrou, tenta cada jogo que a contém e
    segue com o resto; se não fecha, volta e tenta o próximo. Formas iguais (com cartas
    repetidas de dois baralhos) aparecem uma vez só."""
    raise NotImplementedError("aula 18: escreva aqui")


def bate(mao: list[Carta], jogos: int = 3) -> bool:
    """Aula 18. A mão bate se existe pelo menos uma forma de bater (para na primeira)."""
    raise NotImplementedError("aula 18: escreva aqui")
