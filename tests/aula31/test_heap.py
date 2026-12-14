"""Aula 31. O heap: as melhores mãos primeiro."""
import pytest
from apoio import cs

from baralho.poquer import HeapDeMaos, HeapVazio, os_melhores

MAOS = {"Ana": cs("3♥ 3♠ 8♦ J♣ K♥"), "Bia": cs("Q♣ Q♦ Q♥ Q♠ 3♣"), "Caio": cs("2♥ 6♥ 9♥ J♥ K♥"),
        "Duda": cs("2♣ 6♣ 9♦ J♠ K♦"), "Eva": cs("7♥ 7♠ 7♦ 2♣ 2♥")}


def test_os_3_melhores():
    assert os_melhores(MAOS, 3) == ["Bia", "Eva", "Caio"]


def test_tirar_em_ordem():
    heap = HeapDeMaos()
    for nome, mao in MAOS.items():
        heap.inserir(nome, mao)
    assert [heap.tirar()[0] for _ in range(5)] == ["Bia", "Eva", "Caio", "Ana", "Duda"]


def test_heap_vazio():
    assert len(HeapDeMaos()) == 0 and os_melhores({}, 3) == []


def test_tirar_de_heap_vazio():
    with pytest.raises(HeapVazio):
        HeapDeMaos().tirar()
    with pytest.raises(IndexError):
        HeapDeMaos().tirar()
