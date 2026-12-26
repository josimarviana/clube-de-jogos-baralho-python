"""Aula 29. A chave e a forma de uma mão: o que sobra quando se escondem as cartas."""
import random
from itertools import permutations

import pytest
from apoio import cs

from baralho.poquer import FORMAS, alto_da_sequencia, chave_da_mao, forma


@pytest.mark.parametrize("texto, chave", [
    ("7♥ 2♣ 7♠ 2♦ 7♦", ((7, 7, 7, 2, 2), False)),
    ("A♣ 10♦ J♠ K♥ Q♥", ((14, 13, 12, 11, 10), False)),
    ("2♥ K♥ 9♥ 6♥ J♥", ((13, 11, 9, 6, 2), True)),
])
def test_a_chave(texto, chave):
    assert chave_da_mao(cs(texto)) == chave


def test_as_120_ordens_dao_a_mesma_chave():
    chaves = {chave_da_mao(list(ordem)) for ordem in permutations(cs("7♥ 2♣ 7♠ 2♦ 9♦"))}
    assert chaves == {((9, 7, 7, 2, 2), False)}


def test_o_naipe_nao_importa_so_se_e_um_so():
    assert chave_da_mao(cs("2♥ K♥ 9♥ 6♥ J♥")) == chave_da_mao(cs("2♠ K♠ 9♠ 6♠ J♠"))
    assert chave_da_mao(cs("2♥ K♥ 9♥ 6♥ J♠")) != chave_da_mao(cs("2♥ K♥ 9♥ 6♥ J♥"))


def test_a_chave_serve_num_dicionario_e_a_mao_nao_muda():
    mao = cs("7♥ 2♣ 7♠ 2♦ 7♦")
    assert {chave_da_mao(mao): "full house"}[(7, 7, 7, 2, 2), False] == "full house"
    assert mao == cs("7♥ 2♣ 7♠ 2♦ 7♦")


@pytest.mark.parametrize("texto", [
    "", "3♥ 3♠ 8♦ J♣", "3♥ 3♠ 8♦ J♣ K♥ A♥", "3♥ 3♥ 8♦ J♣ K♥", "3♥ * 8♦ J♣ K♥"])
def test_mao_que_nao_vale(texto):
    with pytest.raises(ValueError):
        chave_da_mao(cs(texto))


@pytest.mark.parametrize("numeros, f", [
    ((7, 7, 7, 2, 2), (3, 2)), ((12, 12, 12, 12, 3), (4, 1)), ((13, 7, 7, 7, 2), (3, 1, 1)),
    ((13, 9, 9, 4, 4), (2, 2, 1)), ((13, 11, 8, 3, 3), (2, 1, 1, 1)), ((13, 11, 9, 6, 2), (1,) * 5)])
def test_a_forma(numeros, f):
    assert forma(numeros) == f
    embaralhados = random.Random(1).sample(numeros, 5)
    assert forma(embaralhados) == f
    assert f in FORMAS


@pytest.mark.parametrize("numeros, alto", [
    ((10, 9, 8, 7, 6), 10), ((14, 13, 12, 11, 10), 14), ((6, 5, 4, 3, 2), 6), ((14, 5, 4, 3, 2), 5),
    ((9, 6, 10, 7, 8), 10), ((2, 14, 4, 3, 5), 5),
    ((14, 13, 12, 3, 2), None), ((14, 13, 4, 3, 2), None), ((10, 9, 8, 7, 5), None),
    ((10, 9, 8, 6, 6), None), ((10, 8, 8, 8, 6), None), ((14, 6, 5, 4, 3), None)])
def test_a_sequencia(numeros, alto):
    assert alto_da_sequencia(numeros) == alto


def test_ha_dez_sequencias():
    from itertools import combinations
    altos = [alto_da_sequencia(n) for n in combinations(range(14, 1, -1), 5)]
    assert sorted(a for a in altos if a) == list(range(5, 15))
