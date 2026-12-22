"""Aula 11. A lista encadeada simples: a roda do Burro, nó por nó.

Os testes olham para dentro da roda, pelo inicio e pelo _fim: nesta aula, o "como" é o assunto.
"""
import pytest

from baralho.roda import Roda


def roda(texto=""):
    """roda("Ana Bruno Carla"): insere na ordem, cada um no fim."""
    r = Roda()
    for nome in texto.split():
        r.inserir(nome)
    return r


def nos(r):
    """Os valores seguindo as setas a partir do inicio, sem usar o __iter__."""
    saida, no = [], r.inicio
    while no is not None:
        saida.append(no.valor)
        no = no.proximo
    return saida


# ---------- normais ----------

def test_inserir_e_percorrer():
    r = roda("Ana Bruno Carla")
    assert list(r) == ["Ana", "Bruno", "Carla"]
    assert len(r) == 3
    assert "Bruno" in r and "professor" not in r


def test_cada_no_aponta_para_o_proximo():
    r = roda("Ana Bruno Carla")
    no = r.inicio
    assert no.valor == "Ana"
    assert no.proximo.valor == "Bruno"
    assert no.proximo.proximo.valor == "Carla"
    assert no.proximo.proximo.proximo is None
    assert r._fim is no.proximo.proximo, "o _fim é o nó da Carla"


def test_remover_o_primeiro():
    r = roda("Ana Bruno Carla")
    bruno = r.inicio.proximo
    r.remover("Ana")
    assert r.inicio is bruno, "o inicio passa para o nó do Bruno"
    assert nos(r) == ["Bruno", "Carla"] and len(r) == 2


def test_remover_o_do_meio_nao_mexe_nos_outros_nos():
    r = roda("Ana Bruno Carla")
    ana, carla = r.inicio, r.inicio.proximo.proximo
    r.remover("Bruno")
    assert r.inicio is ana and ana.proximo is carla, "a Ana passa a apontar para a Carla"
    assert nos(r) == ["Ana", "Carla"] and len(r) == 2


def test_in_nao_mexe_na_roda():
    r = roda("Ana Bruno Carla")
    assert "Carla" in r and "Carla" in r
    assert nos(r) == ["Ana", "Bruno", "Carla"] and len(r) == 3


# ---------- limites ----------

def test_remover_o_ultimo_e_inserir_de_novo():
    r = roda("Ana Bruno Carla")
    r.remover("Carla")
    assert r._fim is r.inicio.proximo, "o _fim volta para o nó do Bruno"
    assert r._fim.proximo is None
    r.inserir("professor")
    assert nos(r) == ["Ana", "Bruno", "professor"] and len(r) == 3


def test_um_jogador():
    r = roda("Ana")
    assert r.inicio is r._fim
    r.remover("Ana")
    assert r.inicio is None and r._fim is None
    assert list(r) == [] and len(r) == 0
    r.inserir("Bruno")
    assert nos(r) == ["Bruno"] and r.inicio is r._fim


def test_roda_vazia():
    r = Roda()
    assert r.inicio is None and r._fim is None
    assert list(r) == [] and len(r) == 0 and "Ana" not in r


def test_dez_mil_jogadores_e_o_fim_sem_percorrer():
    r = Roda()
    for i in range(10_000):
        r.inserir(i)
    assert len(r) == 10_000
    assert r._fim.valor == 9_999 and r._fim.proximo is None
    assert list(r) == list(range(10_000))


# ---------- inválidos ----------

def test_remover_quem_nao_esta():
    r = roda("Ana Bruno")
    with pytest.raises(ValueError):
        r.remover("Carla")


def test_remover_da_roda_vazia():
    with pytest.raises(ValueError):
        Roda().remover("Ana")


def test_o_erro_nao_mexe_na_roda():
    r = roda("Ana Bruno Carla")
    with pytest.raises(ValueError):
        r.remover("professor")
    assert nos(r) == ["Ana", "Bruno", "Carla"] and len(r) == 3
    assert r._fim.valor == "Carla"
