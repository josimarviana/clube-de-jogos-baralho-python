"""Aula 17. Contar a mão numa passada só, e achar nela as trincas e as sequências."""
import random

import pytest
from apoio import c, cs

from baralho.busca import contar_valores, sequencias_possiveis, trincas_possiveis
from baralho.cartas import novo_baralho
from baralho.jogos import eh_sequencia, eh_trinca

DA_CARLA = "7♥ 10♥ 7♠ J♥ 7♥ 2♣ 9♥ K♦ 4♠"


# ---------- normais ----------

def test_contar_a_mao_da_carla():
    assert contar_valores(cs(DA_CARLA)) == {"7": 3, "10": 1, "J": 1, "2": 1, "9": 1, "K": 1, "4": 1}


def test_trinca_de_tres_naipes():
    assert trincas_possiveis(cs("7♥ K♦ 7♠ K♣ 7♣ 2♥")) == ["7"]


def test_dois_setes_de_copas_nao_fazem_trinca():
    assert trincas_possiveis(cs(DA_CARLA)) == []


def test_trincas_na_ordem_do_as_ao_rei():
    assert trincas_possiveis(cs("K♥ K♠ K♣ 10♦ 10♥ 10♣ A♠ A♦ A♣")) == ["A", "10", "K"]


def test_sequencia_da_mao_da_carla():
    assert sequencias_possiveis(cs(DA_CARLA)) == [cs("9♥ 10♥ J♥")]


def test_sequencias_naipe_por_naipe_e_em_ordem():
    assert sequencias_possiveis(cs("6♦ 3♣ 5♦ 2♣ 4♦ 4♣ 7♦")) == [cs("2♣ 3♣ 4♣"), cs("4♦ 5♦ 6♦ 7♦")]


def test_a_mesma_carta_serve_aos_dois_jogos():
    mao = cs("6♥ 4♦ 6♦ 4♥ 5♦ 5♦ 7♥ J♠ 4♣")
    assert trincas_possiveis(mao) == ["4"]
    assert sequencias_possiveis(mao) == [cs("4♦ 5♦ 6♦")]


def test_a_mao_nao_muda():
    mao = cs(DA_CARLA)
    contar_valores(mao), trincas_possiveis(mao), sequencias_possiveis(mao)
    assert mao == cs(DA_CARLA)


def test_duzentas_maos_ao_acaso():
    """O que as funções acham são jogos, e nenhuma trinca nem sequência fica de fora."""
    dois_baralhos = novo_baralho(baralhos=2)
    rng = random.Random(17)
    for _ in range(200):
        mao = rng.sample(dois_baralhos, 9)
        trincas = trincas_possiveis(mao)
        for valor in {carta.valor for carta in mao}:
            diferentes = list({carta for carta in mao if carta.valor == valor})
            assert (valor in trincas) == eh_trinca(diferentes)
        sequencias = sequencias_possiveis(mao)
        for cartas in sequencias:
            assert eh_sequencia(cartas) and set(cartas) <= set(mao)
        nas_sequencias = {carta for cartas in sequencias for carta in cartas}
        for a in set(mao):
            for b in set(mao):
                for d in set(mao):
                    if eh_sequencia([a, b, d]):
                        assert {a, b, d} <= nas_sequencias


# ---------- limites ----------

@pytest.mark.parametrize("texto", ["", "7♥", "7♥ 7♠", "7♥ 7♥ 7♥", "2♥ 3♥", "2♥ 3♠ 4♥"])
def test_mao_sem_jogo(texto):
    assert trincas_possiveis(cs(texto)) == [] and sequencias_possiveis(cs(texto)) == []


def test_mao_vazia_nao_tem_o_que_contar():
    assert len(contar_valores([])) == 0
    assert contar_valores([])["7"] == 0


def test_os_quatro_naipes():
    assert trincas_possiveis(cs("8♥ 8♠ 8♦ 8♣")) == ["8"]


@pytest.mark.parametrize("texto", ["A♠ 2♠ 3♠", "J♦ Q♦ K♦", "A♣ 2♣ 3♣ 4♣ 5♣ 6♣ 7♣ 8♣ 9♣ 10♣ J♣ Q♣ K♣"])
def test_sequencia_nas_pontas(texto):
    assert sequencias_possiveis(cs(texto)[::-1]) == [cs(texto)]


def test_do_rei_nao_se_volta_ao_as():
    assert sequencias_possiveis(cs("Q♥ K♥ A♥")) == []


def test_duas_sequencias_no_mesmo_naipe():
    assert sequencias_possiveis(cs("A♥ 2♥ 3♥ 5♥ 6♥ 7♥")) == [cs("A♥ 2♥ 3♥"), cs("5♥ 6♥ 7♥")]


def test_carta_repetida_no_meio_da_sequencia():
    assert sequencias_possiveis(cs("4♥ 5♥ 5♥ 6♥")) == [cs("4♥ 5♥ 6♥")]


def test_o_coringa_fica_de_fora():
    mao = cs("8♥ 8♠ * * 4♣ 5♣")
    assert contar_valores(mao) == {"8": 2, "4": 1, "5": 1}
    assert trincas_possiveis(mao) == [] and sequencias_possiveis(mao) == []


def test_uma_passada_so():
    """A mão chega por um gerador, que só dá para percorrer uma vez."""
    assert contar_valores(carta for carta in cs(DA_CARLA))["7"] == 3
    assert trincas_possiveis(carta for carta in cs("7♥ 7♠ 7♣")) == ["7"]
    assert sequencias_possiveis(carta for carta in cs("2♣ 3♣ 4♣")) == [cs("2♣ 3♣ 4♣")]


# ---------- inválidos ----------

@pytest.mark.parametrize("funcao", [contar_valores, trincas_possiveis, sequencias_possiveis])
def test_o_que_nao_e_carta(funcao):
    with pytest.raises((AttributeError, TypeError)):
        funcao([["7", "♥"], c("7♠")])
