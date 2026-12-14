"""Aula 23. Os três percursos da árvore."""
from apoio import c, cs

from baralho.arvore import ArvoreDeBusca


def arvore(texto):
    a = ArvoreDeBusca()
    for carta in cs(texto):
        a.inserir(carta)
    return a


def test_em_ordem_pre_e_pos():
    a = arvore("7♥ 2♣ K♦ A♥ 9♠")
    assert a.em_ordem() == cs("2♣ A♥ 7♥ 9♠ K♦")
    assert a.pre_ordem() == cs("7♥ 2♣ A♥ K♦ 9♠")
    assert a.pos_ordem() == cs("A♥ 2♣ 9♠ K♦ 7♥")


def test_so_a_raiz():
    a = arvore("5♠")
    assert a.em_ordem() == a.pre_ordem() == a.pos_ordem() == [c("5♠")]
