"""Aula 08. A mesa da Paciência: mover entre colunas e fundações."""
from collections import Counter
from pathlib import Path

import pytest
from apoio import c, cs

from baralho.cartas import novo_baralho
from baralho.paciencia import REGRAS, MesaDaPaciencia, MovimentoInvalido

ESTADO = (Path(__file__).parents[2] / "examples" / "estados" / "paciencia-meio.txt").read_text(encoding="utf-8")


@pytest.fixture(params=list(REGRAS))
def mesa(request):
    return MesaDaPaciencia.de_texto(ESTADO, REGRAS[request.param])


def todas(mesa):
    return (sum(mesa.colunas, []) + sum(mesa.fundacoes.values(), []) + list(mesa.monte) + mesa.descarte)


def test_le_o_estado(mesa):
    assert Counter(todas(mesa)) == Counter(novo_baralho())
    assert mesa.viradas[2] == 2 and mesa.colunas[2][-1] == c("6♠") and mesa.nas_fundacoes() == 4


def test_mover_valido(mesa):
    mesa.mover("coluna-3", "coluna-2", c("7♥"))       # leva o 6♠ junto
    assert mesa.colunas[1] == cs("4♣ 8♠ 7♥ 6♠")
    assert mesa.colunas[2] == cs("3♠ 9♦") and mesa.viradas[2] == 1   # o 9♦ virou
    mesa.mover("coluna-7", "coluna-1")
    mesa.mover("coluna-6", "fundacao-♥")
    assert mesa.fundacoes[c("A♥").naipe] == cs("A♥ 2♥") and mesa.viradas[5] == 1


def test_rei_para_coluna_vazia(mesa):
    mesa.mover("coluna-5", "coluna-4")
    assert mesa.colunas[3] == cs("K♥") and mesa.viradas[4] == 1


def test_mesma_cor(mesa):
    with pytest.raises(MovimentoInvalido):
        mesa.mover("descarte", "coluna-2")             # 7♠ sobre 8♠
    assert mesa.descarte[-1] == c("7♠")


def test_so_rei_na_coluna_vazia(mesa):
    with pytest.raises(MovimentoInvalido):
        mesa.mover("coluna-3", "coluna-4", c("7♥"))
