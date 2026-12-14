"""Aula 28. A árvore de decisão da IA e o Truco jogável."""
import pytest
from apoio import cs, partida_aleatoria
from contrato import Jogada

from baralho.truco import REGRAS, JogadorDoTruco, Truco


@pytest.fixture(params=list(REGRAS))
def regras(request):
    return REGRAS[request.param]


def com_mao(regras, mao_texto):
    t = Truco(regras, 0)
    j = t.vez()
    t.maos[j] = cs(mao_texto)
    if t.vira:
        t.vira = cs("K♥")          # a manilha vira o A, e o zap é o A♣
    return t, j


def test_a_ia_pede_com_o_zap():
    t, j = com_mao(REGRAS["padrao"], "4♣ 5♥ 6♦")
    assert JogadorDoTruco(REGRAS["padrao"]).escolher(t.visao(j), t.jogadas_legais()) == Jogada(j, "trucar")
    t, j = com_mao(REGRAS["paulista"], "A♣ 5♥ 6♦")
    assert JogadorDoTruco(REGRAS["paulista"]).escolher(t.visao(j), t.jogadas_legais()) == Jogada(j, "trucar")


def test_a_ia_corre_sem_manilha(regras):
    t = Truco(regras, 0)
    t.jogar(Jogada(t.vez(), "trucar"))
    j = t.vez()
    t.maos[j] = cs("4♥ 5♥ 6♠")
    if t.vira:
        t.vira = cs("K♥")
    assert JogadorDoTruco(regras).escolher(t.visao(j), t.jogadas_legais()) == Jogada(j, "correr")


def test_sem_pedido_joga_a_mais_forte():
    t, j = com_mao(REGRAS["padrao"], "4♥ 3♠ 6♦")
    assert JogadorDoTruco(REGRAS["padrao"]).escolher(t.visao(j), t.jogadas_legais()) == Jogada(j, "jogar", tuple(cs("3♠")))


def test_partidas_aleatorias(regras):
    for semente in range(5):
        fim = partida_aleatoria(Truco(regras, semente), semente)
        s = fim.situacao()
        if s.terminou:
            assert max(s.placar.values()) >= regras.meta


def test_quatro_ias_terminam(regras):
    t = Truco(regras, 3)
    ia = JogadorDoTruco(regras)
    for _ in range(2000):
        if t.situacao().terminou:
            break
        t.jogar(ia.escolher(t.visao(t.vez()), t.jogadas_legais()))
    assert t.situacao().terminou
