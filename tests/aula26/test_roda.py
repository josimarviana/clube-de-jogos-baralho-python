"""Aula 26. Quem começa a mão, quem sai na vaza e quem joga agora."""
import random

import pytest

from baralho.truco import ForaDeHora, RodaDoTruco, dupla, parceiro


def vaza(roda, ganhou):
    """Os quatro jogam, e alguém leva (None = empate). Devolve a ordem em que jogaram."""
    ordem = []
    for _ in range(4):
        ordem.append(roda.vez)
        roda.jogou()
    roda.fechar_vaza(ganhou)
    return ordem


# ---------- as duplas ----------
@pytest.mark.parametrize("jogador, com, time", [(0, 2, 0), (1, 3, 1), (2, 0, 0), (3, 1, 1)])
def test_parceiro_e_dupla(jogador, com, time):
    assert parceiro(jogador) == com
    assert dupla(jogador) == time


@pytest.mark.parametrize("j", range(4))
def test_o_parceiro_do_parceiro_sou_eu(j):
    assert parceiro(parceiro(j)) == j != parceiro(j)
    assert dupla(parceiro(j)) == dupla(j)


@pytest.mark.parametrize("j", range(4))
def test_vizinhos_sao_adversarios(j):
    assert dupla((j + 1) % 4) != dupla(j) and dupla((j - 1) % 4) != dupla(j)


# ---------- a primeira vaza ----------
@pytest.mark.parametrize("comeca, ordem, pe", [(0, (0, 1, 2, 3), 3), (1, (1, 2, 3, 0), 0),
                                               (2, (2, 3, 0, 1), 1), (3, (3, 0, 1, 2), 2)])
def test_primeira_vaza(comeca, ordem, pe):
    r = RodaDoTruco(comeca)
    assert (r.comeca, r.sai, r.jogaram, r.vez) == (comeca, comeca, 0, comeca)
    assert r.ordem() == ordem and r.pe == pe
    assert tuple(vaza(r, comeca)) == ordem


def test_sem_dizer_nada_comeca_o_zero():
    assert RodaDoTruco().vez == 0


def test_a_ordem_nao_muda_no_meio_da_vaza():
    r = RodaDoTruco(2)
    r.jogou()
    r.jogou()
    assert r.vez == 0 and r.sai == 2 and r.ordem() == (2, 3, 0, 1)


def test_com_quatro_cartas_ninguem_tem_a_vez():
    r = RodaDoTruco()
    for _ in range(4):
        r.jogou()
    assert r.vez is None and r.jogaram == 4


# ---------- quem ganhou sai ----------
@pytest.mark.parametrize("ganhou", range(4))
def test_quem_levou_a_vaza_sai_na_proxima(ganhou):
    r = RodaDoTruco(1)
    vaza(r, ganhou)
    assert (r.sai, r.jogaram, r.vez) == (ganhou, 0, ganhou)
    assert r.comeca == 1 and r.pe == 0          # a mão ainda é a mesma


def test_empate_sai_quem_saiu():
    r = RodaDoTruco(1)
    vaza(r, 3)
    assert vaza(r, None) == [3, 0, 1, 2]
    assert r.vez == 3 and r.comeca == 1


# ---------- a mão nova ----------
def test_as_quatro_maos_da_historia():
    r = RodaDoTruco(0)                          # Ana, Bruno, Carla e o professor
    comecou = []
    for ganhadores in ([2, 2], [3, 3], [2, 2], [3, 3]):
        comecou.append(r.vez)
        for g in ganhadores:
            vaza(r, g)
        r.nova_mao()
    assert comecou == [0, 1, 2, 3] and r.vez == 0


@pytest.mark.parametrize("cartas", range(5))
def test_a_mao_pode_acabar_no_meio_da_vaza(cartas):
    r = RodaDoTruco(3)
    vaza(r, 1)
    for _ in range(cartas):
        r.jogou()
    r.nova_mao()                                # uma dupla correu
    assert (r.comeca, r.sai, r.jogaram, r.vez, r.pe) == (0, 0, 0, 0, 3)


def test_em_muitas_maos_cada_um_comeca_um_quarto():
    rng = random.Random(26)
    r, comecou = RodaDoTruco(), []
    for _ in range(400):
        comecou.append(r.comeca)
        for _ in range(rng.choice((2, 3))):
            quem_sai = r.sai
            ordem = vaza(r, ganhou := rng.choice((0, 1, 2, 3, None)))
            assert sorted(ordem) == [0, 1, 2, 3] and ordem[0] == quem_sai
            assert [dupla(a) != dupla(b) for a, b in zip(ordem, ordem[1:])] == [True] * 3
            assert r.vez == (quem_sai if ganhou is None else ganhou)
        r.nova_mao()
    for i in range(0, 400, 4):
        assert sorted(comecou[i:i + 4]) == [0, 1, 2, 3]


# ---------- fora de hora ----------
def test_a_quinta_carta_nao_entra():
    r = RodaDoTruco()
    for _ in range(4):
        r.jogou()
    with pytest.raises(ForaDeHora):
        r.jogou()
    assert r.jogaram == 4


@pytest.mark.parametrize("cartas", range(4))
def test_vaza_incompleta_nao_fecha(cartas):
    r = RodaDoTruco(1)
    for _ in range(cartas):
        r.jogou()
    with pytest.raises(ForaDeHora):
        r.fechar_vaza(2)
    assert (r.sai, r.jogaram) == (1, cartas)


@pytest.mark.parametrize("ganhou", [-1, 4, "Ana"])
def test_quem_nao_esta_na_mesa_nao_leva_a_vaza(ganhou):
    r = RodaDoTruco(1)
    for _ in range(4):
        r.jogou()
    with pytest.raises(ValueError):
        r.fechar_vaza(ganhou)
    assert (r.sai, r.jogaram) == (1, 4)
