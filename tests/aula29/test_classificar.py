"""Aula 29. Classificar a mão de pôquer contando valores num dicionário."""
import pytest
from apoio import cs

from baralho.poquer import classificar, nome_da_mao


@pytest.mark.parametrize("texto, nome", [
    ("3♥ 3♠ 8♦ J♣ K♥", "par"), ("9♥ 9♠ 4♦ 4♣ K♥", "dois pares"), ("7♥ 7♠ 7♦ 2♣ K♥", "trinca"),
    ("2♥ 6♥ 9♥ J♥ K♥", "flush"), ("7♥ 7♠ 7♦ 2♣ 2♥", "full house"), ("Q♣ Q♦ Q♥ Q♠ 3♣", "quadra"),
    ("6♠ 7♠ 8♠ 9♠ 10♠", "straight flush"), ("2♥ 6♣ 9♥ J♠ K♥", "carta alta"),
    ("10♦ J♠ Q♥ K♣ A♣", "sequência")])
def test_par_trinca_flush_e_as_outras(texto, nome):
    assert nome_da_mao(cs(texto)) == nome


def test_sequencia_a_2_3_4_5():
    assert classificar(cs("5♣ 4♦ 3♥ 2♠ A♣")) == (4, 5)          # o 5 é a carta alta
    assert classificar(cs("5♣ 4♦ 3♥ 2♠ A♣")) < classificar(cs("6♣ 5♦ 4♥ 3♠ 2♣"))
    assert nome_da_mao(cs("Q♦ K♠ A♥ 2♣ 3♣")) == "carta alta"     # não dá a volta


@pytest.mark.parametrize("texto", ["3♥ 3♠ 8♦ J♣", "3♥ 3♠ 8♦ J♣ K♥ A♥", "3♥ 3♥ 8♦ J♣ K♥", "3♥ * 8♦ J♣ K♥"])
def test_mao_com_4_cartas_ou_invalida(texto):
    with pytest.raises(ValueError):
        classificar(cs(texto))
