"""Aula 04. Embaralhar com semente e comprar do topo."""
import pytest

from baralho.cartas import Baralho, BaralhoVazio


def test_mesma_semente_mesma_ordem():
    assert Baralho(7).cartas == Baralho(7).cartas
    assert Baralho(7).cartas != Baralho(8).cartas


def test_comprar_tira_do_topo():
    b = Baralho(3)
    topo = b.cartas[-1]
    assert b.comprar() == topo and len(b) == 51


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
