"""Aula 27. A força das cartas do truco e a comparação, com a manilha fixa e com a vira."""
from collections import Counter
from dataclasses import replace

import pytest
from apoio import c, cs

from baralho.cartas import novo_baralho
from baralho.truco import REGRAS, comparar, eh_manilha, forca, valor_da_manilha

FIXA, PAULISTA = REGRAS["padrao"], REGRAS["paulista"]
RODA_DAS_MANILHAS = [("4", "5"), ("5", "6"), ("6", "7"), ("7", "Q"), ("Q", "J"),
                     ("J", "K"), ("K", "A"), ("A", "2"), ("2", "3"), ("3", "4")]


# ---------- manilha fixa (mineiro) ----------

def test_zap_vence_tudo():
    zap = c("4♣")
    for carta in novo_baralho(40):
        if carta != zap:
            assert comparar(zap, carta, FIXA) == 1


def test_ordem_das_manilhas_e_das_comuns():
    assert [forca(x, FIXA) for x in cs("7♦ A♠ 7♥ 4♣")] == [10, 11, 12, 13]
    assert [forca(x, FIXA) for x in cs("4♥ 5♥ 6♥ 7♠ Q♥ J♥ K♥ A♥ 2♥ 3♥")] == list(range(10))
    assert comparar(c("3♥"), c("2♠"), FIXA) == 1 and comparar(c("4♥"), c("5♠"), FIXA) == -1


def test_cangou():
    assert comparar(c("3♥"), c("3♠"), FIXA) == 0


def test_a_regra_padrao_e_a_mineira():
    assert forca(c("4♣")) == 13 and comparar(c("4♣"), c("3♥")) == 1 and eh_manilha(c("A♠"))


def test_so_quatro_manilhas_fixas():
    assert {x for x in novo_baralho(40) if eh_manilha(x, FIXA)} == set(cs("7♦ A♠ 7♥ 4♣"))


def test_na_regra_fixa_a_vira_nao_muda_nada():
    for carta in novo_baralho(40):
        assert forca(carta, FIXA, c("6♥")) == forca(carta, FIXA)


# ---------- manilha pela vira (paulista) ----------

@pytest.mark.parametrize("vira, manilha", RODA_DAS_MANILHAS)
def test_a_manilha_e_o_valor_seguinte(vira, manilha):
    assert valor_da_manilha(c(vira + "♥")) == manilha


def test_manilha_pela_vira():
    vira = c("4♥")                                   # a manilha é o 5
    assert eh_manilha(c("5♦"), PAULISTA, vira) and not eh_manilha(c("4♣"), PAULISTA, vira)
    assert comparar(c("5♣"), c("5♦"), PAULISTA, vira) == 1
    assert eh_manilha(c("4♦"), PAULISTA, c("3♠"))     # depois do 3 vem o 4


def test_naipe_so_vale_na_manilha():
    vira = c("6♥")                                   # a manilha é o 7
    assert [forca(x, PAULISTA, vira) for x in cs("7♦ 7♠ 7♥ 7♣")] == [10, 11, 12, 13]
    assert len({forca(x, PAULISTA, vira) for x in cs("3♦ 3♠ 3♥ 3♣")}) == 1


def test_toda_vira_faz_quatro_manilhas_diferentes():
    for vira in novo_baralho(40):
        fortes = [x for x in novo_baralho(40) if eh_manilha(x, PAULISTA, vira)]
        assert {x.valor for x in fortes} == {valor_da_manilha(vira)}
        assert sorted(forca(x, PAULISTA, vira) for x in fortes) == [10, 11, 12, 13]


def test_as_comuns_empatam_de_quatro_em_quatro():
    for vira in novo_baralho(40):
        quantas = Counter(forca(x, PAULISTA, vira) for x in novo_baralho(40))
        assert sorted(quantas.values()) == [1, 1, 1, 1] + [4] * 9


# ---------- a comparação ----------

@pytest.mark.parametrize("regras, vira", [(FIXA, None), (PAULISTA, c("6♥")), (PAULISTA, c("3♣"))])
def test_trocar_a_ordem_troca_o_sinal(regras, vira):
    for a in novo_baralho(40):
        for b in novo_baralho(40):
            r = comparar(a, b, regras, vira)
            assert r in (-1, 0, 1) and r == -comparar(b, a, regras, vira)


@pytest.mark.parametrize("regras, vira", [(FIXA, None), (PAULISTA, c("6♥"))])
def test_nao_ha_volta(regras, vira):
    """Se a vence b, e b vence d, então a vence d."""
    baralho = novo_baralho(40)
    for b in baralho:
        vence_b = [a for a in baralho if comparar(a, b, regras, vira) == 1]
        perde_de_b = [d for d in baralho if comparar(b, d, regras, vira) == 1]
        assert all(comparar(a, d, regras, vira) == 1 for a in vence_b for d in perde_de_b)


def test_as_duas_regras_discordam_da_mesma_carta():
    vira = c("6♥")
    assert comparar(c("4♣"), c("7♠"), FIXA) == 1
    assert comparar(c("4♣"), c("7♠"), PAULISTA, vira) == -1


# ---------- o que não pode ----------

@pytest.mark.parametrize("texto", ["8♥", "9♠", "10♦", "*"])
def test_comparar_fora_do_baralho_de_40(texto):
    with pytest.raises(ValueError):
        comparar(c(texto), c("4♥"), FIXA)
    with pytest.raises(ValueError):
        forca(c(texto), PAULISTA, c("4♥"))


def test_vira_que_falta():
    with pytest.raises(ValueError):
        forca(c("5♦"), PAULISTA)
    with pytest.raises(ValueError):
        eh_manilha(c("3♦"), PAULISTA)


def test_regra_com_erro_de_digitacao():
    with pytest.raises(ValueError):
        replace(PAULISTA, manilha="vria")


def test_uma_mesa_nova_e_so_mais_um_dado():
    mesa = replace(PAULISTA, nome="Mesa dos visitantes", meta=15)
    assert forca(c("7♠"), mesa, c("6♥")) == 11 and PAULISTA.meta == 12
