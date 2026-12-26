"""Aula 31. Comparar mãos, a melhor de sete e dividir o pote."""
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


@pytest.mark.parametrize("sete, nome", [("A♠ A♥ 8♣ 3♦ K♠ 7♥ 2♣", "par"), ("8♦ 7♦ 8♣ 3♦ K♠ 7♥ 2♣", "dois pares"),
                                        ("2♥ 9♥ 4♥ J♥ 6♥ 7♥ 8♠", "flush"), ("5♣ 5♦ 5♥ 9♠ 9♦ 9♣ 2♥", "full house")])
def test_o_nome_da_melhor(sete, nome):
    assert nome_da_mao(list(melhor_mao(cs(sete))[1])) == nome


def test_a_melhor_mao_pode_estar_inteira_na_mesa():
    mesa = cs("10♠ J♠ Q♠ K♠ A♠")
    assert set(melhor_mao(cs("A♥ A♦") + mesa)[1]) == set(mesa)


@pytest.mark.parametrize("quantas", [5, 6, 7])
def test_de_cinco_a_sete_cartas(quantas):
    chave, cinco = melhor_mao(cs("K♠ K♦ 2♣ 5♥ 9♠ K♣ K♥")[:quantas])
    assert len(set(cinco)) == 5 and chave[0] == {5: 1, 6: 3, 7: 7}[quantas]


@pytest.mark.parametrize("texto", ["K♠ K♦ 2♣ 5♥", "K♠ K♦ 2♣ 5♥ 9♠ K♣ K♥ 3♦"])
def test_poucas_ou_muitas_cartas(texto):
    with pytest.raises(ValueError):
        melhor_mao(cs(texto))


def test_a_ficha_que_sobra_vai_para_os_primeiros():
    assert dividir_pote(20, 3) == [7, 7, 6] and dividir_pote(2, 3) == [1, 1, 0]
