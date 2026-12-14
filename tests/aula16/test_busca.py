"""Aula 16. Busca binária e contar valores com dicionário."""
import pytest
from apoio import c, cs

from baralho.busca import busca_binaria, contar_valores, trincas_possiveis
from baralho.cartas import novo_baralho
from baralho.ordenacao import merge_sort

@pytest.fixture
def ordenado():
    return merge_sort(novo_baralho())


def test_achar_a_carta(ordenado):
    assert busca_binaria(ordenado, c("7♥")) == ordenado.index(c("7♥"))


def test_primeira_e_ultima(ordenado):
    assert busca_binaria(ordenado, ordenado[0]) == 0
    assert busca_binaria(ordenado, ordenado[-1]) == 51


def test_carta_ausente():
    with pytest.raises(ValueError):
        busca_binaria(merge_sort(cs("2♣ 5♥ 9♠")), c("7♥"))
    with pytest.raises(ValueError):
        busca_binaria([], c("7♥"))


def test_contar_valores():
    mao = cs("7♥ 7♠ 7♣ K♦ K♣ *")
    assert contar_valores(mao) == {"7": 3, "K": 2}
    assert trincas_possiveis(mao) == ["7"]
