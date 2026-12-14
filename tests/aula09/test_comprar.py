"""Aula 09. O monte como fila: comprar e a volta do descarte."""
import pytest
from apoio import c, cs

from baralho.paciencia import REGRAS, MesaDaPaciencia, MovimentoInvalido


@pytest.fixture(params=list(REGRAS))
def regras(request):
    return REGRAS[request.param]


def test_compra(regras):
    mesa = MesaDaPaciencia.de_texto("monte: 3♥ 4♥ 5♥ 6♥\ndescarte: 7♠", regras)
    mesa.comprar()
    assert mesa.descarte == cs("7♠ 3♥ 4♥ 5♥")[: 1 + regras.compra]
    assert len(mesa.monte) == 4 - regras.compra


def test_compra_quando_sobram_menos_cartas(regras):
    mesa = MesaDaPaciencia.de_texto("monte: 3♥", regras)
    mesa.comprar()
    assert mesa.descarte == cs("3♥") and not mesa.monte


def test_monte_vazio_volta(regras):
    mesa = MesaDaPaciencia.de_texto("monte:\ndescarte: 9♠ 10♠ J♠", regras)
    mesa.comprar()
    assert list(mesa.monte) == cs("9♠ 10♠ J♠") and mesa.descarte == [] and mesa.passagem == 2
    mesa.comprar()
    assert mesa.descarte[0] == c("9♠")


def test_comprar_sem_monte_nem_descarte(regras):
    mesa = MesaDaPaciencia.de_texto("monte:", regras)
    assert not mesa.pode_comprar()
    with pytest.raises(MovimentoInvalido):
        mesa.comprar()


def test_voltas_que_acabam():
    regras = REGRAS["tres-voltas"]
    mesa = MesaDaPaciencia.de_texto("descarte: 9♠", regras)
    for _ in range(regras.voltas - 1):
        mesa.comprar()          # volta o descarte
        mesa.comprar()          # compra o 9♠
    with pytest.raises(MovimentoInvalido):
        mesa.comprar()
