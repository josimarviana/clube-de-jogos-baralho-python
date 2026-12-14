"""Aula 10. A Paciência jogável e o desfazer (pilha de estados)."""
from pathlib import Path

import pytest
from apoio import assinatura, c, partida_aleatoria
from contrato import Jogada, JogadaIlegal

from baralho.paciencia import REGRAS, MesaDaPaciencia, Paciencia

ESTADO = (Path(__file__).parents[2] / "examples" / "estados" / "paciencia-meio.txt").read_text(encoding="utf-8")


@pytest.fixture(params=list(REGRAS))
def regras(request):
    return REGRAS[request.param]


def test_desfazer_um_mover(regras):
    m = Paciencia(regras, mesa=MesaDaPaciencia.de_texto(ESTADO, regras))
    antes = assinatura(m)
    jogada = Jogada(0, "mover", (c("7♥"),), "coluna-3", "coluna-2")
    assert jogada in m.jogadas_legais()
    m.jogar(jogada)
    assert assinatura(m) != antes
    m.desfazer()
    assert assinatura(m) == antes and len(m.historico) == 0


def test_desfazer_no_inicio(regras):
    with pytest.raises(IndexError):
        Paciencia(regras, 4).desfazer()


def test_mover_ilegal(regras):
    m = Paciencia(regras, mesa=MesaDaPaciencia.de_texto(ESTADO, regras))
    with pytest.raises(JogadaIlegal):
        m.jogar(Jogada(0, "mover", (c("7♠"),), "descarte", "coluna-2"))


def test_partidas_aleatorias(regras):
    for semente in range(3):
        partida_aleatoria(Paciencia(regras, semente), semente, limite=150, evitar=("parar",))
