"""Aula 15. Merge sort, quick sort e a ordem por outra chave (key)."""
import random

import pytest
from apoio import cs

from baralho.cartas import novo_baralho
from baralho.ordenacao import merge_sort, ordenar_por_insercao, quick_sort


@pytest.mark.parametrize("semente", range(5))
def test_os_tres_dao_a_mesma_ordem(semente):
    cartas = novo_baralho(52, baralhos=2, coringas=2)
    random.Random(semente).shuffle(cartas)
    esperado = ordenar_por_insercao(cartas, repetidas=True)
    assert merge_sort(cartas) == esperado and quick_sort(cartas) == esperado


def test_ordenar_por_valor():
    def por_valor(carta):
        return "A23456789TJQK".index(carta.valor[-1] if carta.valor != "10" else "T")
    mao = cs("K♥ 2♣ 10♦ A♥")
    assert merge_sort(mao, key=por_valor) == cs("A♥ 2♣ 10♦ K♥")
    assert quick_sort(mao, key=por_valor) == cs("A♥ 2♣ 10♦ K♥")


@pytest.mark.parametrize("ordenar", [merge_sort, quick_sort])
def test_lista_de_1_e_vazia(ordenar):
    assert ordenar(cs("5♠")) == cs("5♠") and ordenar([]) == []


@pytest.mark.parametrize("ordenar", [merge_sort, quick_sort])
def test_key_errada(ordenar):
    with pytest.raises(TypeError):
        ordenar(cs("5♠ 2♣"), key="valor")
