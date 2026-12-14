"""Aula 14. Arrumar a mão com a ordenação por inserção."""
import pytest
from apoio import cs

from baralho.ordenacao import chave_da_carta, ordenar_por_insercao


def test_mao_desordenada():
    mao = cs("K♥ 2♣ 10♦ A♥ 7♣")
    assert ordenar_por_insercao(mao) == cs("2♣ 7♣ A♥ K♥ 10♦")
    assert mao == cs("K♥ 2♣ 10♦ A♥ 7♣")       # a mão original não muda


def test_ja_ordenada():
    mao = cs("A♣ 2♣ 3♥ Q♠ K♦")
    assert ordenar_por_insercao(mao) == mao


def test_coringa_vai_para_o_fim():
    assert ordenar_por_insercao(cs("* 5♠ A♣")) == cs("A♣ 5♠ *")


def test_carta_repetida():
    with pytest.raises(ValueError):
        ordenar_por_insercao(cs("7♥ 2♣ 7♥"))
    assert ordenar_por_insercao(cs("7♥ 2♣ 7♥"), repetidas=True) == cs("2♣ 7♥ 7♥")


def test_chave_da_carta():
    assert sorted(cs("A♦ A♠ A♥ A♣"), key=chave_da_carta) == cs("A♣ A♥ A♠ A♦")
