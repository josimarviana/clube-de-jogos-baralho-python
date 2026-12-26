"""Aula 28. O Truco inteiro: a conversa e as cartas na mesma mesa."""
import pytest
from apoio import cs, partida_aleatoria
from contrato import Jogada, JogadaIlegal

from baralho.truco import REGRAS, Truco


@pytest.fixture(params=list(REGRAS))
def regras(request):
    return REGRAS[request.param]


def tipos(t):
    return {j.tipo for j in t.jogadas_legais()}


def fala(t, tipo):
    t.jogar(Jogada(t.vez(), tipo))


def joga(t, carta):
    t.jogar(Jogada(t.vez(), "jogar", tuple(cs(carta))))


def com_maos(*maos, placar=(0, 0)):
    """Regra mineira, a Ana (0) começa e as mãos são estas."""
    t = Truco()
    t.placar = list(placar)
    t._nova_mao()
    t.maos = [cs(m) for m in maos]
    return t


ANA_GANHA = ("4♣ 7♥ 4♥", "4♠ 5♥ 6♥", "5♠ 6♠ 4♦", "5♦ 6♦ 5♣")


def test_o_grito_para_a_roda():
    t = com_maos(*ANA_GANHA)
    assert t.vez() == 0 and tipos(t) == {"jogar", "trucar"}
    fala(t, "trucar")
    assert t.vez() == 1 and tipos(t) == {"aceitar", "correr", "trucar"}
    assert (t.visao(1).extras["valor"], t.visao(1).extras["pedido"]) == (1, 3)
    fala(t, "aceitar")
    assert t.vez() == 0 and tipos(t) == {"jogar"}          # joga quem gritou, e ele não pede de novo
    joga(t, "4♣")
    assert t.vez() == 1 and tipos(t) == {"jogar", "trucar"}


def test_no_meio_da_vaza_a_vez_volta_para_quem_gritou():
    t = com_maos(*ANA_GANHA)
    joga(t, "4♣")
    joga(t, "4♠")
    fala(t, "trucar")                                       # a Carla
    assert t.vez() == 3
    fala(t, "trucar")                                       # o professor pede seis
    assert t.vez() == 0
    fala(t, "aceitar")
    assert t.vez() == 2 and t.visao(2).extras["valor"] == 6


@pytest.mark.parametrize("falas, placar", [
    (["trucar", "correr"], [1, 0]),
    (["trucar", "trucar", "correr"], [0, 3]),
    (["trucar", "trucar", "trucar", "correr"], [6, 0]),
    (["trucar", "trucar", "trucar", "trucar", "correr"], [0, 9]),
])
def test_correr_acaba_com_a_mao(falas, placar):
    t = com_maos(*ANA_GANHA)
    for f in falas:
        fala(t, f)
    assert t.placar == placar
    assert t.vez() == 1 and [len(m) for m in t.maos] == [3] * 4      # mão nova, começa a cadeira seguinte
    assert t.visao(1).extras["valor"] == 1 and tipos(t) == {"jogar", "trucar"}


@pytest.mark.parametrize("falas, valor", [([], 1), (["trucar", "aceitar"], 3), (["trucar", "trucar", "aceitar"], 6)])
def test_quem_ganha_a_mao_leva_o_valor(falas, valor):
    t = com_maos(*ANA_GANHA)
    for f in falas:
        fala(t, f)
    for carta in "4♣ 4♠ 5♠ 5♦ 7♥ 5♥ 6♠ 6♦".split():
        joga(t, carta)
    assert t.placar == [valor, 0]


def test_a_queda_acaba_a_partida():
    t = com_maos(*ANA_GANHA)
    for f in ["trucar"] * 4 + ["aceitar"]:
        fala(t, f)
    for carta in "4♣ 4♠ 5♠ 5♦ 7♥ 5♥ 6♠ 6♦".split():
        joga(t, carta)
    assert t.situacao().terminou and t.situacao().vencedores == (0, 2)
    assert t.jogadas_legais() == []


def test_a_mao_de_11(regras):
    for aceita in (True, False):
        t = Truco(regras, 0)
        t.placar = [0, regras.mao_de]
        t._nova_mao()
        assert t.vez() == 1 and tipos(t) == {"aceitar", "correr"}      # o primeiro da dupla com 11
        fala(t, "aceitar" if aceita else "correr")
        if aceita:
            assert t.vez() == 0 and tipos(t) == {"jogar"}               # ninguém pede truco
            assert t.visao(0).extras["valor"] == regras.valor_mao_de
        else:
            assert t.placar == [regras.pontos_por_mao, regras.mao_de]


def test_a_mao_de_ferro(regras):
    t = Truco(regras, 0)
    t.placar = [regras.mao_de] * 2
    t._nova_mao()
    assert t.vez() == 0 and tipos(t) == {"jogar"}


def test_fora_de_hora_e_jogada_ilegal():
    t = com_maos(*ANA_GANHA)
    for tipo in ("aceitar", "correr"):
        with pytest.raises(JogadaIlegal):
            t.jogar(Jogada(0, tipo))
    fala(t, "trucar")
    with pytest.raises(JogadaIlegal):
        t.jogar(Jogada(1, "jogar", tuple(cs("4♠"))))      # primeiro a resposta, depois a carta
    with pytest.raises(JogadaIlegal):
        t.jogar(Jogada(0, "trucar"))                       # "Truco! Seis!", sem esperar


def test_partidas_sorteadas(regras):
    for semente in range(8):
        fim = partida_aleatoria(Truco(regras, semente), semente)
        assert fim.situacao().terminou
        assert max(fim.situacao().placar.values()) >= regras.meta
