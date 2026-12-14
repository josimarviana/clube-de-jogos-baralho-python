"""Aula 22. A árvore binária de busca: guardar as cartas em ordem."""
import pytest
from apoio import c, cs

from baralho.arvore import ArvoreDeBusca


def test_inserir_em_ordem():
    a = ArvoreDeBusca()
    for carta in cs("7♥ 2♣ K♦ A♥ 9♠"):
        a.inserir(carta)
    assert len(a) == 5 and c("K♦") in a and c("8♠") not in a
    assert a.em_ordem() == cs("2♣ A♥ 7♥ 9♠ K♦")
    assert a.altura() == 3


def test_inserir_ja_ordenado_vira_uma_fila():
    a = ArvoreDeBusca()
    for carta in cs("A♣ 2♣ 3♣ 4♣"):
        a.inserir(carta)
    assert a.altura() == 4


def test_arvore_vazia():
    a = ArvoreDeBusca()
    assert len(a) == 0 and a.altura() == 0 and a.em_ordem() == [] and c("A♣") not in a


def test_carta_repetida():
    a = ArvoreDeBusca()
    a.inserir(c("7♥"))
    with pytest.raises(ValueError):
        a.inserir(c("7♥"))
