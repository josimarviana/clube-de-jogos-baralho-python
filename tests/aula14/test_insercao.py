"""Aula 14. Arrumar a mão com a ordenação por inserção, por naipe e por valor."""
import random

import pytest
from apoio import c, cs

from baralho.cartas import novo_baralho
from baralho.ordenacao import chave_da_carta, chave_por_valor, ordenar_por_insercao

MAO_DO_BRUNO = "10♥ 7♣ J♥ 2♠ 9♥ 7♦ A♠ 7♠ Q♥"


def texto(cartas):
    return " ".join(str(x) for x in cartas)


# ---------- normais ----------

def test_a_mao_do_bruno_por_naipe():
    arrumada = ordenar_por_insercao(cs(MAO_DO_BRUNO))
    assert texto(arrumada) == "7♣ 9♥ 10♥ J♥ Q♥ A♠ 2♠ 7♠ 7♦", "a sequência de copas fica junta"


def test_a_mao_do_bruno_por_valor():
    arrumada = ordenar_por_insercao(cs(MAO_DO_BRUNO), key=chave_por_valor)
    assert texto(arrumada) == "A♠ 2♠ 7♣ 7♠ 7♦ 9♥ 10♥ J♥ Q♥", "a trinca de setes fica junta"


def test_as_chaves():
    assert chave_da_carta(c("10♥")) == (1, 9) and chave_por_valor(c("10♥")) == (9, 1)
    assert sorted(cs("A♦ A♠ A♥ A♣"), key=chave_da_carta) == cs("A♣ A♥ A♠ A♦")
    assert sorted(cs("K♣ 10♣ A♣ 2♣ J♣ 9♣"), key=chave_por_valor) == cs("A♣ 2♣ 9♣ 10♣ J♣ K♣")


def test_devolve_uma_lista_nova():
    mao = cs("K♥ 2♣ 10♦ A♥ 7♣")
    assert ordenar_por_insercao(mao) == cs("2♣ 7♣ A♥ K♥ 10♦")
    assert mao == cs("K♥ 2♣ 10♦ A♥ 7♣"), "a mão original não muda"


def test_igual_ao_sorted():
    rng = random.Random(14)
    for _ in range(100):
        mao = rng.sample(novo_baralho(baralhos=2, coringas=2), k=rng.randint(0, 20))
        for key in (chave_da_carta, chave_por_valor):
            assert ordenar_por_insercao(mao, repetidas=True, key=key) == sorted(mao, key=key)


# ---------- limites ----------

def test_mao_vazia_e_de_uma_carta():
    assert ordenar_por_insercao([]) == []
    mao = cs("7♥")
    arrumada = ordenar_por_insercao(mao)
    assert arrumada == mao and arrumada is not mao, "a lista devolvida é sempre outra"


def test_ja_arrumada_e_ao_contrario():
    certa = cs("A♣ 2♣ 3♥ Q♠ K♦")
    assert ordenar_por_insercao(certa) == certa
    assert ordenar_por_insercao(certa[::-1]) == certa


def test_coringa_vai_para_o_fim():
    assert ordenar_por_insercao(cs("* 5♠ A♣")) == cs("A♣ 5♠ *")
    assert ordenar_por_insercao(cs("* K♦ * A♣"), key=chave_por_valor) == cs("A♣ K♦ * *")


def test_quem_empata_fica_na_ordem_em_que_chegou():
    mao = cs("7♦ 2♣ 7♣ 7♠ 2♥")
    so_o_valor = ordenar_por_insercao(mao, key=lambda carta: chave_por_valor(carta)[0])
    assert texto(so_o_valor) == "2♣ 2♥ 7♦ 7♣ 7♠", "a ordenação tem de ser estável"


def test_mao_arrumada_custa_uma_olhada_por_carta():
    def contar(mao):
        vezes = 0

        def key(carta):
            nonlocal vezes
            vezes += 1
            return chave_da_carta(carta)

        ordenar_por_insercao(mao, key=key)
        return vezes

    baralho = novo_baralho()
    assert contar(baralho) <= 3 * 52, "com a mão já arrumada, cada carta só olha a vizinha"
    assert contar(baralho[::-1]) >= 52 * 51 // 2, "ao contrário, cada carta passa por todas"


# ---------- inválidos ----------

def test_carta_repetida():
    with pytest.raises(ValueError):
        ordenar_por_insercao(cs("7♥ 2♣ 7♥"))
    assert ordenar_por_insercao(cs("7♥ 2♣ 7♥"), repetidas=True) == cs("2♣ 7♥ 7♥")


def test_repetida_nao_estraga_a_mao():
    mao = cs("K♥ 2♣ K♥")
    with pytest.raises(ValueError):
        ordenar_por_insercao(mao, key=chave_por_valor)
    assert mao == cs("K♥ 2♣ K♥"), "a recusa não mexe na mão"


def test_chave_que_nao_e_funcao():
    with pytest.raises(TypeError):
        ordenar_por_insercao(cs("7♥ 2♣"), key="valor")
