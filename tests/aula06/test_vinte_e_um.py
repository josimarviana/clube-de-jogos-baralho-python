"""Aula 06. O 21 jogável: pedir, parar e a banca que para em 17."""
import random

import pytest
from apoio import cs, partida_aleatoria
from contrato import Jogada, JogadaIlegal

from baralho.cartas import soma_21
from baralho.vinte_e_um import REGRAS, VinteEUm


@pytest.fixture(params=list(REGRAS))
def regras(request):
    return REGRAS[request.param]


def test_banca_para_em_17(regras):
    for semente in range(30):
        m = VinteEUm(regras, semente)
        m.jogar(Jogada(0, "parar"))
        assert soma_21(m.banca) >= regras.banca_para_em
        assert soma_21(m.banca[:-1]) < regras.banca_para_em or len(m.banca) == 2


def test_estourar_com_22(regras):
    m = VinteEUm(regras, 0)
    m.mao = cs("K♥ Q♠")
    m.sapato.appendleft(cs("2♦")[0])
    m.jogar(Jogada(0, "pedir"))
    s = m.situacao()
    assert s.terminou and s.vencedores == ("banca",) and s.placar[0] == 22


def test_pedir_depois_de_parar(regras):
    m = VinteEUm(regras, 1)
    m.jogar(Jogada(0, "parar"))
    with pytest.raises(JogadaIlegal):
        m.jogar(Jogada(0, "pedir"))


def test_partidas_aleatorias(regras):
    for semente in range(10):
        partida_aleatoria(VinteEUm(regras, semente), semente)


def test_sapato_e_fila(regras):
    m = VinteEUm(regras, 3)
    assert len(m.sapato) + 4 == regras.cartas_por_baralho * regras.baralhos
    primeira, segunda = m.sapato[0], m.sapato[1]
    m.jogar(Jogada(0, "pedir"))
    assert m.mao[-1] == primeira, "a carta pedida sai da frente do sapato"
    assert m.sapato[0] == segunda


def test_pagamento(regras):
    def mesa(jogador, banca):
        m = VinteEUm(regras, 0)
        m.mao, m.banca = cs(jogador), cs(banca)
        m.jogar(Jogada(0, "parar"))
        return m

    assert mesa("A♠ K♥", "10♦ 7♣").pagamento(10) == 15, "o 21 de duas cartas paga 3 para 2"
    assert mesa("5♠ 6♥ K♦", "10♦ 7♣").pagamento(10) == 10, "o 21 de três cartas paga 1 para 1"
    assert mesa("K♥ 7♠", "10♦ 7♣").pagamento(10) == 0, "empate: a aposta volta"
    assert mesa("K♥ 6♠", "10♦ 7♣").pagamento(10) == -10


def test_pagamento_antes_do_fim(regras):
    m = VinteEUm(regras, 2)
    with pytest.raises(ValueError):
        m.pagamento(10)
    assert m.situacao().terminou is False
