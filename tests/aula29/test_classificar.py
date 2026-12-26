"""Aula 29. Que mão é essa? A nota e o nome de cinco cartas de pôquer."""
import random
from collections import Counter
from itertools import combinations_with_replacement
from math import comb, prod

import pytest
from apoio import cs

from baralho.poquer import CATEGORIAS, classificar, nome_da_mao
from contrato import Carta

VALOR = {14: "A", 13: "K", 12: "Q", 11: "J"}


def uma_de_cada():
    """Uma mão para cada nota possível, e quantas das 2.598.960 mãos são iguais a ela."""
    for numeros in combinations_with_replacement(range(14, 1, -1), 5):
        conta = Counter(numeros)
        if max(conta.values()) == 5:
            continue
        soltas = [Carta(VALOR.get(n, str(n)), "♣♥♠♦"[i]) for n, q in conta.items() for i in range(q)]
        if len(conta) == 5:
            yield [Carta(x.valor, "♥") for x in soltas], 4
            yield soltas[:4] + [Carta(soltas[4].valor, "♦")], 4 ** 5 - 4
        else:
            yield soltas, prod(comb(4, q) for q in conta.values())


@pytest.mark.parametrize("texto, nome", [
    ("3♥ 3♠ 8♦ J♣ K♥", "par"), ("9♥ 9♠ 4♦ 4♣ K♥", "dois pares"), ("7♥ 7♠ 7♦ 2♣ K♥", "trinca"),
    ("2♥ 6♥ 9♥ J♥ K♥", "flush"), ("7♥ 7♠ 7♦ 2♣ 2♥", "full house"), ("Q♣ Q♦ Q♥ Q♠ 3♣", "quadra"),
    ("6♠ 7♠ 8♠ 9♠ 10♠", "straight flush"), ("2♥ 6♣ 9♥ J♠ K♥", "carta alta"),
    ("10♦ J♠ Q♥ K♣ A♣", "sequência"), ("5♣ A♦ 4♠ 2♥ 3♦", "sequência"),
    ("5♦ A♦ 4♦ 2♦ 3♦", "straight flush"), ("Q♦ K♠ A♥ 2♣ 3♣", "carta alta"),
    ("Q♦ K♦ A♦ 2♦ 3♦", "flush")])
def test_o_nome(texto, nome):
    assert nome_da_mao(cs(texto)) == nome


@pytest.mark.parametrize("texto, nota", [
    ("7♥ 2♣ 7♠ 2♦ 7♦", (6, 7, 2)), ("2♥ 7♣ 2♠ 7♦ 2♦", (6, 2, 7)), ("3♣ Q♦ Q♥ Q♠ Q♣", (7, 12, 3)),
    ("K♥ 4♦ 9♠ 4♣ 9♥", (2, 9, 4, 13)), ("K♥ 7♠ 2♣ 7♦ 7♥", (3, 7, 13, 2)),
    ("3♥ K♥ 3♠ J♣ 8♦", (1, 3, 13, 11, 8)), ("2♥ 6♣ K♥ J♠ 9♥", (0, 13, 11, 9, 6, 2)),
    ("2♥ 6♥ K♥ J♥ 9♥", (5, 13, 11, 9, 6, 2)), ("10♦ 6♣ 7♠ 9♥ 8♥", (4, 10)),
    ("5♣ A♦ 4♠ 2♥ 3♦", (4, 5)), ("10♠ A♠ J♠ K♠ Q♠", (8, 14))])
def test_a_nota(texto, nota):
    assert classificar(cs(texto)) == nota


@pytest.mark.parametrize("melhor, pior", [
    ("3♥ 3♠ 3♦ 2♣ 2♥", "A♥ K♥ Q♥ J♥ 9♥"),          # full house vence flush
    ("2♥ 3♥ 4♥ 5♥ 7♥", "A♥ K♠ Q♥ J♥ 10♥"),          # flush vence sequência
    ("6♣ 5♦ 4♥ 3♠ 2♣", "5♣ 4♦ 3♥ 2♠ A♣"),          # o ás baixo é a menor sequência
    ("3♥ 3♠ 3♦ 2♣ 2♥", "2♥ 2♠ 2♦ A♣ A♥"),          # vale a trinca, e não o par
    ("J♥ J♠ 2♦ 2♣ 4♥", "10♥ 10♠ 9♦ 9♣ 8♥"),        # vale o par mais alto
    ("K♥ J♥ 9♥ 3♥ 2♥", "K♠ J♠ 7♠ 6♠ 5♠")])          # decide na terceira carta
def test_a_nota_maior_vence(melhor, pior):
    assert classificar(cs(melhor)) > classificar(cs(pior))


def test_empate_e_nota_igual():
    assert classificar(cs("K♥ K♠ 9♦ 5♣ 2♥")) == classificar(cs("2♠ 9♣ K♦ 5♥ K♣"))


@pytest.mark.parametrize("texto", ["3♥ 3♠ 8♦ J♣", "3♥ 3♠ 8♦ J♣ K♥ A♥", "3♥ 3♥ 8♦ J♣ K♥", "3♥ * 8♦ J♣ K♥"])
def test_mao_que_nao_vale(texto):
    with pytest.raises(ValueError):
        classificar(cs(texto))


def test_a_ordem_das_cartas_nao_muda_a_nota():
    rng = random.Random(29)
    for mao, _ in uma_de_cada():
        assert classificar(rng.sample(mao, 5)) == classificar(mao)


def test_sao_7462_notas_e_as_contas_fecham():
    notas, maos = Counter(), Counter()
    for mao, quantas in uma_de_cada():
        nota = classificar(mao)
        notas[nota] += 1
        maos[CATEGORIAS[nota[0]]] += quantas
    assert len(notas) == 7462 and set(notas.values()) == {1}
    assert sum(maos.values()) == comb(52, 5)
    assert maos == {"carta alta": 1_302_540, "par": 1_098_240, "dois pares": 123_552, "trinca": 54_912,
                    "sequência": 10_200, "flush": 5_108, "full house": 3_744, "quadra": 624,
                    "straight flush": 40}
