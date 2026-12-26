"""Aula 25. O 2 de dois papéis, as canastras e os pontos."""
import random
from itertools import permutations

import pytest
from apoio import c, cs

from baralho.buraco import (REGRAS, RegrasBuraco, avaliar_jogo, dupla, eh_canastra, pontos_da_carta,
                            pontos_do_jogo)
from baralho.cartas import novo_baralho

NADA, SUJO, LIMPO = (False, False), (True, False), (True, True)


# ---- normais ----

@pytest.mark.parametrize("cartas, resposta", [
    ("5♥ 6♥ 7♥", LIMPO), ("5♥ 5♣ 5♦", LIMPO), ("5♥ 5♥ 5♦", LIMPO),
    ("9♦ * J♦", SUJO), ("9♦ 10♦ *", SUJO), ("9♦ 9♣ *", SUJO),
    ("9♦ 2♣ J♦", SUJO), ("9♦ 9♣ 2♠", SUJO), ("9♦ 9♣ 9♥ 9♠ 9♦ 9♣ 9♥ 9♠", LIMPO),
])
def test_trincas_e_sequencias(cartas, resposta):
    assert avaliar_jogo(cs(cartas)) == resposta


@pytest.mark.parametrize("cartas, resposta", [
    ("A♥ 2♥ 3♥", LIMPO), ("2♥ 3♥ 4♥", LIMPO),            # o 2 no lugar dele
    ("2♥ 4♥ 5♥", SUJO), ("4♥ 5♥ 2♥", SUJO),              # de curinga, no lugar do 3 ou do 6
    ("2♣ 4♥ 5♥", SUJO), ("2♣ 3♥ 4♥", SUJO),              # de outro naipe, só de curinga
    ("2♥ 2♥ 4♥ 5♥", SUJO), ("2♥ 2♣ 3♥ 4♥", SUJO),        # um de cada jeito
    ("2♥ 3♥ 4♥ *", SUJO),                                # o 2 é 2, e o coringa é o curinga
])
def test_o_2_de_dois_papeis(cartas, resposta):
    assert avaliar_jogo(cs(cartas)) == resposta


def test_o_3_chega_e_o_2_volta_a_ser_2():
    jogo = cs("2♥ 4♥ 5♥ 6♥ 7♥ 8♥")
    assert avaliar_jogo(jogo) == SUJO
    assert avaliar_jogo(jogo + cs("3♥")) == LIMPO
    assert avaliar_jogo(jogo + cs("3♥ *")) == SUJO


def test_a_canastra_comeca_em_sete():
    assert not eh_canastra(cs("4♥ 5♥ 6♥ 7♥ 8♥ 9♥"))
    assert eh_canastra(cs("4♥ 5♥ 6♥ 7♥ 8♥ 9♥ 10♥"))
    assert eh_canastra(cs("4♥ 5♥ 6♥ 2♣ 8♥ 9♥ 10♥"))
    assert not eh_canastra(cs("4♥ 5♥ 6♥ 7♥ 8♥ 9♥ K♥"))


@pytest.mark.parametrize("cartas, pontos", [
    ("5♥ 6♥ 7♥", 15), ("Q♠ K♠ A♠", 35), ("9♦ * J♦", 40), ("A♥ 2♥ 3♥", 30),
    ("4♥ 5♥ 6♥ 7♥ 8♥ 9♥ 10♥", 250), ("4♥ 5♥ 6♥ 2♣ 8♥ 9♥ 10♥", 155),
    ("2♥ 4♥ 5♥ 6♥ 7♥ 8♥ 9♥", 155 - 5), ("2♥ 3♥ 4♥ 5♥ 6♥ 7♥ 8♥", 245),
])
def test_pontos_do_jogo(cartas, pontos):
    assert pontos_do_jogo(cs(cartas)) == pontos


def test_o_2_vale_dez_nos_dois_papeis():
    assert pontos_da_carta(c("2♥")) == 10
    assert pontos_do_jogo(cs("A♥ 2♥ 3♥")) - pontos_do_jogo(cs("A♥ A♣ A♥")) == 30 - 45


def test_as_duplas():
    assert [dupla(j) for j in range(4)] == [0, 1, 0, 1]


# ---- de limite ----

def test_a_ordem_das_cartas_nao_importa():
    for cartas, resposta in (("2♥ 4♥ 5♥ 3♥", LIMPO), ("2♥ 4♥ 5♥ 2♥", SUJO), ("2♥ 4♥ 6♥ 2♣", NADA), ("A♠ Q♠ K♠ 2♣", SUJO)):
        for ordem in permutations(cs(cartas)):
            assert avaliar_jogo(list(ordem)) == resposta


def test_avaliar_nao_muda_a_lista():
    jogo = cs("2♥ 4♥ 5♥ * 3♥")
    avaliar_jogo(jogo)
    pontos_do_jogo(jogo)
    assert jogo == cs("2♥ 4♥ 5♥ * 3♥")


@pytest.mark.parametrize("cartas, resposta", [
    ("Q♠ K♠ A♠", LIMPO), ("K♠ A♠ 2♠", SUJO), ("K♠ A♠ 3♠", NADA),
    ("A♠ 3♠ 4♠ 2♣", SUJO), ("J♠ Q♠ A♠ *", SUJO),
    ("A♥ 2♥ 3♥ 4♥ 5♥ 6♥ 7♥ 8♥ 9♥ 10♥ J♥ Q♥ K♥", LIMPO),
    ("2♥ 3♥ 4♥ 5♥ 6♥ 7♥ 8♥ 9♥ 10♥ J♥ Q♥ K♥ A♥", LIMPO),
    ("2♥ 3♥ 4♥ 5♥ 6♥ 7♥ 8♥ 9♥ 10♥ J♥ Q♥ K♥ *", SUJO),
    ("A♥ 2♥ 3♥ 4♥ 5♥ 6♥ 7♥ 8♥ 9♥ 10♥ J♥ Q♥ K♥ *", NADA),     # treze é o máximo
    ("A♥ 2♥ 3♥ 4♥ 5♥ 6♥ 7♥ 8♥ 9♥ 10♥ J♥ Q♥ K♥ A♥", NADA),
])
def test_o_as_e_o_tamanho_maximo(cartas, resposta):
    assert avaliar_jogo(cs(cartas)) == resposta


def test_os_pontos_vem_das_regras():
    casa = RegrasBuraco(pontos_das_cartas=tuple((v, 1) for v, _ in REGRAS["padrao"].pontos_das_cartas),
                        canastra_limpa=500, canastra_suja=300)
    assert pontos_do_jogo(cs("4♥ 5♥ 6♥ 7♥ 8♥ 9♥ 10♥"), casa) == 507
    assert pontos_do_jogo(cs("4♥ 5♥ 6♥ 7♥ 8♥ 9♥ *"), casa) == 307


def test_o_baralho_inteiro_vale_960():
    assert sum(pontos_da_carta(x) for x in novo_baralho(52, 2, 4)) == 960


def test_tirar_uma_carta_do_meio_e_por_um_curinga():
    """Oito copas em fila: sem uma do meio não há jogo; com um curinga no lugar, há, e sujo."""
    rng = random.Random(25)
    copas = [x for x in novo_baralho(52, 1, 0) if x.naipe == c("2♥").naipe]
    for _ in range(100):
        i, meio = rng.randrange(2, 6), rng.randrange(1, 7)
        jogo = copas[i:i + 8]
        falta = jogo[:meio] + jogo[meio + 1:]
        assert avaliar_jogo(jogo) == avaliar_jogo(jogo[1:]) == avaliar_jogo(jogo[:-1]) == LIMPO
        assert avaliar_jogo(falta) == NADA
        assert avaliar_jogo(falta + [rng.choice(cs("* 2♥ 2♣"))]) == SUJO


# ---- inválidos ----

@pytest.mark.parametrize("cartas", [
    "", "5♥", "5♥ 6♥", "5♥ *", "5♥ 6♥ 7♣", "5♥ 6♥ 8♥", "5♥ 5♥ 6♥", "5♥ 6♥ 6♥ 7♥",
    "9♦ * 2♣", "9♦ 10♦ * *", "9♦ 9♣ 2♠ 2♥", "5♥ 8♥ *",
    "2♣ 2♥ 2♦", "2♥ 2♥ *", "* * *", "2♥ 2♥ 5♥ 6♥", "3♥ 2♣ 2♠ 4♥", "2♥ 2♥ 2♣ 3♥ 4♥",
])
def test_nao_e_jogo(cartas):
    assert avaliar_jogo(cs(cartas)) == NADA
