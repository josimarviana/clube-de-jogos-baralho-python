"""Aula 27. A força das cartas do truco e a comparação."""
import pytest
from apoio import c, cs

from baralho.cartas import novo_baralho
from baralho.truco import REGRAS, comparar, eh_manilha, forca

FIXA, PAULISTA = REGRAS["padrao"], REGRAS["paulista"]


def test_zap_vence_tudo():
    zap = c("4♣")
    for carta in novo_baralho(40):
        if carta != zap:
            assert comparar(zap, carta, FIXA) == 1


def test_ordem_das_manilhas_e_das_comuns():
    assert [forca(x, FIXA) for x in cs("7♦ A♠ 7♥ 4♣")] == [10, 11, 12, 13]
    assert comparar(c("3♥"), c("2♠"), FIXA) == 1 and comparar(c("4♥"), c("5♠"), FIXA) == -1


def test_cangou():
    assert comparar(c("3♥"), c("3♠"), FIXA) == 0


def test_manilha_pela_vira():
    vira = c("4♥")                                   # a manilha é o 5
    assert eh_manilha(c("5♦"), PAULISTA, vira) and not eh_manilha(c("4♣"), PAULISTA, vira)
    assert comparar(c("5♣"), c("5♦"), PAULISTA, vira) == 1
    assert eh_manilha(c("4♦"), PAULISTA, c("3♠"))     # depois do 3 vem o 4


@pytest.mark.parametrize("texto", ["8♥", "9♠", "10♦", "*"])
def test_comparar_fora_do_baralho_de_40(texto):
    with pytest.raises(ValueError):
        comparar(c(texto), c("4♥"), FIXA)


def test_vira_que_falta():
    with pytest.raises(ValueError):
        forca(c("5♦"), PAULISTA)
