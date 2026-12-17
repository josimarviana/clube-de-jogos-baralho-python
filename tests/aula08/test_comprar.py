"""Aula 08. O monte que gira: a mesa em texto, o monte como fila, a compra e a volta do descarte."""
from collections import Counter
from pathlib import Path

import pytest
from apoio import c, cs

from baralho.cartas import novo_baralho
from baralho.paciencia import REGRAS, MesaDaPaciencia, MovimentoInvalido

ESTADO = (Path(__file__).parents[2] / "examples" / "estados" / "paciencia-meio.txt").read_text(encoding="utf-8")
MONTE = cs("3♥ 4♥ 5♥ 6♥ 8♥ 9♥ 10♥ J♥ 2♠ 4♠ 5♠")                       # o monte do ESTADO
DESCARTE = cs("9♠ 10♠ J♠ Q♠ A♦ 2♦ 7♦ 8♦ 10♦ J♦ Q♦ 5♣ 6♣ 9♣ K♣ 7♠")    # o descarte do ESTADO


@pytest.fixture(params=list(REGRAS))
def regras(request):
    return REGRAS[request.param]


def todas(mesa):
    return (sum(mesa.colunas, []) + sum(mesa.fundacoes.values(), []) + list(mesa.monte) + mesa.descarte)


# normais

def test_le_o_estado(regras):
    mesa = MesaDaPaciencia.de_texto(ESTADO, regras)
    assert Counter(todas(mesa)) == Counter(novo_baralho())
    assert mesa.viradas[2] == 2 and mesa.colunas[2][-1] == c("6♠") and mesa.nas_fundacoes() == 4
    assert list(mesa.monte) == MONTE and mesa.descarte == DESCARTE and mesa.passagem == 1


def test_compra(regras):
    mesa = MesaDaPaciencia.de_texto("monte: 3♥ 4♥ 5♥ 6♥\ndescarte: 7♠", regras)
    mesa.comprar()
    assert mesa.descarte == cs("7♠ 3♥ 4♥ 5♥")[: 1 + regras.compra]
    assert len(mesa.monte) == 4 - regras.compra


def test_cartas_ao_alcance(regras):
    mesa = MesaDaPaciencia.de_texto(ESTADO, regras)
    topos = []
    while mesa.monte:
        mesa.comprar()
        topos.append(mesa.descarte[-1])
    k = regras.compra
    esperado = MONTE[k - 1::k]
    if len(MONTE) % k:
        esperado.append(MONTE[-1])
    assert topos == esperado, "a compra tira as cartas da frente do monte, na ordem"


def test_uma_volta_mantem_a_ordem(regras):
    mesa = MesaDaPaciencia.de_texto(ESTADO, regras)
    while mesa.monte:
        mesa.comprar()
    mesa.comprar()                                   # monte vazio: o descarte volta
    assert list(mesa.monte) == DESCARTE + MONTE, "o monte que volta tem a mesma ordem, sem inverter"
    assert mesa.descarte == [] and mesa.passagem == 2


# limite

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


def test_nada_se_perde(regras):
    mesa = MesaDaPaciencia.de_texto(ESTADO, regras)
    for _ in range(60):
        if not mesa.pode_comprar():
            break
        mesa.comprar()
        assert len(mesa.monte) + len(mesa.descarte) == 27
    assert Counter(todas(mesa)) == Counter(novo_baralho())


def test_voltas_que_acabam():
    regras = REGRAS["tres-voltas"]
    mesa = MesaDaPaciencia.de_texto("descarte: 9♠", regras)
    for _ in range(regras.voltas - 1):
        mesa.comprar()          # volta o descarte
        mesa.comprar()          # compra o 9♠
    assert not mesa.pode_comprar()
    with pytest.raises(MovimentoInvalido):
        mesa.comprar()


# inválidos

def test_comprar_sem_monte_nem_descarte(regras):
    mesa = MesaDaPaciencia.de_texto("monte:", regras)
    assert not mesa.pode_comprar()
    with pytest.raises(MovimentoInvalido):
        mesa.comprar()


def test_texto_invalido(regras):
    with pytest.raises(ValueError):
        MesaDaPaciencia.de_texto("lixo: 3♥", regras)        # monte que não existe
    with pytest.raises(ValueError):
        MesaDaPaciencia.de_texto("monte: 3♥ 3X", regras)    # carta malformada
