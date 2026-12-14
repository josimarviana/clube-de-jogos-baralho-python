"""Aula 19. Recursão: contar os grupos que dá para formar com a mesa."""
import pytest
from apoio import cs

from baralho.escopa import contar_combinacoes, valor_na_escopa


@pytest.mark.parametrize("mesa, grupos", [("5♥", 1), ("5♥ K♣", 3), ("A♥ 2♣ 3♦ 4♠", 15),
                                          ("A♥ 2♥ 3♥ 4♥ 5♥ 6♥ 7♥ Q♥ J♥ K♥", 1023)])
def test_contar_as_combinacoes_da_mesa(mesa, grupos):
    assert contar_combinacoes(cs(mesa)) == grupos


def test_mesa_vazia():
    assert contar_combinacoes([]) == 0


@pytest.mark.parametrize("texto, valor", [("A♣", 1), ("7♦", 7), ("Q♥", 8), ("J♠", 9), ("K♣", 10)])
def test_valor_na_escopa(texto, valor):
    assert valor_na_escopa(cs(texto)[0]) == valor


def test_carta_fora_do_baralho_de_40():
    with pytest.raises(ValueError):
        valor_na_escopa(cs("9♥")[0])
