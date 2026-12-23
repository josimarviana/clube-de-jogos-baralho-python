"""ordenacao.py: arrumar a mão por inserção (aula 14) e merge sort e quicksort (aula 15)."""
from __future__ import annotations

from contrato import VALORES, Carta, Naipe

NAIPES = tuple(Naipe)


def chave_da_carta(carta: Carta) -> tuple[int, int]:
    """Aula 14. Ordem de arrumar a mão: por naipe (♣ ♥ ♠ ♦), e dentro dele do A ao K.
    Os coringas vão para o fim."""
    raise NotImplementedError("aula 14: escreva aqui")


def chave_por_valor(carta: Carta) -> tuple[int, int]:
    """Aula 14. A outra ordem de arrumar a mão: por valor (do A ao K), e dentro dele por
    naipe (♣ ♥ ♠ ♦). Os coringas vão para o fim."""
    raise NotImplementedError("aula 14: escreva aqui")


def ordenar_por_insercao(mao: list[Carta], repetidas: bool = False,
                         key=chave_da_carta) -> list[Carta]:
    """Aula 14. Devolve uma lista nova, arrumada por inserção (a mão não muda).

    key diz por que ordem arrumar, como no sorted. É estável: quem empata fica na ordem em
    que chegou. ValueError se uma carta aparece duas vezes e repetidas é False (um baralho só)."""
    raise NotImplementedError("aula 14: escreva aqui")


def merge_sort(lista: list, key=chave_da_carta) -> list:
    """Aula 15. Ordenação por intercalação: O(n log n) sempre, e estável. Devolve lista nova."""
    raise NotImplementedError("aula 15: escreva aqui")


def quick_sort(lista: list, key=chave_da_carta) -> list:
    """Aula 15. Quicksort com o pivô do meio: O(n log n) em média. Devolve lista nova."""
    raise NotImplementedError("aula 15: escreva aqui")
