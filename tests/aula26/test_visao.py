"""Aula 26. O que cada um vê: a mão dele, e das outras só a quantidade."""
import pytest
from apoio import c, cs, fechadas, visiveis
from contrato import Visao

from baralho.truco import parceiro, visao_da_mao

MAOS = ["4♣ 5♥ 6♦", "7♥ K♠", "A♠ 2♦ 3♣", "7♦ J♥ Q♣"]


@pytest.fixture
def mesa():
    return {"maos": [cs(m) for m in MAOS], "na_mesa": [(1, c("3♥"))],
            "monte": cs("4♥ 4♠ 4♦ 5♣ 5♠"), "vira": cs("6♣")}


@pytest.mark.parametrize("j", range(4))
def test_cada_um_ve_a_propria_mao(mesa, j):
    v = visao_da_mao(j, 2, **mesa)
    assert isinstance(v, Visao) and v.jogador == j and v.vez == 2
    assert v.mao == tuple(cs(MAOS[j]))
    assert v.cartas_dos_outros == {k: len(mesa["maos"][k]) for k in range(4) if k != j}


@pytest.mark.parametrize("j", range(4))
def test_nenhuma_carta_dos_outros_aparece(mesa, j):
    v = visao_da_mao(j, 2, **mesa)
    texto = repr(v)
    for k in range(4):
        for carta in mesa["maos"][k]:
            assert (carta in visiveis(v)) == (k == j)
            assert k == j or repr(carta) not in texto


@pytest.mark.parametrize("j", range(4))
def test_o_parceiro_tambem_e_outro(mesa, j):
    v = visao_da_mao(j, 2, **mesa)
    assert not set(mesa["maos"][parceiro(j)]) & set(visiveis(v))
    assert v.cartas_dos_outros[parceiro(j)] == len(mesa["maos"][parceiro(j)])


def test_a_mesa_e_de_todos(mesa):
    for j in range(4):
        v = visao_da_mao(j, 2, **mesa)
        assert v.mesa["mesa"] == (c("3♥"),) and v.extras["jogou"] == (1,)
        assert v.mesa["vira"] == (c("6♣"),)


def test_o_monte_mostra_so_quantas_sao(mesa):
    v = visao_da_mao(0, 2, **mesa)
    assert v.mesa["monte"] == (None,) * 5
    assert fechadas(v) == 5 + 2 + 3 + 3


def test_as_cartas_da_mesa_ficam_na_ordem():
    v = visao_da_mao(0, 0, [[], [], [], []], [(2, c("3♥")), (3, c("4♣")), (0, c("K♦")), (1, c("3♥"))])
    assert v.mesa["mesa"] == tuple(cs("3♥ 4♣ K♦ 3♥")) and v.extras["jogou"] == (2, 3, 0, 1)
    assert v.mesa["monte"] == () and v.mesa["vira"] == ()


def test_a_visao_e_uma_copia(mesa):
    v = visao_da_mao(0, 2, **mesa)
    assert isinstance(v.mao, tuple)             # não dá para tirar uma carta por ela
    mesa["maos"][0].pop()
    mesa["maos"][1].clear()
    mesa["na_mesa"].append((2, c("A♠")))
    assert v.mao == tuple(cs(MAOS[0])) and v.cartas_dos_outros[1] == 2
    assert v.mesa["mesa"] == (c("3♥"),)


def test_olhar_nao_muda_a_mesa(mesa):
    antes = [list(m) for m in mesa["maos"]], list(mesa["na_mesa"]), list(mesa["monte"])
    for j in range(4):
        visao_da_mao(j, 2, **mesa)
    assert (mesa["maos"], mesa["na_mesa"], mesa["monte"]) == antes
