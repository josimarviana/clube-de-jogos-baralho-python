"""Aula 27. Quem ganha a mão, a partir das vazas."""
import pytest

from baralho.truco import vencedor_da_mao


@pytest.mark.parametrize("resultados, esperado", [([0, 0], 0), ([1, 0, 1], 1), ([None, 1], 1),
                                                  ([0, None], 0), ([None, None, None], None),
                                                  ([0], "segue"), ([0, 1], "segue")])
def test_vencedor_da_mao(resultados, esperado):
    assert vencedor_da_mao(resultados) == esperado
