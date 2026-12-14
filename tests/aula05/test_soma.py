"""Aula 05. A soma do 21 e o custo de calcular (O(n))."""
import pytest
from apoio import cs

from baralho.cartas import soma_21, soma_21_contando


@pytest.mark.parametrize("mao, esperado", [("K♥ 7♠", 17), ("A♣ K♦", 21), ("A♥ A♠ 9♦", 21),
                                           ("A♥ 5♠ K♦", 16), ("Q♥ J♠ 2♦", 22)])
def test_soma_do_21(mao, esperado):
    assert soma_21(cs(mao)) == esperado


@pytest.mark.parametrize("n", [1, 5, 20])
def test_conta_operacoes_e_nao_tempo(n):
    mao = cs("2♥") * n
    assert soma_21_contando(mao) == (2 * n, n)
