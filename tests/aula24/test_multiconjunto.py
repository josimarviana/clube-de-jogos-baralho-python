"""Aula 24. O multiconjunto: as cópias de cada carta nos dois baralhos do Buraco."""
import pytest
from apoio import c, cs

from baralho.multiconjunto import Multiconjunto


def test_contar_copias():
    m = Multiconjunto(cs("7♥ 7♥ 2♣"))
    assert m.contar(c("7♥")) == 2 and m.contar(c("2♣")) == 1 and m.contar(c("K♦")) == 0
    assert len(m) == 3 and c("2♣") in m
    m.remover(c("7♥"))
    assert m.contar(c("7♥")) == 1 and len(m) == 2


def test_os_quatro_coringas():
    m = Multiconjunto(cs("* * * *"))
    assert m.contar(c("*")) == 4
    with pytest.raises(ValueError):
        m.adicionar(c("*"))


def test_terceira_copia():
    m = Multiconjunto(cs("7♥ 7♥"))
    with pytest.raises(ValueError):
        m.adicionar(c("7♥"))


def test_remover_o_que_nao_tem():
    with pytest.raises(ValueError):
        Multiconjunto().remover(c("7♥"))
