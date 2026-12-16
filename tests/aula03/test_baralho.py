"""Aula 03. Montar o baralho como lista de Carta."""
import pytest
from contrato import Carta

from baralho.cartas import novo_baralho


def test_52_cartas_distintas():
    b = novo_baralho()
    assert len(b) == 52 and len(set(b)) == 52
    assert b[0] == Carta.de_texto("A♣") and b[-1] == Carta.de_texto("K♦")


def test_naipe_por_naipe_na_emenda_dos_paus_com_as_copas():
    b = novo_baralho()
    assert [str(c) for c in b[11:15]] == ["Q♣", "K♣", "A♥", "2♥"]


def test_baralho_de_40_sem_8_9_10():
    b = novo_baralho(40)
    assert len(b) == 40 and len(set(b)) == 40
    assert not any(c.valor in ("8", "9", "10") for c in b)


def test_dois_baralhos_e_coringas():
    b = novo_baralho(52, baralhos=2, coringas=4)
    assert len(b) == 108 and b[-4:] == [Carta("*")] * 4


def test_carta_que_nao_existe():
    with pytest.raises(ValueError):
        Carta("11", "♥")


def test_baralho_de_tamanho_errado():
    with pytest.raises(ValueError):
        novo_baralho(48)
