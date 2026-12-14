"""Aula 21. Memoização e a Escopa jogável."""
import random

import pytest
from apoio import c, cs, partida_aleatoria
from contrato import Jogada, JogadaIlegal

from baralho.cartas import novo_baralho
from baralho.escopa import REGRAS, Escopa, subconjuntos_que_somam, subconjuntos_que_somam_memo


@pytest.mark.parametrize("semente", range(5))
def test_mesmo_resultado_com_e_sem_memo(semente):
    cartas = novo_baralho(40)
    random.Random(semente).shuffle(cartas)
    mesa = cartas[:12]
    assert sorted(map(sorted_, subconjuntos_que_somam(mesa, 15))) == \
        sorted(map(sorted_, subconjuntos_que_somam_memo(mesa, 15)))


def sorted_(grupo):
    return tuple(sorted(map(str, grupo)))


@pytest.fixture(params=list(REGRAS))
def regras(request):
    return REGRAS[request.param]


def preparar(regras):
    m = Escopa(regras, 0)
    m.mesa = cs("K♣")
    m.maos[0] = cs("5♦ 2♥ A♠")
    return m


def test_escopa(regras):
    m = preparar(regras)
    m.jogar(Jogada(0, "jogar", tuple(cs("5♦ K♣"))))
    assert m.mesa == [] and m.escopas[0] == 1 and c("K♣") in m.capturadas[0]


def test_jogar_sem_capturar(regras):
    m = preparar(regras)
    m.jogar(Jogada(0, "jogar", tuple(cs("2♥"))))
    assert m.mesa == cs("K♣ 2♥") and m.vez() == 1


def test_captura_que_nao_soma_15(regras):
    m = preparar(regras)
    with pytest.raises(JogadaIlegal):
        m.jogar(Jogada(0, "jogar", tuple(cs("2♥ K♣"))))


@pytest.mark.parametrize("jogadores", [2, 4])
def test_partidas_aleatorias(regras, jogadores):
    for semente in range(2):
        partida_aleatoria(Escopa(regras, semente, jogadores=jogadores), semente, limite=150)
