"""Aula 16. Achar a carta: a busca binária e a primeira posição dos empatados."""
import random
import signal

import pytest
from apoio import c, cs

from baralho.busca import busca_binaria, primeira_posicao
from baralho.cartas import novo_baralho
from baralho.ordenacao import chave_da_carta, chave_por_valor

DUAS = pytest.mark.parametrize("procurar", [busca_binaria, primeira_posicao])

# (quem, pontos), do ranking: mais pontos primeiro
RANKING = [("Carla", 100), ("Ana", 100), ("Bruno", 100), ("Ana", 90), ("Carla", 73),
           ("Bruno", 73), ("Ana", 73), ("Carla", 60), ("Bruno", 40)]


@pytest.fixture(autouse=True)
def no_maximo_dois_segundos():
    """Falha em vez de travar: se baixo e alto não se aproximam, o laço nunca termina.

    Vale para todos os testes deste arquivo. No Windows, que não tem o SIGALRM, roda sem a proteção."""
    if not hasattr(signal, "SIGALRM"):
        yield
        return

    def estourou(*_):
        raise AssertionError("mais de 2 s: o pedaço da lista parou de diminuir?")

    antigo = signal.signal(signal.SIGALRM, estourou)
    signal.alarm(2)
    try:
        yield
    finally:
        signal.alarm(0)
        signal.signal(signal.SIGALRM, antigo)


def mais_pontos(linha):
    return -linha[1]


def o_proprio(x):
    return x


@pytest.fixture
def baralho():
    return sorted(novo_baralho(), key=chave_da_carta)


def olhadas(procurar, lista, item):
    """Quantos itens da lista a busca olhou: as chamadas da chave, menos a do item."""
    vezes = -1

    def key(x):
        nonlocal vezes
        vezes += 1
        return x

    procurar(lista, item, key=key)
    return vezes


# ---------- normais ----------

@DUAS
def test_achar_cada_carta_do_baralho(procurar, baralho):
    assert procurar(baralho, c("7♠")) == 32
    for posicao, carta in enumerate(baralho):
        assert procurar(baralho, carta) == posicao


@DUAS
def test_na_mao_arrumada_por_valor(procurar):
    mao = cs("A♠ 2♠ 7♣ 7♠ 7♦ 9♥ 10♥ J♥ Q♥")
    assert procurar(mao, c("7♠"), key=chave_por_valor) == 3
    assert procurar(mao, c("Q♥"), key=chave_por_valor) == 8


def test_a_busca_para_num_dos_empatados():
    posicao = busca_binaria(RANKING, ("?", 73), key=mais_pontos)
    assert RANKING[posicao][1] == 73


@pytest.mark.parametrize("pontos, lugar", [(100, 1), (90, 4), (73, 5), (60, 8), (40, 9)])
def test_o_lugar_no_ranking(pontos, lugar):
    assert primeira_posicao(RANKING, ("?", pontos), key=mais_pontos) + 1 == lugar


@DUAS
def test_a_lista_nao_muda(procurar, baralho):
    antes = list(baralho)
    procurar(baralho, c("7♥"))
    assert baralho == antes


def test_igual_a_contar_um_por_um():
    rng = random.Random(16)
    for _ in range(200):
        lista = sorted(rng.randint(0, 20) for _ in range(rng.randint(0, 40)))
        alvo = rng.randint(-1, 21)
        assert primeira_posicao(lista, alvo, key=o_proprio) == sum(x < alvo for x in lista)


# ---------- limites ----------

@DUAS
def test_a_primeira_e_a_ultima(procurar, baralho):
    assert procurar(baralho, baralho[0]) == 0
    assert procurar(baralho, baralho[-1]) == 51


@DUAS
def test_lista_de_uma_e_de_duas_cartas(procurar):
    assert procurar(cs("5♠"), c("5♠")) == 0
    assert [procurar(cs("2♣ 5♠"), carta) for carta in cs("2♣ 5♠")] == [0, 1]


def test_todos_empatados():
    assert primeira_posicao([7] * 300, 7, key=o_proprio) == 0


def test_onde_a_carta_entraria():
    mao = cs("7♣ 9♥ J♥ 2♠")
    assert primeira_posicao(mao, c("10♥")) == 2
    assert primeira_posicao(mao, c("A♣")) == 0, "antes de todas"
    assert primeira_posicao(mao, c("K♦")) == 4, "depois de todas"
    assert primeira_posicao([], c("K♦")) == 0


@DUAS
@pytest.mark.parametrize("n, limite", [(52, 6), (1_024, 11), (7_840, 13)])
def test_o_custo_e_log_n(procurar, n, limite):
    lista = list(range(n))
    assert max(olhadas(procurar, lista, item) for item in lista) <= limite


# ---------- inválidos ----------

@pytest.mark.parametrize("texto", ["2♣ 5♥ 9♠", "7♥", "2♣ 5♥", ""])
def test_carta_que_nao_esta(texto):
    ausente = c("8♥")
    with pytest.raises(ValueError):
        busca_binaria(cs(texto), ausente)


@DUAS
def test_chaves_que_nao_se_comparam(procurar):
    with pytest.raises(TypeError):
        procurar([3, 7, 9], "K", key=o_proprio)
