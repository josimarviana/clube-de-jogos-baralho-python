"""Aula 25. Canastras, pontos e o Buraco jogável."""
import pytest
from apoio import c, cs, partida_aleatoria
from contrato import Jogada, JogadaIlegal

from baralho.buraco import REGRAS, Buraco, avaliar_jogo, eh_canastra, pontos_do_jogo

LIMPA = "4♥ 5♥ 6♥ 7♥ 8♥ 9♥ 10♥"
SUJA = "4♥ 5♥ 6♥ 2♣ 8♥ 9♥ 10♥"


@pytest.fixture(params=list(REGRAS))
def regras(request):
    return REGRAS[request.param]


def test_canastra_limpa_e_suja(regras):
    assert eh_canastra(cs(LIMPA)) and avaliar_jogo(cs(LIMPA)) == (True, True)
    assert eh_canastra(cs(SUJA)) and avaliar_jogo(cs(SUJA)) == (True, False)
    assert pontos_do_jogo(cs(LIMPA), regras) == 5 * 4 + 10 * 3 + 200
    assert pontos_do_jogo(cs(SUJA), regras) == 5 * 3 + 10 + 10 * 3 + 100


def test_jogos_com_curinga():
    assert avaliar_jogo(cs("A♥ 2♥ 3♥")) == (True, True)      # o 2 no lugar dele
    assert avaliar_jogo(cs("Q♠ K♠ A♠")) == (True, True)      # ás depois do K
    assert avaliar_jogo(cs("9♦ * J♦")) == (True, False)
    assert not avaliar_jogo(cs("9♦ * 2♣"))[0]                 # dois curingas
    assert not avaliar_jogo(cs("2♣ 2♥ 2♦"))[0]


def mesa_para_bater(regras):
    m = Buraco(regras, 0)
    m._vez, m.fase = 0, "baixar"
    m.maos[0] = cs("K♣")
    m.pegou_morto[0] = True
    m.jogos[0] = [cs(LIMPA)]
    return m


def test_bater(regras):
    m = mesa_para_bater(regras)
    m.jogar(Jogada(0, "bater", (c("K♣"),)))
    assert m.placar[0] > m.placar[1] and m.rodada == 1


def test_nao_bate_sem_canastra_limpa(regras):
    m = mesa_para_bater(regras)
    m.jogos[0] = [cs(SUJA)]
    with pytest.raises(JogadaIlegal):
        m.jogar(Jogada(0, "bater", (c("K♣"),)))


def test_pegar_o_lixo_sem_usar_a_carta():
    for nome, aceita in (("padrao", False), ("aberto", True)):
        m = Buraco(REGRAS[nome], 0)
        m.lixo = cs("9♣")
        m.maos[0] = cs("3♦ 4♦ 5♦ K♠")
        assert m.eh_legal(Jogada(0, "comprar", (), "lixo")) == aceita


def test_pegar_o_lixo_fechado_usando_a_carta():
    m = Buraco(REGRAS["padrao"], 0)
    m.lixo = cs("9♣")
    m.maos[0] = cs("7♣ 8♣ K♠ K♦")
    m.jogar(Jogada(0, "comprar", tuple(cs("7♣ 8♣")), "lixo"))
    assert [set(j) for j in m.jogos[0]] == [set(cs("7♣ 8♣ 9♣"))]
    assert m.lixo == [] and m.maos[0] == cs("K♠ K♦") and m.fase == "baixar"


def test_partidas_aleatorias(regras):
    partida_aleatoria(Buraco(regras, 1), 1, limite=100)
