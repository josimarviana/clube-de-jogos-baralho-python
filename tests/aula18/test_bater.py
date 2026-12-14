"""Aula 18. Backtracking: as formas de bater na Cacheta, e a Cacheta jogável."""
import pytest
from apoio import cs, partida_aleatoria

from baralho.cacheta import REGRAS, Cacheta
from baralho.jogos import bate, formas_de_bater


def test_mao_que_bate():
    mao = cs("4♥ 5♥ 6♥ 8♠ 8♦ 8♣ J♣ Q♣ K♣")
    assert bate(mao) and len(formas_de_bater(mao)) == 1


def test_duas_formas_de_bater():
    mao = cs("4♥ 5♥ 6♥ 7♥ 4♠ 4♦ 4♣ 8♣ 8♥ 8♦")
    formas = formas_de_bater(mao)
    assert len(formas) == 2
    for forma in formas:
        assert sorted(sum(map(list, forma), []), key=str) == sorted(mao, key=str)


def test_mao_que_nao_bate():
    mao = cs("4♥ 5♥ 7♥ 8♠ 8♦ 8♣ J♣ Q♣ K♣")
    assert not bate(mao) and formas_de_bater(mao) == []


@pytest.fixture(params=list(REGRAS))
def regras(request):
    return REGRAS[request.param]


def test_partidas_aleatorias(regras):
    for semente in range(2):
        partida_aleatoria(Cacheta(regras, semente), semente, limite=100)
