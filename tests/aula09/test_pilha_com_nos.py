"""Aula 09. A pilha com nós: os dez casos da aula 7 com a PilhaEncadeada, e os nós por dentro."""
import pytest
from contrato import Carta

from baralho.paciencia import pode_na_coluna, pode_na_fundacao
from baralho.pilha import PilhaEncadeada, PilhaVazia


def c(texto):
    return Carta.de_texto(texto)


def pilha(texto=""):
    """pilha("A♥ 2♥ 3♥"): empilha do fundo para o topo."""
    p = PilhaEncadeada()
    for t in texto.split():
        p.empilhar(c(t))
    return p


# ---------- os dez casos da aula 7, agora com nós ----------

def test_o_ultimo_a_entrar_e_o_primeiro_a_sair():
    p = pilha("A♥ 2♥ 3♥")
    assert p.desempilhar() == c("3♥") and p.topo() == c("2♥") and len(p) == 2


def test_coluna_aceita_cor_alternada_um_abaixo():
    p = pilha("8♠")
    assert pode_na_coluna(c("7♥"), p) and pode_na_coluna(c("7♦"), p)


def test_fundacao_sobe_no_mesmo_naipe():
    p = pilha("A♣")
    assert pode_na_fundacao(c("2♣"), p) and not pode_na_fundacao(c("2♥"), p)


def test_pilha_nova_esta_vazia():
    p = PilhaEncadeada()
    assert p.vazia() and len(p) == 0


def test_coluna_vazia_so_aceita_rei():
    assert pode_na_coluna(c("K♥"), pilha()) and not pode_na_coluna(c("Q♠"), pilha())


def test_fundacao_vazia_so_aceita_as():
    assert pode_na_fundacao(c("A♦"), pilha()) and not pode_na_fundacao(c("2♦"), pilha())


def test_esvaziar_e_encher_de_novo():
    p = pilha("5♠")
    p.desempilhar()
    assert p.vazia()
    p.empilhar(c("6♠"))
    assert p.topo() == c("6♠")


def test_desempilhar_vazia_levanta_erro():
    with pytest.raises(PilhaVazia):
        PilhaEncadeada().desempilhar()


def test_topo_de_vazia_levanta_erro():
    with pytest.raises(PilhaVazia):
        PilhaEncadeada().topo()


def test_coluna_recusa_mesma_cor_ou_valor_errado():
    p = pilha("8♠")
    assert not pode_na_coluna(c("7♣"), p) and not pode_na_coluna(c("6♥"), p)


# ---------- os nós por dentro ----------

def test_cada_no_aponta_para_o_de_baixo():
    p = pilha("A♥ 2♥ 3♥")
    no = p._topo
    assert no.valor == c("3♥")
    assert no.proximo.valor == c("2♥")
    assert no.proximo.proximo.valor == c("A♥")
    assert no.proximo.proximo.proximo is None


def test_desempilhar_solta_o_no_do_topo():
    p = pilha("A♥ 2♥ 3♥")
    segundo = p._topo.proximo
    p.desempilhar()
    assert p._topo is segundo and len(p) == 2


def test_cartas_do_topo_para_o_fundo_sem_mexer():
    p = pilha("K♠ Q♥ J♣")
    assert p.cartas() == [c("J♣"), c("Q♥"), c("K♠")]
    assert len(p) == 3 and p.topo() == c("J♣")
    assert PilhaEncadeada().cartas() == []


def test_dez_mil_cartas_e_o_tamanho_sem_percorrer():
    p = PilhaEncadeada()
    for i in range(10_000):
        p.empilhar(c("7♥") if i % 2 else c("8♠"))
    assert len(p) == 10_000
    for _ in range(10_000):
        p.desempilhar()
    assert p.vazia() and len(p) == 0
