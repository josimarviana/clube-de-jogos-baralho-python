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


def juntar(esquerda: list, direita: list, key=chave_da_carta) -> list:
    """Aula 15. Junta duas listas que já estão em ordem numa lista nova, também em ordem.

    Só olha a primeira de cada lista que ainda não saiu: no máximo n - 1 comparações. No
    empate, sai a da esquerda, e por isso o merge_sort é estável."""
    raise NotImplementedError("aula 15: escreva aqui")


def merge_sort(lista: list, key=chave_da_carta) -> list:
    """Aula 15. Divide ao meio, ordena cada metade e junta: O(n log n) sempre, e estável.
    Devolve uma lista nova (a recebida não muda)."""
    raise NotImplementedError("aula 15: escreva aqui")


def quick_sort(lista: list, key=chave_da_carta) -> list:
    """Aula 15. Separa em menores, iguais e maiores que o pivô, o item do meio da lista, e
    ordena os dois lados: O(n log n) em média, O(n²) no pior caso. Devolve uma lista nova."""
    raise NotImplementedError("aula 15: escreva aqui")
