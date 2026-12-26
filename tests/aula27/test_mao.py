"""Aula 27. Quem ganha a mão, a partir das vazas."""
from itertools import product

import pytest

from baralho.truco import vencedor_da_mao

E = None                                            # a vaza empatou


@pytest.mark.parametrize("resultados, esperado", [([0, 0], 0), ([1, 0, 1], 1), ([None, 1], 1),
                                                  ([0, None], 0), ([None, None, None], None),
                                                  ([0], "segue"), ([0, 1], "segue")])
def test_vencedor_da_mao(resultados, esperado):
    assert vencedor_da_mao(resultados) == esperado


@pytest.mark.parametrize("resultados", [[], [0], [1], [E], [0, 1], [1, 0], [E, E]])
def test_ainda_segue(resultados):
    assert vencedor_da_mao(resultados) == "segue"


# Todos os finais possíveis em que a dupla 0 ganha; os da dupla 1 são os mesmos, trocados.
FINAIS = [[0, 0], [0, E], [0, 1, 0], [0, 1, E], [1, 0, 0], [E, 0], [E, E, 0]]


@pytest.mark.parametrize("resultados", FINAIS)
def test_todos_os_finais(resultados):
    trocados = [r if r is None else 1 - r for r in resultados]
    assert vencedor_da_mao(resultados) == 0 and vencedor_da_mao(resultados) is not None
    assert vencedor_da_mao(trocados) == 1


def test_tres_empates_nao_e_o_mesmo_que_seguir():
    assert vencedor_da_mao([E, E, E]) is None
    assert vencedor_da_mao([E, E]) == "segue"


def test_toda_mao_acaba_em_tres_vazas():
    for vazas in product((0, 1, E), repeat=3):
        assert vencedor_da_mao(list(vazas[:1])) == "segue"
        assert vencedor_da_mao(list(vazas)) in (0, 1, None)


def test_a_lista_nao_muda():
    vazas = [0, 1, None]
    vencedor_da_mao(vazas)
    assert vazas == [0, 1, None]
