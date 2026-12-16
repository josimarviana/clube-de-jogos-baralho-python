"""Aula 04. Embaralhar com semente e comprar do topo."""
from collections import Counter

import pytest

from baralho.cartas import Baralho, BaralhoVazio, novo_baralho


def test_mesma_semente_mesma_ordem():
    assert Baralho(7).cartas == Baralho(7).cartas
    assert Baralho(7).cartas != Baralho(8).cartas


def test_embaralhar_nao_perde_nem_repete_carta():
    for semente in (1, 2026):
        assert Counter(Baralho(semente).cartas) == Counter(novo_baralho())
    truco = Baralho(5, cartas_por_baralho=40)
    assert len(truco) == 40
    assert Counter(truco.cartas) == Counter(novo_baralho(40))


def test_comprar_tira_do_topo():
    b = Baralho(3)
    topo = b.cartas[-1]
    assert b.comprar() == topo and len(b) == 51


def test_sem_semente_fica_na_ordem_e_o_topo_e_o_rei_de_ouros():
    b = Baralho()
    assert b.cartas == novo_baralho()
    assert str(b.comprar()) == "K♦"


def test_comprar_a_ultima():
    b = Baralho(1)
    for _ in range(51):
        b.comprar()
    b.comprar()
    assert len(b) == 0


def test_comprar_de_baralho_vazio():
    b = Baralho(1)
    for _ in range(52):
        b.comprar()
    with pytest.raises(BaralhoVazio):
        b.comprar()
