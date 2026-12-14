"""Aula 01. Somar os pontos de uma mão escrita como texto."""
import pytest

from baralho.cartas import pontos


def test_mao_comum():
    assert pontos(["7♥", "10♠", "K♣"]) == 27


def test_mao_vazia_vale_zero():
    assert pontos([]) == 0


@pytest.mark.parametrize("texto", ["11♥", "7X", "", "♥7"])
def test_carta_malformada_levanta_erro(texto):
    with pytest.raises(ValueError):
        pontos([texto])
