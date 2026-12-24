"""Aula 17. Contar os valores da mão com um Counter."""
from apoio import cs

from baralho.busca import contar_valores, trincas_possiveis


def test_contar_valores():
    mao = cs("7♥ 7♠ 7♣ K♦ K♣ *")
    assert contar_valores(mao) == {"7": 3, "K": 2}
    assert trincas_possiveis(mao) == ["7"]
