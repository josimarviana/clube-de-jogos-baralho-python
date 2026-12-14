"""Aula 17. Reconhecer trincas e sequências."""
import pytest
from apoio import cs

from baralho.jogos import eh_jogo, eh_sequencia, eh_trinca


@pytest.mark.parametrize("texto", ["4♥ 5♥ 6♥", "9♣ 10♣ J♣ Q♣", "6♦ 4♦ 5♦", "J♠ Q♠ K♠"])
def test_sequencia_do_mesmo_naipe(texto):
    assert eh_sequencia(cs(texto)) and eh_jogo(cs(texto))


def test_a_2_3():
    assert eh_sequencia(cs("A♥ 2♥ 3♥"))
    assert not eh_sequencia(cs("Q♥ K♥ A♥"))     # na Cacheta o ás só vem antes do 2


@pytest.mark.parametrize("texto", ["4♥ 5♠ 6♥", "4♥ 5♥", "4♥ 5♥ 5♥", "4♥ 6♥ 7♥"])
def test_naipes_misturados_ou_buraco(texto):
    assert not eh_sequencia(cs(texto))


def test_trinca():
    assert eh_trinca(cs("8♥ 8♠ 8♦")) and eh_trinca(cs("8♥ 8♠ 8♦ 8♣"))
    assert not eh_trinca(cs("8♥ 8♥ 8♦")) and not eh_trinca(cs("8♥ 8♠"))


def test_coringa_completa():
    assert eh_sequencia(cs("4♥ * 6♥")) and eh_trinca(cs("8♥ * 8♦"))
    assert not eh_jogo(cs("* * *"))
