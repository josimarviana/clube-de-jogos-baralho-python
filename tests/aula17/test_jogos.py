"""Aula 17. Este grupo de cartas é um jogo? Trincas e sequências, com e sem coringa."""
import pytest
from apoio import cs

from baralho.jogos import eh_jogo, eh_sequencia, eh_trinca


# ---------- normais ----------

@pytest.mark.parametrize("texto", ["4♥ 5♥ 6♥", "9♣ 10♣ J♣ Q♣", "6♦ 4♦ 5♦", "J♠ Q♠ K♠", "A♥ 2♥ 3♥"])
def test_sequencia_do_mesmo_naipe(texto):
    assert eh_sequencia(cs(texto)) and not eh_trinca(cs(texto)) and eh_jogo(cs(texto))


@pytest.mark.parametrize("texto", ["8♥ 8♠ 8♦", "8♥ 8♠ 8♦ 8♣"])
def test_trinca_de_naipes_diferentes(texto):
    assert eh_trinca(cs(texto)) and not eh_sequencia(cs(texto)) and eh_jogo(cs(texto))


@pytest.mark.parametrize("texto", ["4♥ * 6♥", "4♥ 5♥ *", "* Q♠ K♠", "4♥ * * 7♥"])
def test_coringa_na_sequencia(texto):
    assert eh_sequencia(cs(texto)) and eh_jogo(cs(texto))


def test_coringa_na_trinca():
    assert eh_trinca(cs("8♥ * 8♦")) and eh_jogo(cs("8♥ * 8♦"))


# ---------- limites ----------

@pytest.mark.parametrize("texto", ["4♥ 5♠ 6♥", "4♥ 5♥", "4♥ 5♥ 5♥", "4♥ 6♥ 7♥", "Q♥ K♥ A♥", "4♥ * 7♥",
                                   "4♥ 4♥ *", ""])
def test_nao_e_sequencia(texto):
    assert not eh_sequencia(cs(texto)) and not eh_jogo(cs(texto))


@pytest.mark.parametrize("texto", ["8♥ 8♥ 8♦", "8♥ 8♠", "8♥ 8♠ 9♦", "8♥ 8♥ *", "8♥ 8♠ 8♦ 8♣ *", ""])
def test_nao_e_trinca(texto):
    assert not eh_trinca(cs(texto)) and not eh_jogo(cs(texto))


def test_so_coringas_nao_fazem_jogo():
    assert not eh_jogo(cs("* * *"))
