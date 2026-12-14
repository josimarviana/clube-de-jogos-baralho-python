"""Aula 30. Comparar mãos, a melhor de sete e dividir o pote."""
import pytest
from apoio import cs

from baralho.poquer import comparar_maos, dividir_pote, melhor_mao, nome_da_mao


def test_flush_vence_sequencia():
    assert comparar_maos(cs("2♥ 6♥ 9♥ J♥ K♥"), cs("10♦ J♠ Q♥ K♣ A♣")) == 1


@pytest.mark.parametrize("a, b", [("9♥ 9♠ 4♦ 4♣ K♥", "9♣ 9♦ 4♥ 4♠ Q♥"),   # quinta carta
                                  ("A♥ A♠ 8♦ 7♣ 3♥", "A♣ A♦ 8♥ 7♠ 2♥"),
                                  ("8♥ 8♠ 8♦ 2♣ 2♥", "7♥ 7♠ 7♦ A♣ A♥")])
def test_desempate(a, b):
    assert comparar_maos(cs(a), cs(b)) == 1 and comparar_maos(cs(b), cs(a)) == -1


def test_empate_exato_divide_o_pote():
    assert comparar_maos(cs("10♦ J♠ Q♥ K♣ A♣"), cs("10♣ J♥ Q♠ K♦ A♠")) == 0
    assert dividir_pote(100, 2) == [50, 50]
    assert dividir_pote(101, 2) == [51, 50] and sum(dividir_pote(100, 3)) == 100


def test_a_melhor_de_sete():
    chave, cinco = melhor_mao(cs("A♠ K♠ 2♦ 3♣ 4♥ 5♠ 9♦"))
    assert nome_da_mao(list(cinco)) == "sequência" and chave == (4, 5)


def test_pote_sem_vencedor():
    with pytest.raises(ValueError):
        dividir_pote(100, 0)
