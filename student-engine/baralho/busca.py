"""busca.py: busca binária na mão arrumada (aula 16) e o Counter das trincas (aula 17)."""
from __future__ import annotations

from collections import Counter

from contrato import VALORES, Carta
from .ordenacao import chave_da_carta


def busca_binaria(ordenadas: list, item, key=chave_da_carta) -> int:
    """Aula 16. A posição do item numa lista que já está em ordem por key: O(log n).

    Compara as chaves, e para na primeira igual que encontrar. ValueError se não há nenhuma."""
    raise NotImplementedError("aula 16: escreva aqui")


def primeira_posicao(ordenadas: list, item, key=chave_da_carta) -> int:
    """Aula 16. Quantos itens da lista vêm antes deste, isto é, têm a chave menor: O(log n).

    É a posição do primeiro dos empatados. Se o item não está na lista, é a posição em que
    ele entraria sem desarrumar nada (pode ser o fim, len(ordenadas))."""
    raise NotImplementedError("aula 16: escreva aqui")


def contar_valores(mao: list[Carta]) -> Counter:
    """Aula 17. Quantas cartas de cada valor a mão tem (sem os coringas)."""
    raise NotImplementedError("aula 17: escreva aqui")


def trincas_possiveis(mao: list[Carta]) -> list[str]:
    """Aula 17. Os valores que aparecem três vezes ou mais, na ordem do A ao K."""
    raise NotImplementedError("aula 17: escreva aqui")
