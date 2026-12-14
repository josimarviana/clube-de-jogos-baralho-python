"""Aula 20. Subconjuntos que somam 15: as capturas possíveis."""
from apoio import c, cs

from baralho.escopa import capturas, subconjuntos_que_somam


def test_duas_capturas_possiveis():
    mesa = cs("3♥ 5♣ 2♦ K♠")
    achadas = capturas(c("7♦"), mesa)                # falta 8
    assert sorted(map(set, achadas), key=len) == [{c("3♥"), c("5♣")}]
    achadas = capturas(c("3♣"), mesa)                # falta 12
    assert {frozenset(g) for g in achadas} == {frozenset(cs("2♦ K♠"))}
    achadas = capturas(c("5♦"), cs("3♥ 5♣ 2♦ K♠ 7♣"))   # falta 10
    assert {frozenset(g) for g in achadas} == {frozenset(cs("K♠")), frozenset(cs("3♥ 7♣")),
                                               frozenset(cs("3♥ 5♣ 2♦"))}


def test_carta_sozinha_soma_15():
    assert subconjuntos_que_somam(cs("K♠ 5♦"), 15) == [tuple(cs("K♠ 5♦"))]
    assert capturas(c("5♥"), cs("K♠")) == [tuple(cs("K♠"))]


def test_nenhuma_soma():
    assert capturas(c("A♥"), cs("2♣ 3♦")) == []
    assert subconjuntos_que_somam([], 15) == []
