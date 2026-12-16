"""Aula 02. O valor de cada carta, com if e dicionário."""
import pytest

from baralho.cartas import pontos, valor_da_carta


@pytest.mark.parametrize("valor, esperado", [("A", 1), ("2", 2), ("9", 9), ("10", 10),
                                             ("J", 10), ("Q", 10), ("K", 10)])
def test_valor_de_cada_carta(valor, esperado):
    assert valor_da_carta(valor) == esperado


def test_pontos_soma_os_valores():
    assert pontos(["A♥", "5♣", "Q♦"]) == 16


def test_um_as_so():
    assert pontos(["A♠"]) == 1


@pytest.mark.parametrize("valor", ["1", "11", "Z", "*", ""])
def test_valor_fora_da_lista(valor):
    with pytest.raises(ValueError):
        valor_da_carta(valor)
