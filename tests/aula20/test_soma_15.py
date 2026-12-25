"""Aula 20. Quais grupos da mesa somam 15 com a carta da mão."""
import random
import signal
from itertools import combinations

import pytest
from apoio import c, cs

from baralho.cartas import novo_baralho
from baralho.escopa import capturas, soma_na_escopa, subconjuntos_que_somam

MESA_DO_BRUNO = "K♠ 3♣ 7♦ 2♠ A♥ 6♣"
MESA_DA_CARLA = "A♣ J♥ 2♠ K♦ A♥ 4♣"


@pytest.fixture(autouse=True)
def no_maximo_dois_segundos():
    """Falha em vez de travar: sem desistir no meio, as 40 cartas levariam mais de um dia.

    Vale para todos os testes deste arquivo. No Windows, que não tem o SIGALRM, roda sem a proteção."""
    if not hasattr(signal, "SIGALRM"):
        yield
        return

    def estourou(*_):
        raise AssertionError("mais de 2 s: a função desiste quando a soma passa?")

    antigo = signal.signal(signal.SIGALRM, estourou)
    signal.alarm(2)
    try:
        yield
    finally:
        signal.alarm(0)
        signal.signal(signal.SIGALRM, antigo)


def mesa_ao_acaso(semente, quantas):
    return random.Random(semente).sample(novo_baralho(40), quantas)


def conjuntos(grupos):
    """Os grupos sem olhar a ordem, conferindo que nenhum veio duas vezes."""
    vistos = {frozenset(g) for g in grupos}
    assert len(vistos) == len(grupos), "há grupo repetido"
    return vistos


def esperados(*textos):
    return {frozenset(cs(t)) for t in textos}


def pelo_combinations(mesa, alvo):
    """O jeito que olha todos os grupos, para comparar."""
    return {frozenset(g) for tamanho in range(1, len(mesa) + 1)
            for g in combinations(mesa, tamanho) if soma_na_escopa(list(g)) == alvo}


# ---- normais ----

@pytest.mark.parametrize("carta, levadas", [
    ("5♥", ["K♠", "3♣ 7♦", "3♣ A♥ 6♣", "7♦ 2♠ A♥"]),
    ("Q♥", ["7♦", "A♥ 6♣"]),
    ("K♦", ["3♣ 2♠"]),
    ("4♥", ["K♠ A♥", "3♣ 7♦ A♥", "3♣ 2♠ 6♣"]),
])
def test_o_que_cada_carta_leva(carta, levadas):
    assert conjuntos(capturas(c(carta), cs(MESA_DO_BRUNO))) == esperados(*levadas)


def test_as_quatro_cartas_que_a_carla_levou():
    assert conjuntos(capturas(c("7♦"), cs(MESA_DA_CARLA))) == esperados("A♣ 2♠ A♥ 4♣")


def test_levar_a_mesa_inteira():
    assert conjuntos(capturas(c("5♦"), cs("3♥ 5♣ 2♦"))) == esperados("3♥ 5♣ 2♦")


def test_outra_soma():
    assert conjuntos(capturas(c("K♣"), cs(MESA_DO_BRUNO), soma=21)) == esperados("K♠ A♥", "3♣ 7♦ A♥", "3♣ 2♠ 6♣")


@pytest.mark.parametrize("semente", range(5))
@pytest.mark.parametrize("alvo", [5, 10, 14])
def test_bate_com_a_lista_de_todos_os_grupos(semente, alvo):
    mesa = mesa_ao_acaso(semente, 9)
    assert conjuntos(subconjuntos_que_somam(mesa, alvo)) == pelo_combinations(mesa, alvo)


def test_nao_depende_da_ordem_da_mesa():
    mesa = mesa_ao_acaso(20, 10)
    assert conjuntos(subconjuntos_que_somam(mesa, 10)) == conjuntos(subconjuntos_que_somam(mesa[::-1], 10))


# ---- limites ----

def test_mesa_vazia():
    assert subconjuntos_que_somam([], 15) == []
    assert capturas(c("7♦"), []) == []


def test_uma_carta_so():
    assert conjuntos(capturas(c("5♥"), cs("K♠"))) == esperados("K♠")


def test_nenhum_grupo_soma():
    assert capturas(c("A♥"), cs("2♣ 3♦")) == []


def test_cartas_de_mesmo_valor_formam_grupos_diferentes():
    assert conjuntos(subconjuntos_que_somam(cs("5♥ 5♣ 5♠"), 10)) == esperados("5♥ 5♣", "5♥ 5♠", "5♣ 5♠")


def test_a_ultima_carta_da_mesa_tambem_conta():
    assert conjuntos(subconjuntos_que_somam(cs("K♠ 2♣ 3♦"), 5)) == esperados("2♣ 3♦")


@pytest.mark.parametrize("alvo", [0, -3])
def test_o_grupo_vazio_nao_e_captura(alvo):
    assert subconjuntos_que_somam(cs(MESA_DO_BRUNO), alvo) == []


def test_as_quarenta_cartas():
    baralho = novo_baralho(40)
    grupos = subconjuntos_que_somam(baralho, 10)
    assert len(conjuntos(grupos)) == 1702
    assert all(soma_na_escopa(list(g)) == 10 for g in grupos)


def test_a_mesa_continua_como_estava():
    mesa = cs(MESA_DO_BRUNO)
    capturas(c("5♥"), mesa)
    assert mesa == cs(MESA_DO_BRUNO)


# ---- inválidos ----

def test_a_carta_da_mao_fora_do_baralho_de_40():
    with pytest.raises(ValueError):
        capturas(c("9♥"), cs(MESA_DO_BRUNO))


@pytest.mark.parametrize("mesa", ["8♣ 3♣ 2♠", "K♠ 3♣ 9♥"])
def test_a_mesa_com_carta_fora_do_baralho_de_40(mesa):
    with pytest.raises(ValueError):
        capturas(c("5♥"), cs(mesa))
