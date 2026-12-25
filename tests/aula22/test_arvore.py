"""Aula 22. A árvore binária de busca: guardar as cartas da mesa em ordem, sem empurrar ninguém."""
import random

import pytest
from apoio import c, cs

from baralho.arvore import ArvoreDeBusca
from baralho.cartas import novo_baralho
from baralho.ordenacao import chave_da_carta, chave_por_valor

MESA = "6♥ 2♦ 4♥ 10♠ 5♥ 9♠ 3♦"


def arvore(texto, **opcoes):
    a = ArvoreDeBusca(**opcoes)
    for carta in cs(texto):
        a.inserir(carta)
    return a


def desenho(no):
    """A árvore como tuplas: (valor, esquerda, direita), com None no vazio."""
    if no is None:
        return None
    return (str(no.valor), desenho(no.esquerda), desenho(no.direita))


def folha(texto):
    return (texto, None, None)


# ---------- normais ----------
def test_a_primeira_e_a_raiz():
    a = arvore("6♥")
    assert desenho(a.raiz) == folha("6♥")


def test_menor_a_esquerda_e_maior_a_direita():
    assert desenho(arvore("6♥ 4♥ 9♠").raiz) == ("6♥", folha("4♥"), folha("9♠"))


def test_cada_uma_desce_ate_a_vaga():
    assert desenho(arvore(MESA).raiz) == (
        "6♥",
        ("4♥", None, folha("5♥")),
        ("2♦", ("10♠", folha("9♠"), None), folha("3♦")),
    )


def test_a_ordem_de_chegada_muda_o_desenho():
    assert desenho(arvore("4♥ 5♥ 6♥").raiz) == ("4♥", None, ("5♥", None, folha("6♥")))
    assert desenho(arvore("5♥ 6♥ 4♥").raiz) == ("5♥", folha("4♥"), folha("6♥"))


def test_quem_ja_estava_nao_sai_do_lugar():
    a = arvore("6♥ 4♥ 9♠")
    raiz, esquerda, direita = a.raiz, a.raiz.esquerda, a.raiz.direita
    a.inserir(c("5♥"))
    assert (a.raiz, a.raiz.esquerda, a.raiz.direita) == (raiz, esquerda, direita)


@pytest.mark.parametrize("texto", MESA.split())
def test_acha_todas(texto):
    assert c(texto) in arvore(MESA)


@pytest.mark.parametrize("texto", ["A♣", "3♥", "7♥", "J♠", "4♦"])
def test_nao_acha_quem_nao_esta(texto):
    assert c(texto) not in arvore(MESA)


def test_conta_as_cartas():
    a = ArvoreDeBusca()
    for quantas, carta in enumerate(cs(MESA), start=1):
        a.inserir(carta)
        assert len(a) == quantas


def test_altura():
    assert arvore("6♥ 4♥ 9♠").altura() == 2
    assert arvore(MESA).altura() == 4


def test_outra_ordem():
    a = arvore("6♥ 4♥ 9♠ 6♦", key=chave_por_valor)
    assert desenho(a.raiz) == ("6♥", folha("4♥"), ("9♠", folha("6♦"), None))
    assert c("6♦") in a


def test_guarda_qualquer_coisa_com_chave():
    a = ArvoreDeBusca(key=lambda linha: -linha[1])
    for linha in [("Ana", 80), ("Bruno", 95), ("Carla", 60)]:
        a.inserir(linha)
    assert a.raiz.esquerda.valor == ("Bruno", 95) and a.raiz.direita.valor == ("Carla", 60)


@pytest.mark.parametrize("carta, antes, depois", [
    ("7♥", "6♥", "9♠"), ("J♠", "10♠", "2♦"), ("5♥", "4♥", "6♥"), ("A♦", "10♠", "2♦"),
])
def test_antes_e_depois(carta, antes, depois):
    a = arvore(MESA)
    assert a.antes(c(carta)) == c(antes) and a.depois(c(carta)) == c(depois)


# ---------- limites ----------
def test_arvore_vazia():
    a = ArvoreDeBusca()
    assert a.raiz is None and len(a) == 0 and a.altura() == 0 and c("A♣") not in a
    assert a.antes(c("7♥")) is None and a.depois(c("7♥")) is None


def test_so_a_raiz():
    a = arvore("7♥")
    assert len(a) == 1 and a.altura() == 1
    assert a.antes(c("7♥")) is None and a.depois(c("7♥")) is None


def test_nas_pontas():
    a = arvore(MESA)
    assert a.antes(c("4♥")) is None and a.depois(c("4♥")) == c("5♥")
    assert a.antes(c("3♦")) == c("2♦") and a.depois(c("3♦")) is None


def test_baralho_novo_vira_uma_fila():
    a = ArvoreDeBusca()
    for carta in novo_baralho():
        a.inserir(carta)
    assert len(a) == 52 and a.altura() == 52


def test_do_rei_ao_as_tambem():
    a = ArvoreDeBusca()
    for carta in reversed(novo_baralho()):
        a.inserir(carta)
    assert a.altura() == 52 and a.raiz.direita is None


@pytest.mark.parametrize("semente", range(5))
def test_embaralhado_e_sempre_uma_arvore_de_busca(semente):
    cartas = novo_baralho()
    random.Random(semente).shuffle(cartas)
    a, dentro, fora = ArvoreDeBusca(), cartas[:26], cartas[26:]
    for carta in dentro:
        a.inserir(carta)
    ordem = sorted(dentro, key=chave_da_carta)
    assert all(carta in a for carta in dentro) and not any(carta in a for carta in fora)
    assert [a.antes(carta) for carta in ordem] == [None] + ordem[:-1]
    assert [a.depois(carta) for carta in ordem] == ordem[1:] + [None]


def test_cinco_mil_em_poucas_olhadas():
    """Guarda 5.000 e procura uma: poucas chaves calculadas, e não milhares."""
    olhadas = 0

    def key(numero):
        nonlocal olhadas
        olhadas += 1
        return numero

    numeros = list(range(5000))
    random.Random(22).shuffle(numeros)
    a = ArvoreDeBusca(key=key)
    for numero in numeros:
        a.inserir(numero)
    olhadas = 0
    assert 4321 in a
    assert olhadas <= 100


# ---------- inválidos ----------
@pytest.mark.parametrize("texto", ["6♥", "9♠", "5♥"])
def test_carta_repetida(texto):
    a = arvore(MESA)
    antes = desenho(a.raiz)
    with pytest.raises(ValueError):
        a.inserir(c(texto))
    assert len(a) == 7 and desenho(a.raiz) == antes


def test_mesma_chave_tambem_e_repetida():
    a = ArvoreDeBusca(key=lambda linha: linha[1])
    a.inserir(("Ana", 80))
    with pytest.raises(ValueError):
        a.inserir(("Bruno", 80))
