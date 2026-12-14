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
