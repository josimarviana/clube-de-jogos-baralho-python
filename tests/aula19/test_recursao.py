"""Aula 19. Recursão: a soma de um grupo e quantos grupos a mesa forma."""
import random
import signal
from itertools import combinations

import pytest
from apoio import c, cs

from baralho.cartas import novo_baralho
from baralho.escopa import contar_combinacoes, soma_na_escopa, valor_na_escopa

MESA_DA_CARLA = "A♣ J♥ 2♠ K♦ A♥ 4♣"


@pytest.fixture(autouse=True)
def no_maximo_dois_segundos():
    """Falha em vez de travar: com duas chamadas por carta, 40 cartas levariam mais de um dia.

    Vale para todos os testes deste arquivo. No Windows, que não tem o SIGALRM, roda sem a proteção."""
    if not hasattr(signal, "SIGALRM"):
        yield
        return

    def estourou(*_):
        raise AssertionError("mais de 2 s: quantas chamadas a função faz por carta?")

    antigo = signal.signal(signal.SIGALRM, estourou)
    signal.alarm(2)
    try:
        yield
    finally:
        signal.alarm(0)
        signal.signal(signal.SIGALRM, antigo)


def mesa_ao_acaso(semente, quantas):
    return random.Random(semente).sample(novo_baralho(40), quantas)


# ---- normais ----

@pytest.mark.parametrize("texto, valor", [("A♣", 1), ("2♥", 2), ("7♦", 7), ("Q♥", 8), ("J♠", 9), ("K♣", 10)])
def test_valor_na_escopa(texto, valor):
    assert valor_na_escopa(c(texto)) == valor


@pytest.mark.parametrize("cartas, total", [("A♣ 2♠ A♥ 4♣", 8), ("7♦ A♣ 2♠ A♥ 4♣", 15), (MESA_DA_CARLA, 27)])
def test_soma_das_cartas(cartas, total):
    assert soma_na_escopa(cs(cartas)) == total


@pytest.mark.parametrize("mesa, grupos", [("5♥ K♣", 3), ("A♥ 2♣ 3♦", 7), ("A♥ 2♣ 3♦ 4♠", 15),
                                          (MESA_DA_CARLA, 63)])
def test_quantos_grupos_a_mesa_forma(mesa, grupos):
    assert contar_combinacoes(cs(mesa)) == grupos


@pytest.mark.parametrize("quantas", [5, 8, 10])
def test_a_conta_bate_com_a_lista_de_grupos(quantas):
    mesa = mesa_ao_acaso(quantas, quantas)
    listados = [g for tamanho in range(1, quantas + 1) for g in combinations(mesa, tamanho)]
    assert contar_combinacoes(mesa) == len(listados)


def test_uma_carta_a_mais_dobra_os_grupos_e_soma_um():
    mesa = mesa_ao_acaso(19, 12)
    assert contar_combinacoes(mesa) == 2 * contar_combinacoes(mesa[1:]) + 1


# ---- limites ----

def test_mesa_vazia_soma_zero():
    assert soma_na_escopa([]) == 0


def test_mesa_vazia_nao_tem_grupo():
    assert contar_combinacoes([]) == 0


def test_uma_carta_so():
    assert soma_na_escopa(cs("K♦")) == 10
    assert contar_combinacoes(cs("K♦")) == 1


def test_a_soma_do_baralho_inteiro():
    assert soma_na_escopa(novo_baralho(40)) == 220


def test_a_soma_nao_depende_da_ordem():
    mesa = mesa_ao_acaso(7, 10)
    assert soma_na_escopa(mesa) == soma_na_escopa(mesa[::-1])


def test_as_quarenta_cartas_saem_na_hora():
    assert contar_combinacoes(novo_baralho(40)) == 1_099_511_627_775


def test_a_mesa_continua_como_estava():
    mesa = cs(MESA_DA_CARLA)
    soma_na_escopa(mesa)
    contar_combinacoes(mesa)
    assert mesa == cs(MESA_DA_CARLA)


# ---- inválidos ----

@pytest.mark.parametrize("texto", ["8♣", "9♥", "10♠"])
def test_carta_fora_do_baralho_de_40(texto):
    with pytest.raises(ValueError):
        valor_na_escopa(c(texto))


@pytest.mark.parametrize("cartas", ["9♥ A♣ 2♠", "A♣ 2♠ 9♥"])
def test_a_soma_recusa_a_carta_de_fora(cartas):
    with pytest.raises(ValueError):
        soma_na_escopa(cs(cartas))
