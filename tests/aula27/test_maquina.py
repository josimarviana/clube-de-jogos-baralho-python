"""Aula 27. A máquina de estados do truco."""
import pytest

from baralho.truco import REGRAS, MaquinaDoTruco, Truco, TrucoInvalido, vencedor_da_mao


def test_truco_seis_nove_doze():
    m = MaquinaDoTruco(REGRAS["padrao"])
    assert m.valor == 1
    assert [m.pedir(0), m.pedir(1), m.pedir(0), m.pedir(1)] == [3, 6, 9, 12]
    m.aceitar(0)
    assert m.valor == 12 and not m.pode_pedir(0) and not m.pode_pedir(1)
    with pytest.raises(TrucoInvalido):
        m.pedir(0)


def test_quem_pediu_nao_pede_de_novo():
    m = MaquinaDoTruco(REGRAS["padrao"])
    m.pedir(0)
    with pytest.raises(TrucoInvalido):
        m.pedir(0)


def test_correr_vale_o_de_antes():
    m = MaquinaDoTruco(REGRAS["padrao"])
    m.pedir(0)
    m.aceitar(1)
    m.pedir(1)                     # seis
    assert m.correr(0) == 3


def test_mao_de_11():
    m = MaquinaDoTruco(REGRAS["padrao"], mao_de_onze=True)
    assert not m.pode_pedir(0)
    with pytest.raises(TrucoInvalido):
        m.pedir(1)


@pytest.mark.parametrize("nome", list(REGRAS))
def test_mao_de_11_no_jogo(nome):
    r = REGRAS[nome]
    t = Truco(r, 0)
    t.placar = [r.mao_de, 0]
    t._nova_mao()
    assert {j.tipo for j in t.jogadas_legais()} == {"aceitar", "correr"}
    assert t.vez() % 2 == 0


@pytest.mark.parametrize("resultados, esperado", [([0, 0], 0), ([1, 0, 1], 1), ([None, 1], 1),
                                                  ([0, None], 0), ([None, None, None], None),
                                                  ([0], "segue"), ([0, 1], "segue")])
def test_vencedor_da_mao(resultados, esperado):
    assert vencedor_da_mao(resultados) == esperado
