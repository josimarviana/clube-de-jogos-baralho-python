"""Aula 31. A chance de vencer: a conta inteira, o sorteio e a margem de erro."""
import random

import pytest
from apoio import cs

from baralho.poquer import chance_de_vencer, chance_exata, margem

ASES = cs("A♠ A♥")
ABERTA = cs("8♣ 3♦ K♠ 7♥ 2♣")


# ---------- a conta inteira ----------
@pytest.mark.parametrize("mao, mesa, certo", [
    ("A♠ A♥", "8♣ 3♦ K♠ 7♥ 2♣", 884.5 / 990),     # a mesa da história
    ("A♠ A♥", "K♦ Q♦ J♦ 7♦ 2♣", 527 / 990),       # quatro de ouros na mesa
    ("9♠ 3♣", "10♠ J♠ Q♠ K♠ 2♦", 946 / 990),      # só perde para o ás de espadas
    ("9♠ A♠", "10♠ J♠ Q♠ K♠ 2♦", 1),              # o ás está comigo: ninguém ganha
    ("2♣ 3♦", "10♠ J♠ Q♠ K♠ A♠", 0.5),            # a melhor mão está na mesa: empata sempre
])
def test_exata_com_a_mesa_aberta(mao, mesa, certo):
    assert chance_exata(cs(mao), cs(mesa)) == pytest.approx(certo)


def test_exata_com_uma_carta_por_abrir():
    assert chance_exata(ASES, ABERTA[:4]) == pytest.approx(0.8835748792)


# ---------- o sorteio ----------
def test_perto_da_conta_inteira():
    assert chance_de_vencer(ASES, ABERTA, 1, random.Random(1), 2_000) == pytest.approx(884.5 / 990, abs=0.03)


def test_dois_ases_com_a_mesa_fechada():
    # a conta inteira tem 2.097.572.400 casos e dá 0,852037
    assert chance_de_vencer(ASES, [], 1, random.Random(2), 3_000) == pytest.approx(0.852, abs=0.03)


def test_contra_oito_pessoas_os_ases_perdem_mais_do_que_ganham():
    assert chance_de_vencer(ASES, [], 8, random.Random(3), 800) == pytest.approx(0.346, abs=0.05)


@pytest.mark.parametrize("rivais", [1, 2, 3, 8])
def test_no_empate_conta_a_parte_do_pote(rivais):
    real = cs("10♠ J♠ Q♠ K♠ A♠")
    assert chance_de_vencer(cs("2♣ 3♦"), real, rivais, random.Random(4), 40) == pytest.approx(1 / (rivais + 1))


@pytest.mark.parametrize("rivais", [1, 8])
def test_a_minha_carta_nao_sai_para_os_outros(rivais):
    assert chance_de_vencer(cs("9♠ A♠"), cs("10♠ J♠ Q♠ K♠ 2♦"), rivais, random.Random(5), 300) == 1


def test_a_carta_da_mesa_nao_sai_de_novo():
    # três reis abertos: o quarto está comigo, e ninguém mais pode ter um
    assert chance_de_vencer(cs("K♠ A♠"), cs("K♥ K♦ K♣ 2♦ 3♥"), 3, random.Random(6), 300) == 1


def test_a_mesma_semente_da_a_mesma_resposta():
    a, b, outra = (chance_de_vencer(ASES, [], 2, random.Random(s), 200) for s in (7, 7, 8))
    assert a == b != outra


def test_so_usa_o_gerador_que_recebeu():
    random.seed(9)
    antes = random.getstate()
    chance_de_vencer(ASES, ABERTA[:3], 2, random.Random(9), 20)
    assert random.getstate() == antes


def test_duas_perguntas_seguidas_nao_repetem_o_sorteio():
    rng = random.Random(10)
    assert len({chance_de_vencer(ASES, [], 1, rng, 100) for _ in range(6)}) > 1


def test_nao_mexe_na_mao_nem_na_mesa():
    mao, mesa = cs("A♠ A♥"), cs("8♣ 3♦ K♠")
    chance_de_vencer(mao, mesa, 2, random.Random(11), 10)
    assert mao == cs("A♠ A♥") and mesa == cs("8♣ 3♦ K♠")


def test_uma_amostra_so():
    assert {chance_de_vencer(ASES, [], 1, random.Random(s), 1) for s in range(60)} >= {0, 1}


# ---------- a margem ----------
@pytest.mark.parametrize("amostras, certo", [(1, 1), (25, 0.2), (100, 0.1), (10_000, 0.01)])
def test_margem(amostras, certo):
    assert margem(amostras) == pytest.approx(certo)


def test_a_margem_cumpre_o_que_promete():
    rng, certo = random.Random(12), 884.5 / 990
    erros = [abs(chance_de_vencer(ASES, ABERTA, 1, rng, 25) - certo) for _ in range(200)]
    assert sum(e <= margem(25) for e in erros) >= 190


# ---------- perguntas sem sentido ----------
@pytest.mark.parametrize("mao, mesa", [("A♠", ""), ("A♠ A♥ A♦", ""), ("A♠ A♠", ""), ("A♠ A♥", "A♠ 3♦ K♠"),
                                       ("A♠ A♥", "3♦ 3♦ K♠"), ("A♠ A♥", "8♣ 3♦ K♠ 7♥ 2♣ 2♦")])
def test_cartas_que_nao_podem_ser(mao, mesa):
    with pytest.raises(ValueError):
        chance_de_vencer(cs(mao), cs(mesa), 1, random.Random(0), 10)
    if len(cs(mesa)) >= 5:
        with pytest.raises(ValueError):
            chance_exata(cs(mao), cs(mesa))


@pytest.mark.parametrize("rivais, amostras", [(0, 10), (-1, 10), (23, 10), (1, 0), (1, -5)])
def test_pedidos_que_nao_podem_ser(rivais, amostras):
    with pytest.raises(ValueError):
        chance_de_vencer(ASES, [], rivais, random.Random(0), amostras)


def test_a_mesa_mais_cheia_que_cabe():
    assert 0 <= chance_de_vencer(ASES, [], 22, random.Random(0), 1) <= 1


@pytest.mark.parametrize("amostras", [0, -1])
def test_margem_sem_amostra(amostras):
    with pytest.raises(ValueError):
        margem(amostras)
