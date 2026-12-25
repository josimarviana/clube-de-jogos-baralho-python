"""Aula 23. Andar pela árvore: os três percursos, a remoção e o equilíbrio."""
import random

import pytest
from apoio import c, cs

from baralho.arvore import ArvoreDeBusca
from baralho.cartas import novo_baralho
from baralho.ordenacao import chave_da_carta, chave_por_valor

# A mesa retomada, na ordem em que o Bruno digitou. O 8♠ é a raiz, com dois filhos.
MESA = "8♠ 5♥ 2♦ 4♥ 7♥ 10♠ 3♦ 6♥ 9♠ J♠ 4♦"
EM_ORDEM = "4♥ 5♥ 6♥ 7♥ 8♠ 9♠ 10♠ J♠ 2♦ 3♦ 4♦"


def arvore(texto, **opcoes):
    a = ArvoreDeBusca(**opcoes)
    for carta in cs(texto):
        a.inserir(carta)
    return a


def cartas_dos_nos(no):
    """As cartas em ordem, lidas nó por nó, sem usar o em_ordem."""
    if no is None:
        return []
    return cartas_dos_nos(no.esquerda) + [no.valor] + cartas_dos_nos(no.direita)


def confere(a, esperadas):
    """A regra vale para todos os nós, ninguém se perdeu e o tamanho está certo."""
    assert cartas_dos_nos(a.raiz) == sorted(esperadas, key=chave_da_carta)
    assert len(a) == len(esperadas)
    assert all(carta in a for carta in esperadas)


# ---------- percursos: normais ----------
def test_em_ordem_pre_e_pos():
    a = arvore("7♥ 2♣ K♦ A♥ 9♠")
    assert a.em_ordem() == cs("2♣ A♥ 7♥ 9♠ K♦")
    assert a.pre_ordem() == cs("7♥ 2♣ A♥ K♦ 9♠")
    assert a.pos_ordem() == cs("A♥ 2♣ 9♠ K♦ 7♥")


def test_os_tres_percursos_da_mesa():
    a = arvore(MESA)
    assert a.em_ordem() == cs(EM_ORDEM)
    assert a.pre_ordem() == cs("8♠ 5♥ 4♥ 7♥ 6♥ 2♦ 10♠ 9♠ J♠ 3♦ 4♦")
    assert a.pos_ordem() == cs("4♥ 6♥ 7♥ 5♥ 9♠ J♠ 10♠ 4♦ 3♦ 2♦ 8♠")


def test_a_pre_ordem_refaz_a_mesma_arvore():
    a = arvore(MESA)
    copia = ArvoreDeBusca()
    for carta in a.pre_ordem():
        copia.inserir(carta)
    assert copia.pre_ordem() == a.pre_ordem() and copia.altura() == a.altura()


def test_em_ordem_segue_a_key():
    a = arvore("6♥ 4♥ 9♠ 6♦", key=chave_por_valor)
    assert a.em_ordem() == cs("4♥ 6♥ 6♦ 9♠")


# ---------- percursos: limites ----------
def test_percursos_da_arvore_vazia():
    a = ArvoreDeBusca()
    assert a.em_ordem() == a.pre_ordem() == a.pos_ordem() == []


def test_so_a_raiz():
    a = arvore("5♠")
    assert a.em_ordem() == a.pre_ordem() == a.pos_ordem() == [c("5♠")]


def test_mexer_na_lista_nao_mexe_na_arvore():
    a = arvore(MESA)
    a.em_ordem().clear()
    assert a.em_ordem() == cs(EM_ORDEM) and len(a) == 11


# ---------- remover: normais ----------
def test_remover_o_8_de_espadas():
    a = arvore(MESA)
    a.remover(c("8♠"))
    confere(a, cs("4♥ 5♥ 6♥ 7♥ 9♠ 10♠ J♠ 2♦ 3♦ 4♦"))
    assert c("8♠") not in a


def test_no_lugar_dele_fica_um_vizinho():
    a = arvore(MESA)
    a.remover(c("8♠"))
    assert a.raiz.valor in cs("7♥ 9♠")


@pytest.mark.parametrize("texto", MESA.split())
def test_remover_cada_uma(texto):
    a = arvore(MESA)
    a.remover(c(texto))
    confere(a, [carta for carta in cs(MESA) if carta != c(texto)])


def test_quem_nao_esta_no_caminho_nao_sai_do_lugar():
    a = arvore(MESA)
    esquerda = a.raiz.esquerda
    a.remover(c("3♦"))
    assert a.raiz.valor == c("8♠") and a.raiz.esquerda is esquerda
    assert a.raiz.direita.direita.valor == c("4♦")


def test_tirar_e_por_de_volta():
    a = arvore(MESA)
    a.remover(c("8♠"))
    a.inserir(c("8♠"))
    confere(a, cs(MESA))


def test_os_vizinhos_mudam_com_a_remocao():
    a = arvore(MESA)
    a.remover(c("8♠"))
    assert a.depois(c("7♥")) == c("9♠") and a.antes(c("9♠")) == c("7♥")


def test_remover_segue_a_key():
    a = arvore("6♥ 4♥ 9♠ 6♦", key=chave_por_valor)
    a.remover(c("6♥"))
    assert a.em_ordem() == cs("4♥ 6♦ 9♠")


# ---------- remover: limites ----------
def test_remover_a_unica():
    a = arvore("5♠")
    a.remover(c("5♠"))
    assert a.raiz is None and len(a) == 0
    a.inserir(c("7♥"))
    confere(a, cs("7♥"))


@pytest.mark.parametrize("texto, tirar", [("7♥ 4♥ 5♥", "7♥"), ("7♥ 9♠ 8♠", "7♥")])
def test_remover_a_raiz_com_um_filho(texto, tirar):
    a = arvore(texto)
    a.remover(c(tirar))
    confere(a, [carta for carta in cs(texto) if carta != c(tirar)])
    assert a.altura() == 2


@pytest.mark.parametrize("semente", range(5))
def test_o_baralho_inteiro_ate_acabar(semente):
    cartas = novo_baralho()
    rng = random.Random(semente)
    rng.shuffle(cartas)
    a = ArvoreDeBusca()
    for carta in cartas:
        a.inserir(carta)
    rng.shuffle(cartas)
    while cartas:
        antes = a.altura()
        a.remover(cartas.pop())
        confere(a, cartas)
        assert a.altura() <= antes
    assert a.raiz is None


def test_baralho_novo_perde_o_as():
    a = ArvoreDeBusca()
    for carta in novo_baralho():
        a.inserir(carta)
    a.remover(c("A♣"))
    assert a.raiz.valor == c("2♣") and a.altura() == 51


# ---------- remover: inválidos ----------
@pytest.mark.parametrize("texto", ["A♣", "8♥", "5♦"])
def test_remover_quem_nao_esta(texto):
    a = arvore(MESA)
    with pytest.raises(ValueError):
        a.remover(c(texto))
    assert a.pre_ordem() == arvore(MESA).pre_ordem() and len(a) == 11


def test_remover_da_vazia():
    with pytest.raises(ValueError):
        ArvoreDeBusca().remover(c("A♣"))


def test_remover_duas_vezes():
    a = arvore(MESA)
    a.remover(c("8♠"))
    with pytest.raises(ValueError):
        a.remover(c("8♠"))
    assert len(a) == 10


# ---------- equilíbrio ----------
@pytest.mark.parametrize("texto, resposta", [
    ("5♥", True),
    ("5♥ 4♥", True),
    ("4♥ 5♥ 6♥", False),
    ("5♥ 4♥ 6♥", True),
    (MESA, True),
    ("8♠ 7♥ 9♠ 6♥ 10♠ 5♥ J♠", False),      # a raiz está certa; os filhos dela, não
])
def test_equilibrada(texto, resposta):
    assert arvore(texto).equilibrada() is resposta


def test_vazia_e_equilibrada():
    assert ArvoreDeBusca().equilibrada() is True


def test_remover_pode_desequilibrar():
    a = arvore("5♥ 4♥ 6♥ 7♥")
    assert a.equilibrada() is True
    a.remover(c("4♥"))
    assert a.equilibrada() is False
