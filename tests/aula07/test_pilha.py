"""Aula 07. A pilha e as regras de empilhar da Paciência."""
import pytest
from contrato import Carta

from baralho.paciencia import pode_na_coluna, pode_na_fundacao
from baralho.pilha import Pilha, PilhaVazia


def c(texto):
    return Carta.de_texto(texto)


def test_o_ultimo_a_entrar_e_o_primeiro_a_sair():
    p = Pilha()
    for t in ("A♥", "2♥", "3♥"):
        p.empilhar(c(t))
    assert p.desempilhar() == c("3♥") and p.topo() == c("2♥") and len(p) == 2


def test_coluna_aceita_cor_alternada_um_abaixo():
    p = Pilha()
    p.empilhar(c("8♠"))
    assert pode_na_coluna(c("7♥"), p) and pode_na_coluna(c("7♦"), p)


def test_fundacao_sobe_no_mesmo_naipe():
    p = Pilha()
    p.empilhar(c("A♣"))
    assert pode_na_fundacao(c("2♣"), p) and not pode_na_fundacao(c("2♥"), p)


def test_pilha_nova_esta_vazia():
    p = Pilha()
    assert p.vazia() and len(p) == 0


def test_coluna_vazia_so_aceita_rei():
    assert pode_na_coluna(c("K♥"), Pilha()) and not pode_na_coluna(c("Q♠"), Pilha())


def test_fundacao_vazia_so_aceita_as():
    assert pode_na_fundacao(c("A♦"), Pilha()) and not pode_na_fundacao(c("2♦"), Pilha())


def test_esvaziar_e_encher_de_novo():
    p = Pilha()
    p.empilhar(c("5♠"))
    p.desempilhar()
    assert p.vazia()
    p.empilhar(c("6♠"))
    assert p.topo() == c("6♠")


def test_desempilhar_vazia_levanta_erro():
    with pytest.raises(PilhaVazia):
        Pilha().desempilhar()


def test_topo_de_vazia_levanta_erro():
    with pytest.raises(PilhaVazia):
        Pilha().topo()


def test_coluna_recusa_mesma_cor_ou_valor_errado():
    p = Pilha()
    p.empilhar(c("8♠"))
    assert not pode_na_coluna(c("7♣"), p) and not pode_na_coluna(c("6♥"), p)
