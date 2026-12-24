"""busca.py: busca binária na mão arrumada (aula 16); trincas e sequências da mão (aula 17)."""
from __future__ import annotations

from collections import Counter
from collections.abc import Iterable

from contrato import VALORES, Carta, Naipe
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


def contar_valores(mao: Iterable[Carta]) -> Counter:
    """Aula 17. Quantas cartas de cada valor a mão tem (sem os coringas), numa passada só: O(n)."""
    raise NotImplementedError("aula 17: escreva aqui")


def trincas_possiveis(mao: Iterable[Carta]) -> list[str]:
    """Aula 17. Os valores que têm três naipes diferentes na mão, na ordem do A ao K.

    A mesma carta duas vezes (há dois baralhos na mesa) conta uma vez só. Não usa os coringas."""
    raise NotImplementedError("aula 17: escreva aqui")


def sequencias_possiveis(mao: Iterable[Carta]) -> list[list[Carta]]:
    """Aula 17. As sequências de três ou mais cartas do mesmo naipe, cada uma do maior tamanho
    possível, naipe por naipe e em ordem (o ás vem antes do 2). Não usa os coringas."""
    raise NotImplementedError("aula 17: escreva aqui")
