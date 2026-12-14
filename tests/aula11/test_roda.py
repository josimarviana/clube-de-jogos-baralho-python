"""Aula 11. A lista ligada: a roda de jogadores, nó por nó."""
import pytest

from baralho.roda import Roda


def test_inserir_e_percorrer():
    r = Roda()
    for nome in ("Ana", "Bia", "Caio"):
        r.inserir(nome)
    assert list(r) == ["Ana", "Bia", "Caio"] and len(r) == 3 and "Bia" in r
    r.remover("Bia")
    assert list(r) == ["Ana", "Caio"] and "Bia" not in r


def test_um_jogador():
    r = Roda()
    r.inserir("Ana")
    r.remover("Ana")
    assert list(r) == [] and len(r) == 0


def test_remover_quem_nao_esta():
    r = Roda()
    r.inserir("Ana")
    with pytest.raises(ValueError):
        r.remover("Duda")
