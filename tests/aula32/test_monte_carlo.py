"""Aula 32. Monte Carlo: a chance de vencer, e o Pôquer jogável."""
import random

import pytest
from apoio import partida_aleatoria
from contrato import Jogada

from baralho.poquer import REGRAS, Poquer, chance_de_vencer


@pytest.fixture(params=list(REGRAS))
def regras(request):
    return REGRAS[request.param]


def test_estimativa_estavel_com_semente(regras):
    m = Poquer(regras, 1, jogadores=3)
    a = chance_de_vencer(m, 0, random.Random(5), 100)
    b = chance_de_vencer(m, 0, random.Random(5), 100)
    assert a == b and 0 <= a <= 1


def test_so_um_adversario(regras):
    m = Poquer(regras, 2, jogadores=2)
    chance = chance_de_vencer(m, 0, random.Random(9), 300)
    assert 0.1 < chance < 0.9


def test_amostra_que_ve_carta_fechada(regras):
    m = Poquer(regras, 3, jogadores=3)
    rng = random.Random(0)
    outras = set()
    for _ in range(20):
        a = m.amostrar(0, rng)
        assert a.visao(0) == m.visao(0)                 # o que o jogador 0 vê não muda
        outras.add(tuple(a.maos[1]))
    assert len(outras) > 1                              # as cartas fechadas dos outros mudam


def test_correr_entrega_o_pote(regras):
    m = Poquer(regras, 4, jogadores=2)
    soma = sum(m.fichas) + sum(m.investido)
    m.jogar(Jogada(m.vez(), "correr"))
    assert sum(m.fichas) + sum(m.investido) == soma == 2 * regras.fichas


@pytest.mark.parametrize("jogadores", [2, 5])
def test_partidas_aleatorias(regras, jogadores):
    for semente in range(3):
        fim = partida_aleatoria(Poquer(regras, semente, jogadores=jogadores), semente, limite=200)
        v = fim.visao(0)
        assert sum(v.placar.values()) + v.extras["pote"] == jogadores * regras.fichas
