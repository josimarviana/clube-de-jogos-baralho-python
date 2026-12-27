"""A janela de verdade, com cliques de mentira. Precisa do Pygame e de um motor pronto até a aula 06."""
import importlib
import os
import random
import sys
from pathlib import Path

import pytest

GUI = Path(__file__).resolve().parents[2] / "gui"


def test_cem_partidas_so_com_cliques():
    pytest.importorskip("pygame")
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    sys.path.insert(0, str(GUI))
    from revisao import faltas
    if faltas():
        pytest.skip("o motor do 21 ainda não está pronto")
    jogar_partidas(100)


def jogar_partidas(quantas):
    janela = importlib.import_module("janela")
    from baralho.vinte_e_um import VinteEUm
    j = janela.Janela(lambda semente: VinteEUm(semente=semente), 1)
    rng, agora, fins, limite = random.Random(7), 0.0, 0, quantas * 200
    while fins < quantas:
        limite -= 1
        assert limite, "as partidas não acabam"
        agora += rng.choice([0.016, 0.3, 0.5])
        j.quadro(agora)
        assert j.roteiro.erro == ""
        if j.roteiro.ocupada and rng.random() < 0.8:
            continue
        if j.botoes:
            j.clicar(rng.choice(j.botoes)[0].center)
        else:
            j.clicar((5, 5))
        fins = sum(j.roteiro.vitorias.values())
    return j
