"""Aula 12. A lista circular: o último aponta para o primeiro, e a vez gira sem if.

Os testes olham para dentro da roda pelo _ultimo (o nó de quem joga por último na volta)
e conferem o iterador: cada for pede um novo, e ele para depois de uma volta.
"""
import signal

import pytest

from baralho.roda import RodaCircular, RodaVazia


@pytest.fixture(autouse=True)
def no_maximo_dois_segundos():
    """Falha em vez de travar: numa roda circular, um laço sem saída nunca termina.

    Vale para todos os testes deste arquivo. No Windows, que não tem o SIGALRM, roda sem a proteção."""
    if not hasattr(signal, "SIGALRM"):
        yield
        return

    def estourou(*_):
        raise AssertionError("mais de 2 s: um laço que não sai da roda?")

    antigo = signal.signal(signal.SIGALRM, estourou)
    signal.alarm(2)
    try:
        yield
    finally:
        signal.alarm(0)
        signal.signal(signal.SIGALRM, antigo)


def roda(texto=""):
    """roda("Ana Bruno Carla"): a vez começa com o primeiro."""
    return RodaCircular(texto.split())


def volta(r):
    """Os valores seguindo as setas a partir de quem tem a vez, sem usar o __iter__."""
    if r._ultimo is None:
        return []
    saida, no = [], r._ultimo.proximo
    for _ in range(len(r)):
        saida.append(no.valor)
        no = no.proximo
    assert no is r._ultimo.proximo, "depois de uma volta, as setas voltam a quem tem a vez"
    return saida


# ---------- normais ----------

def test_a_vez_gira_sem_fim():
    r = roda("Ana Bruno Carla")
    assert r.atual == "Ana"
    assert [r.avancar() for _ in range(4)] == ["Bruno", "Carla", "Ana", "Bruno"]
    assert list(r) == ["Bruno", "Carla", "Ana"] and len(r) == 3


def test_o_ultimo_aponta_para_o_primeiro():
    r = roda("Ana Bruno Carla")
    assert r._ultimo.valor == "Carla", "o _ultimo é quem joga por último na volta"
    assert r._ultimo.proximo.valor == "Ana", "e a seta dele aponta para quem tem a vez"
    assert r._ultimo.proximo.proximo.proximo is r._ultimo, "três setas fecham o círculo"
    assert volta(r) == ["Ana", "Bruno", "Carla"]


def test_inserir_entra_no_fim_da_volta():
    r = roda("Ana Bruno Carla")
    r.avancar()                                  # a vez é do Bruno
    r.inserir("professor")
    assert r.atual == "Bruno", "quem chega não pega a vez"
    assert volta(r) == ["Bruno", "Carla", "Ana", "professor"]
    assert r._ultimo.valor == "professor" and len(r) == 4


def test_sair_da_roda_na_sua_vez():
    r = roda("Ana Bruno Carla")
    r.avancar()
    r.remover("Bruno")
    assert r.atual == "Carla", "a vez passa a quem vinha depois"
    assert volta(r) == ["Carla", "Ana"] and len(r) == 2


def test_cada_for_pede_um_iterador_novo():
    r = roda("Ana Bruno Carla")
    a, b = iter(r), iter(r)
    assert a is not b and a is not r, "a roda não é o próprio iterador"
    assert iter(a) is a, "o iterador devolve a si mesmo"
    assert next(a) == "Ana" and next(a) == "Bruno"
    assert next(b) == "Ana", "cada iterador anda sozinho"


def test_for_dentro_de_for():
    r = roda("Ana Bruno Carla")
    pares = [(x, y) for x in r for y in r if x != y]
    assert len(pares) == 6
    assert ("Carla", "Ana") in pares and ("Ana", "Carla") in pares


# ---------- limites ----------

def test_remover_o_ultimo_da_volta():
    r = roda("Ana Bruno Carla")
    bruno = r._ultimo.proximo.proximo
    r.remover("Carla")
    assert r._ultimo is bruno, "o _ultimo volta para o nó do Bruno"
    assert r._ultimo.proximo.valor == "Ana" and r.atual == "Ana"
    r.inserir("professor")
    assert volta(r) == ["Ana", "Bruno", "professor"]


def test_um_jogador_aponta_para_ele_mesmo():
    r = roda("Ana")
    assert r._ultimo.proximo is r._ultimo
    assert r.avancar() == "Ana" and r.avancar() == "Ana"
    r.remover("Ana")
    assert len(r) == 0 and list(r) == [] and r._ultimo is None
    r.inserir("Bruno")
    assert r.atual == "Bruno" and r._ultimo.proximo is r._ultimo


def test_o_iterador_para_depois_de_uma_volta():
    r = roda("Ana Bruno Carla")
    it = iter(r)
    assert [next(it) for _ in range(3)] == ["Ana", "Bruno", "Carla"]
    with pytest.raises(StopIteration):
        next(it)
    with pytest.raises(StopIteration):
        next(it)                             # e continua parado


def test_mil_jogadores_e_uma_volta_inteira():
    r = RodaCircular(range(1000))
    for _ in range(1000):
        r.avancar()
    assert r.atual == 0, "mil passos de vez voltam ao primeiro"
    assert list(r) == list(range(1000)) and len(r) == 1000


# ---------- inválidos ----------

def test_roda_vazia():
    r = RodaCircular()
    with pytest.raises(RodaVazia):
        r.avancar()
    with pytest.raises(RodaVazia):
        r.atual
    with pytest.raises(RodaVazia):
        r.remover("Ana")
    with pytest.raises(StopIteration):
        next(iter(r))


def test_remover_quem_nao_esta_nao_mexe_na_roda():
    r = roda("Ana Bruno Carla")
    with pytest.raises(ValueError):
        r.remover("professor")
    assert r.atual == "Ana" and volta(r) == ["Ana", "Bruno", "Carla"] and len(r) == 3


def test_remover_duas_vezes():
    r = roda("Ana Bruno Carla")
    r.remover("Bruno")
    with pytest.raises(ValueError):
        r.remover("Bruno")
    assert volta(r) == ["Ana", "Carla"] and len(r) == 2
