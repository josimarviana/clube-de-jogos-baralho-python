"""Aula 13. A lista dupla, o sentido da roda e o Burro jogável."""
import pytest
from apoio import partida_aleatoria

from baralho.burro import REGRAS, Burro
from baralho.roda import RodaDupla


def test_inverter_o_sentido():
    r = RodaDupla(["Ana", "Bia", "Caio", "Duda"])
    assert r.avancar() == "Bia"
    r.inverter()
    assert [r.avancar() for _ in range(3)] == ["Ana", "Duda", "Caio"]
    r.remover("Caio")          # era a vez dele: passa para o seguinte no sentido atual
    assert r.atual == "Bia" and list(r) == ["Bia", "Ana", "Duda"]


def test_dois_jogadores():
    r = RodaDupla(["Ana", "Bia"])
    r.inverter()
    assert [r.avancar() for _ in range(3)] == ["Bia", "Ana", "Bia"]


@pytest.fixture(params=list(REGRAS))
def regras(request):
    return REGRAS[request.param]


@pytest.mark.parametrize("jogadores", [3, 4, 6])
def test_partidas_aleatorias(regras, jogadores):
    for semente in range(3):
        fim = partida_aleatoria(Burro(regras, semente, jogadores=jogadores), semente, limite=400)
        s = fim.situacao()
        if s.terminou and s.vencedores:
            assert len(s.vencedores) == jogadores - 1 and fim.burro() not in s.vencedores


def test_numero_de_jogadores_fora_da_regra(regras):
    with pytest.raises(ValueError):
        Burro(regras, 0, jogadores=2)
