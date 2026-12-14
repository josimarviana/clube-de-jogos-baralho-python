"""Aula 12. A lista circular: a vez que gira."""
import pytest

from baralho.roda import RodaCircular, RodaVazia


def test_a_vez_gira():
    r = RodaCircular(["Ana", "Bia", "Caio"])
    assert r.atual == "Ana"
    assert [r.avancar() for _ in range(4)] == ["Bia", "Caio", "Ana", "Bia"]
    assert list(r) == ["Bia", "Caio", "Ana"]


def test_sair_da_roda_na_sua_vez():
    r = RodaCircular(["Ana", "Bia", "Caio"])
    r.avancar()
    r.remover("Bia")
    assert r.atual == "Caio" and list(r) == ["Caio", "Ana"]


def test_o_ultimo_jogador():
    r = RodaCircular(["Ana"])
    assert r.avancar() == "Ana"
    r.remover("Ana")
    assert len(r) == 0 and list(r) == []


def test_lista_vazia():
    r = RodaCircular()
    with pytest.raises(RodaVazia):
        r.avancar()
    with pytest.raises(RodaVazia):
        r.atual
    with pytest.raises(RodaVazia):
        r.remover("Ana")
