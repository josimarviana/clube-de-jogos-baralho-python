"""Aula 27. Quem leva a vaza: o jogador, ou None quando canga."""
import random
from itertools import permutations

import pytest
from apoio import c, cs

from baralho.cartas import novo_baralho
from baralho.truco import REGRAS, comparar, dupla, quem_leva

FIXA, PAULISTA = REGRAS["padrao"], REGRAS["paulista"]


def vaza(texto, sai=0):
    """vaza("4♣ 7♠ 3♥ K♦") são os pares (jogador, carta), a partir de quem sai."""
    return [((sai + k) % 4, carta) for k, carta in enumerate(cs(texto))]


def test_a_vaza_da_historia():
    mesa = vaza("4♣ 7♠ 3♥ K♦")
    assert quem_leva(mesa, FIXA) == 0                       # em Minas, o zap da Ana
    assert quem_leva(mesa, PAULISTA, c("6♥")) == 1          # em São Paulo, o 7 do Bruno


def test_a_regra_padrao_e_a_mineira():
    assert quem_leva(vaza("3♥ 4♣ 2♠ K♦")) == 1


@pytest.mark.parametrize("texto, sai, levou", [
    ("3♥ 2♠ K♦ A♥", 0, 0), ("K♦ 3♥ 2♠ A♥", 0, 1), ("4♥ 5♥ 6♥ 7♠", 0, 3),
    ("3♥ 2♠ K♦ A♥", 2, 2), ("4♥ 5♥ 6♥ 7♠", 2, 1), ("K♦ 3♥ 2♠ A♥", 3, 0)])
def test_leva_o_jogador_e_nao_a_posicao(texto, sai, levou):
    assert quem_leva(vaza(texto, sai), FIXA) == levou


@pytest.mark.parametrize("texto", ["3♥ 3♠ K♦ A♥", "K♦ 2♥ 2♠ 5♥", "3♥ 4♦ 5♥ 3♣", "3♥ 3♠ 3♦ 3♣", "3♥ 3♠ 3♦ 4♥"])
def test_empate_entre_as_duplas_canga(texto):
    assert quem_leva(vaza(texto), FIXA) is None


@pytest.mark.parametrize("texto, levou", [("3♥ 2♠ 3♦ A♥", 0), ("K♦ 3♠ 5♥ 3♥", 1)])
def test_parceiros_empatados_levam(texto, levou):
    assert quem_leva(vaza(texto), FIXA) == levou


def test_empate_embaixo_nao_conta():
    assert quem_leva(vaza("2♥ 3♥ 2♠ 2♦"), FIXA) == 1


def test_manilhas_nunca_cangam():
    assert quem_leva(vaza("7♦ 7♠ 7♥ 7♣"), PAULISTA, c("6♥")) == 3
    assert quem_leva(vaza("7♦ A♠ 7♥ 4♣", sai=1), FIXA) == 0


def test_a_ordem_na_mesa_nao_muda_a_dupla():
    for texto in ("4♣ 7♠ 3♥ K♦", "3♥ 3♠ K♦ A♥", "3♥ 2♠ 3♦ A♥"):
        pares = vaza(texto)
        donas = {None if (j := quem_leva(list(p), FIXA)) is None else dupla(j) for p in permutations(pares)}
        assert len(donas) == 1


@pytest.mark.parametrize("nome", ["padrao", "paulista"])
def test_quem_leva_nao_perde_de_ninguem(nome):
    rng = random.Random(27)
    regras = REGRAS[nome]
    for _ in range(400):
        baralho = novo_baralho(40)
        rng.shuffle(baralho)
        vira = baralho.pop() if regras.manilha == "vira" else None
        sai = rng.randrange(4)
        mesa = [((sai + k) % 4, baralho.pop()) for k in range(4)]
        levou = quem_leva(mesa, regras, vira)
        if levou is None:
            melhores = [j for j, a in mesa if all(comparar(a, b, regras, vira) >= 0 for _, b in mesa)]
            assert {dupla(j) for j in melhores} == {0, 1}
        else:
            carta = dict(mesa)[levou]
            assert all(comparar(carta, b, regras, vira) == 1 for j, b in mesa if dupla(j) != dupla(levou))
            assert all(comparar(carta, b, regras, vira) >= 0 for _, b in mesa)


def test_a_vaza_nao_muda():
    mesa = vaza("4♣ 7♠ 3♥ K♦")
    copia = list(mesa)
    quem_leva(mesa, FIXA)
    assert mesa == copia


def test_vaza_vazia():
    with pytest.raises(ValueError):
        quem_leva([], FIXA)
