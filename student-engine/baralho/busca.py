"""busca.py: busca binária na mão arrumada e o Counter das trincas (aula 16)."""
from __future__ import annotations

from collections import Counter

from contrato import Carta
from .ordenacao import chave_da_carta


def busca_binaria(ordenadas: list[Carta], carta: Carta, key=chave_da_carta) -> int:
    """Aula 16. Posição da carta numa lista já ordenada por key. O(log n).

    ValueError se a carta não está na lista."""
    raise NotImplementedError("aula 16: escreva aqui")


def contar_valores(mao: list[Carta]) -> Counter:
    """Aula 16. Quantas cartas de cada valor a mão tem (sem os coringas)."""
    raise NotImplementedError("aula 16: escreva aqui")


def trincas_possiveis(mao: list[Carta]) -> list[str]:
    """Aula 16. Os valores que aparecem três vezes ou mais, na ordem do A ao K."""
    raise NotImplementedError("aula 16: escreva aqui")
