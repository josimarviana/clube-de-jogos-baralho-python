"""Aula 21. A Escopa jogável: três cartas para cada um, a captura que soma 15 e os pontos da rodada.

Alguns testes montam a mesa à mão, pelos atributos que a docstring da Escopa descreve.
"""
import pytest
from apoio import c, cs, partida_aleatoria
from contrato import Jogada, JogadaIlegal

from baralho.escopa import REGRAS, Escopa


@pytest.fixture(params=list(REGRAS))
def regras(request):
    return REGRAS[request.param]


def joga(m, cartas):
    m.jogar(Jogada(m.vez(), "jogar", tuple(cs(cartas))))


def montar(mesa, mao, outra="4♣ 4♠ 6♠", monte=None, regras=REGRAS["padrao"]):
    """Dois jogadores, a vez do 0, com a mesa e as mãos escolhidas."""
    m = Escopa(regras, 0)
    m.mesa, m.maos = cs(mesa), [cs(mao), cs(outra)]
    if monte is not None:
        m.monte = cs(monte)
    return m


# ---- normais ----

@pytest.mark.parametrize("jogadores", [2, 3, 4])
def test_o_comeco_da_rodada(jogadores):
    m = Escopa(semente=3, jogadores=jogadores)
    v = m.visao(0)
    assert m.jogadores() == tuple(range(jogadores)) and m.vez() == 0
    assert len(v.mao) == 3 and set(v.cartas_dos_outros.values()) == {3}
    assert len(v.mesa["mesa"]) == 4 and v.mesa["monte"] == (None,) * (36 - 3 * jogadores)
    assert set(v.placar.values()) == {0} and v.extras["escopas"] == (0,) * jogadores


def test_as_jogadas_de_quem_tem_a_vez():
    m = montar("K♠ 3♣ 7♦", "5♥ 2♣ K♦")
    vistas = {(j.cartas[0], frozenset(j.cartas[1:])) for j in m.jogadas_legais()}
    assert vistas == {(c("5♥"), frozenset()), (c("5♥"), frozenset(cs("K♠"))), (c("5♥"), frozenset(cs("3♣ 7♦"))),
                      (c("2♣"), frozenset()), (c("2♣"), frozenset(cs("K♠ 3♣"))), (c("K♦"), frozenset())}


def test_capturar_tira_da_mesa_e_passa_a_vez(regras):
    m = montar("K♠ 3♣ 7♦", "5♥ 2♣ K♦", regras=regras)
    joga(m, "5♥ 7♦ 3♣")
    assert m.mesa == cs("K♠") and m.maos[0] == cs("2♣ K♦") and m.vez() == 1
    assert set(m.capturadas[0]) == set(cs("5♥ 3♣ 7♦")) and m.escopas == [0, 0]


def test_levar_a_mesa_inteira_e_escopa(regras):
    m = montar("K♣", "5♦ 2♥ A♠", regras=regras)
    joga(m, "5♦ K♣")
    assert m.mesa == [] and m.escopas == [1, 0]


def test_sem_captura_a_carta_fica_na_mesa(regras):
    m = montar("K♣", "5♦ 2♥ A♠", regras=regras)
    joga(m, "2♥")
    assert m.mesa == cs("K♣ 2♥") and m.capturadas[0] == [] and m.vez() == 1


def test_acabadas_as_maos_vem_mais_tres_cartas():
    m = Escopa(semente=1)
    for _ in range(6):
        m.jogar(m.jogadas_legais()[0])
    assert [len(mao) for mao in m.maos] == [3, 3] and len(m.monte) == 24 and m.vez() == 0


def test_os_pontos_da_rodada():
    m = Escopa(semente=0)
    m.escopas = [0, 2]
    m.capturadas = [cs("7♦ A♦ 2♦ 3♣ 4♣"), cs("5♦ K♣ Q♣")]
    assert m.pontos_da_rodada() == [3, 2]          # cartas, ouros e o 7♦; duas escopas


@pytest.mark.parametrize("jogadores", [2, 4])
def test_partidas_ao_acaso_com_as_invariantes(regras, jogadores):
    for semente in range(2):
        partida_aleatoria(Escopa(regras, semente, jogadores=jogadores), semente, limite=80)


@pytest.mark.parametrize("nome, meta", [("padrao", 15), ("a-21", 21)])
def test_a_partida_vai_ate_a_meta(nome, meta):
    m = Escopa(REGRAS[nome], 7)
    while not m.situacao().terminou:
        m.jogar(max(m.jogadas_legais(), key=lambda j: len(j.cartas)))
    s = m.situacao()
    quem = s.vencedores[0]
    assert s.placar[quem] >= meta and s.placar[quem] > s.placar[1 - quem] and m.jogadas_legais() == []


# ---- limites ----

def test_empate_em_cartas_e_em_ouros_nao_da_ponto():
    m = Escopa(semente=0)
    m.capturadas = [cs("A♦ 2♣"), cs("7♦ 3♣")]
    assert m.pontos_da_rodada() == [0, 1]


def ultima_jogada(mesa, mao, ultimo=1):
    """Falta só a carta do jogador 0 para a rodada acabar."""
    m = montar(mesa, mao, outra="", monte="")
    m.capturadas, m.ultimo_a_capturar = [[], cs("A♣")], ultimo
    return m


def test_a_ultima_jogada_da_rodada_nao_e_escopa():
    m = ultima_jogada("K♣", "5♣")
    joga(m, "5♣ K♣")
    assert m.situacao().placar == {0: 1, 1: 0}, "um ponto, o de mais cartas"


def test_o_que_sobra_na_mesa_e_de_quem_capturou_por_ultimo():
    m = ultima_jogada("K♣ 7♦", "2♣")
    joga(m, "2♣")
    assert m.situacao().placar == {0: 0, 1: 3}, "mais cartas, mais ouros e o 7♦"


def test_a_sobra_vai_para_quem_capturou_na_ultima_jogada():
    m = ultima_jogada("K♣ 7♦", "5♣")
    joga(m, "5♣ K♣")
    assert m.situacao().placar == {0: 3, 1: 0}


def test_empate_na_meta_joga_mais_uma_rodada():
    m = ultima_jogada("K♣", "2♣")
    m.placar, m.ultimo_a_capturar = [14, 14], 0
    m.capturadas = [cs("A♦ 3♣"), cs("7♦")]         # um ponto cada: mais cartas e o 7♦
    joga(m, "2♣")
    assert m.situacao().placar == {0: 15, 1: 15} and not m.situacao().terminou


def test_a_rodada_nova_comeca_com_o_seguinte():
    m = ultima_jogada("K♣ 7♦", "2♣")
    joga(m, "2♣")
    assert m.vez() == 1 and len(m.mesa) == 4 and m.escopas == [0, 0] and m.capturadas == [[], []]


def test_desfazer_a_escopa():
    m = montar("K♣", "5♦ 2♥ A♠")
    joga(m, "5♦ K♣")
    m.desfazer()
    assert m.mesa == cs("K♣") and m.escopas == [0, 0] and m.vez() == 0 and c("5♦") in m.maos[0]


# ---- inválidos ----

@pytest.mark.parametrize("cartas", [
    "2♥ K♣",            # não soma 15
    "5♥ K♣",            # o 5♥ não está na mão
    "5♦ K♠",            # o K♠ não está na mesa
    "5♦ 5♣ 5♣",         # o 5♣ duas vezes
])
def test_captura_recusada(cartas):
    m = montar("K♣ 5♣", "5♦ 2♥ A♠")
    antes = m.visao(0)
    with pytest.raises(JogadaIlegal):
        joga(m, cartas)
    assert m.visao(0) == antes, "a jogada recusada não muda nada"


def test_jogar_fora_da_vez():
    m = montar("K♣", "5♦ 2♥ A♠")
    with pytest.raises(JogadaIlegal):
        m.jogar(Jogada(1, "jogar", tuple(cs("4♣"))))


@pytest.mark.parametrize("jogadores", [1, 5])
def test_gente_de_menos_ou_de_mais(jogadores):
    with pytest.raises(ValueError):
        Escopa(jogadores=jogadores)
