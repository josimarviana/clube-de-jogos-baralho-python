"""Aula 15. Dividir para ordenar: juntar, merge sort e quicksort."""
import random

import pytest
from apoio import cs

from baralho.cartas import novo_baralho
from baralho.ordenacao import chave_da_carta, chave_por_valor, juntar, merge_sort, quick_sort

DOIS = pytest.mark.parametrize("ordenar", [merge_sort, quick_sort])

# (quem, pontos), na ordem em que as partidas aconteceram
NOITES = [("Ana", 40), ("Carla", 90), ("Bruno", 30), ("Ana", 70),
          ("Bruno", 90), ("Carla", 20), ("Ana", 60), ("Bruno", 50)]


def mais_pontos(linha):
    return -linha[1]


def contar(ordenar, lista):
    """Quantas vezes a chave foi chamada: o custo, sem relógio."""
    vezes = 0

    def key(x):
        nonlocal vezes
        vezes += 1
        return x

    assert ordenar(lista, key=key) == sorted(lista)
    return vezes


# ---------- normais ----------

def test_juntar_duas_metades_arrumadas():
    esquerda, direita = cs("7♣ 10♥ J♥ 2♠"), cs("9♥ Q♥ A♠ 7♠ 7♦")
    assert juntar(esquerda, direita) == cs("7♣ 9♥ 10♥ J♥ Q♥ A♠ 2♠ 7♠ 7♦")
    assert len(esquerda) == 4 and len(direita) == 5, "as duas metades não mudam"


@DOIS
def test_o_ranking_das_noites(ordenar):
    pontos = [p for _, p in ordenar(NOITES, key=mais_pontos)]
    assert pontos == [90, 90, 70, 60, 50, 40, 30, 20]


@DOIS
def test_a_mao_por_naipe_e_por_valor(ordenar):
    mao = cs("10♥ 7♣ J♥ 2♠ 9♥ 7♦ A♠ 7♠ Q♥")
    assert ordenar(mao) == cs("7♣ 9♥ 10♥ J♥ Q♥ A♠ 2♠ 7♠ 7♦"), "sem key, por naipe"
    assert ordenar(mao, key=chave_por_valor) == cs("A♠ 2♠ 7♣ 7♠ 7♦ 9♥ 10♥ J♥ Q♥")


@DOIS
def test_devolve_uma_lista_nova(ordenar):
    mao = cs("K♥ 2♣ 10♦ A♥")
    ordenar(mao)
    assert mao == cs("K♥ 2♣ 10♦ A♥"), "a lista recebida não muda"
    uma = cs("5♠")
    assert ordenar(uma) == uma and ordenar(uma) is not uma


@DOIS
def test_igual_ao_sorted(ordenar):
    rng = random.Random(15)
    for _ in range(60):
        cartas = rng.sample(novo_baralho(baralhos=2, coringas=2), k=rng.randint(0, 60))
        for key in (chave_da_carta, chave_por_valor):
            assert ordenar(cartas, key=key) == sorted(cartas, key=key)


# ---------- limites ----------

def test_juntar_com_um_lado_vazio():
    assert juntar([], []) == []
    assert juntar(cs("A♣ 2♣"), []) == juntar([], cs("A♣ 2♣")) == cs("A♣ 2♣")
    assert juntar(cs("K♦"), cs("A♣ 2♣ 3♣")) == cs("A♣ 2♣ 3♣ K♦"), "sobra um lado inteiro"


@DOIS
def test_vazia_uma_e_duas_cartas(ordenar):
    assert ordenar([]) == []
    assert ordenar(cs("5♠")) == cs("5♠")
    assert ordenar(cs("5♠ 2♣")) == ordenar(cs("2♣ 5♠")) == cs("2♣ 5♠")


def test_no_empate_quem_fez_primeiro_fica_na_frente():
    ranking = merge_sort(NOITES, key=mais_pontos)
    assert ranking[:2] == [("Carla", 90), ("Bruno", 90)], "o merge sort tem de ser estável"


@DOIS
def test_todos_empatados(ordenar):
    assert ordenar([7] * 300, key=lambda x: x) == [7] * 300


@DOIS
@pytest.mark.parametrize("forma", ["embaralhada", "em-ordem", "ao-contrario"])
def test_o_custo_e_n_log_n(ordenar, forma):
    lista = list(range(1024))
    if forma == "embaralhada":
        random.Random(15).shuffle(lista)
    elif forma == "ao-contrario":
        lista.reverse()
    assert contar(ordenar, lista) <= 4 * 1024 * 10, "a inserção passaria de 500 mil"


# ---------- inválidos ----------

@DOIS
def test_chave_que_nao_e_funcao(ordenar):
    with pytest.raises(TypeError):
        ordenar(cs("5♠ 2♣"), key="valor")


@DOIS
def test_itens_que_nao_se_comparam(ordenar):
    with pytest.raises(TypeError):
        ordenar([3, "K", 7], key=lambda x: x)
