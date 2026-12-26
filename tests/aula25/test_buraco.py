"""Aula 25. O Buraco jogável: comprar, baixar, descartar, o morto, a batida e a conta da rodada.

Alguns testes montam a mesa à mão, pelos atributos que a docstring do Buraco descreve.
"""
from collections import Counter

import pytest
from apoio import c, cs, partida_aleatoria
from contrato import Jogada, JogadaIlegal

from baralho.buraco import REGRAS, Buraco

LIMPA = "4♥ 5♥ 6♥ 7♥ 8♥ 9♥ 10♥"
SUJA = "4♥ 5♥ 6♥ 2♣ 8♥ 9♥ 10♥"


@pytest.fixture(params=list(REGRAS))
def regras(request):
    return REGRAS[request.param]


def montar(mao, jogos=(), regras=REGRAS["padrao"], fase="baixar", morto=False, lixo=""):
    """A vez do jogador 0, com a mão, os jogos da dupla e o lixo escolhidos."""
    m = Buraco(regras, 0)
    m.maos[0] = cs(mao)
    m.jogos[0] = [cs(j) for j in jogos]
    m.lixo = cs(lixo)
    m.fase = fase
    if morto:
        m.pegou_morto[0] = True
        m.mortos.pop()
    return m


def joga(m, tipo, cartas="", origem="", destino=""):
    m.jogar(Jogada(m.vez(), tipo, tuple(cs(cartas)), origem, destino))


def recusa(m, tipo, cartas="", origem="", destino=""):
    antes = (m.visao(0), m.cartas_em_jogo())
    with pytest.raises(JogadaIlegal):
        joga(m, tipo, cartas, origem, destino)
    assert (m.visao(0), m.cartas_em_jogo()) == antes and m.historico == ()


# ---- normais ----

def test_o_comeco_da_rodada(regras):
    m = Buraco(regras, 3)
    v = m.visao(0)
    assert m.jogadores() == (0, 1, 2, 3) and m.vez() == 0 and m.fase == "comprar"
    assert len(v.mao) == 11 and v.cartas_dos_outros == {1: 11, 2: 11, 3: 11}
    assert v.mesa["morto-0"] == v.mesa["morto-1"] == (None,) * 11
    assert len(v.mesa["monte"]) == 108 - 66 and v.mesa["lixo"] == () and v.placar == {0: 0, 1: 0}


def test_um_turno_inteiro(regras):
    m = Buraco(regras, 0)
    m.maos[0] = cs("5♣ 6♣ 7♣ 8♣ K♦ 3♠")
    m.monte.append(c("9♣"))
    joga(m, "comprar", origem="monte")
    assert m.maos[0][-1] == c("9♣") and m.fase == "baixar" and m.vez() == 0
    joga(m, "baixar", "5♣ 6♣ 7♣")
    joga(m, "acrescentar", "8♣ 9♣", destino="jogo-0-0")
    assert Counter(m.jogos[0][0]) == Counter(cs("5♣ 6♣ 7♣ 8♣ 9♣")) and m.jogos[1] == []
    joga(m, "descartar", "K♦")
    assert m.lixo == cs("K♦") and m.maos[0] == cs("3♠") and m.vez() == 1 and m.fase == "comprar"


def test_no_lixo_aberto_leva_se_tudo():
    m = montar("3♦ K♠", regras=REGRAS["aberto"], fase="comprar", lixo="4♣ 9♣")
    joga(m, "comprar", origem="lixo")
    assert Counter(m.maos[0]) == Counter(cs("3♦ K♠ 4♣ 9♣")) and m.lixo == [] and m.fase == "baixar"


def test_no_lixo_fechado_a_carta_de_cima_vai_para_a_mesa():
    m = montar("7♣ 8♣ K♠ K♦", fase="comprar", lixo="4♦ 9♣")
    joga(m, "comprar", "7♣ 8♣", origem="lixo")
    assert Counter(m.jogos[0][0]) == Counter(cs("7♣ 8♣ 9♣"))
    assert Counter(m.maos[0]) == Counter(cs("K♠ K♦ 4♦")) and m.lixo == [] and m.fase == "baixar"


def test_no_lixo_fechado_a_carta_de_cima_encosta_num_jogo():
    m = montar("K♠ K♦", ["6♣ 7♣ 8♣"], fase="comprar", lixo="4♦ 9♣")
    joga(m, "comprar", origem="lixo", destino="jogo-0-0")
    assert Counter(m.jogos[0][0]) == Counter(cs("6♣ 7♣ 8♣ 9♣")) and Counter(m.maos[0]) == Counter(cs("K♠ K♦ 4♦"))


def test_a_batida_da_carla(regras):
    """O 3♥ encosta, o 2♥ volta a ser 2, a canastra fica limpa, e a dupla bate."""
    m = montar("3♥ K♣", ["2♥ 4♥ 5♥ 6♥ 7♥ 8♥", "9♠ 10♠ J♠"], regras, morto=True)
    m.maos[2] = cs("7♣ 4♣ K♦")
    m.placar = [0, 500]
    joga(m, "acrescentar", "3♥", destino="jogo-0-0")
    joga(m, "bater", "K♣")
    assert m.placar[0] == 245 + 30 + 100 - 20 and m.rodada == 1 and m.jogos == [[], []]
    assert m.vez() == 1 and not m.situacao().terminou


def test_a_conta_da_rodada(regras):
    m = Buraco(regras, 0)
    m.jogos = [[cs(LIMPA), cs("9♦ * J♦")], [cs(SUJA)]]
    m.maos = [cs("A♣"), cs("K♠ 3♦"), cs("* 5♣"), []]
    m.pegou_morto = [True, False]
    assert m.pontos_da_rodada() == [250 + 40 - 15 - 25, 155 - 15 - 100]
    m.bateu = 1
    assert m.pontos_da_rodada() == [250, 40 + 100]


@pytest.mark.parametrize("semente", [1, 2, 3])
def test_partidas_ao_acaso_com_as_invariantes(regras, semente):
    partida_aleatoria(Buraco(regras, semente), semente, limite=90)


# ---- de limite ----

def test_quem_esvazia_a_mao_baixando_pega_o_morto_e_continua(regras):
    m = montar("5♣ 6♣ 7♣", regras=regras)
    joga(m, "baixar", "5♣ 6♣ 7♣")
    assert len(m.maos[0]) == 11 and len(m.mortos) == 1 and m.pegou_morto == [True, False]
    assert m.vez() == 0 and m.fase == "baixar"


def test_quem_esvazia_a_mao_descartando_pega_o_morto_e_passa(regras):
    m = montar("K♦", regras=regras)
    joga(m, "descartar", "K♦")
    assert len(m.maos[0]) == 11 and m.pegou_morto == [True, False] and m.vez() == 1


def test_a_vitoria_e_de_quem_tem_mais_e_nao_de_quem_bateu(regras):
    m = montar("K♣", [LIMPA], regras, morto=True)
    m.placar = [2900, 3900]
    joga(m, "bater", "K♣")
    assert min(m.placar) >= 3000
    s = m.situacao()
    assert s.terminou and s.vencedores == (1, 3) and m.jogadas_legais() == []


def test_os_dois_passam_de_3000_e_vence_o_maior(regras):
    m = montar("3♥ K♣", ["2♥ 4♥ 5♥ 6♥ 7♥ 8♥", "9♠ 10♠ J♠"], regras, morto=True)
    m.maos[1:] = [cs("A♣ K♠ 3♦"), cs("7♣ 4♣ K♦"), cs("Q♥ 4♠")]
    m.jogos[1] = [cs("5♦ 6♦ 7♦ 8♦ 9♦ 10♦ *"), cs("Q♣ Q♦ Q♠")]
    m.pegou_morto = [True, True]
    m.placar = [2710, 2855]
    joga(m, "acrescentar", "3♥", destino="jogo-0-0")
    joga(m, "bater", "K♣")
    assert m.placar == [3065, 3005] and m.situacao().vencedores == (0, 2)


def test_empatadas_acima_da_meta_jogam_outra_rodada(regras):
    m = montar("K♣", [LIMPA], regras, morto=True)
    m.maos[1:] = [[], [], []]
    m.pegou_morto = [True, True]
    m.placar = [3000, 3350]
    joga(m, "bater", "K♣")
    assert m.placar == [3350, 3350] and not m.situacao().terminou and m.rodada == 1


def test_acabou_o_monte_o_morto_vira_monte(regras):
    m = montar("K♦ 3♠", regras=regras)
    m.monte = []
    joga(m, "descartar", "K♦")
    assert len(m.monte) == 11 and len(m.mortos) == 1 and m.rodada == 0


def test_sem_monte_e_sem_morto_a_rodada_acaba(regras):
    m = montar("K♦ 3♠", regras=regras)
    m.monte, m.mortos = [], []
    m.maos[1:] = [cs("A♣"), [], []]
    joga(m, "descartar", "K♦")
    assert m.rodada == 1 and m.placar == [-5 - 100, -15 - 100] and m.vez() == 1


def test_desfazer_a_batida(regras):
    m = montar("K♣", [LIMPA], regras, morto=True)
    antes = m.visao(0)
    joga(m, "bater", "K♣")
    m.desfazer()
    assert m.visao(0) == antes and m.maos[0] == cs("K♣")


def test_o_coringa_ainda_cabe_depois_que_o_2_volta_a_ser_2(regras):
    m = montar("* K♦ 9♣", ["2♥ 3♥ 4♥ 5♥"], regras)
    assert Jogada(0, "acrescentar", (c("*"),), "", "jogo-0-0") in m.jogadas_legais()


def test_toda_jogada_listada_e_legal(regras):
    m = Buraco(regras, 5)
    for _ in range(40):
        jogadas = m.jogadas_legais()
        assert jogadas and len(set(jogadas)) == len(jogadas) and all(m.eh_legal(j) for j in jogadas)
        m.jogar(jogadas[len(jogadas) // 2])


# ---- inválidos ----

def test_nao_bate_sem_canastra_limpa(regras):
    recusa(montar("K♣", [SUJA], regras, morto=True), "bater", "K♣")


def test_nao_bate_com_seis_cartas_limpas(regras):
    recusa(montar("K♣", ["4♥ 5♥ 6♥ 7♥ 8♥ 9♥"], regras, morto=True), "bater", "K♣")


def test_nao_bate_sem_o_morto(regras):
    recusa(montar("K♣", [LIMPA], regras), "bater", "K♣")


def test_so_se_bate_com_a_ultima_carta(regras):
    recusa(montar("K♣ 3♠", [LIMPA], regras, morto=True), "bater", "K♣")


def test_a_ultima_carta_nao_sai_como_descarte_comum(regras):
    recusa(montar("K♣", [LIMPA], regras, morto=True), "descartar", "K♣")


def test_nao_se_baixa_tudo_sem_poder_bater(regras):
    recusa(montar("5♣ 6♣ 7♣", [LIMPA], regras, morto=True), "baixar", "5♣ 6♣ 7♣")
    recusa(montar("5♣ 6♣ 7♣ K♦", [SUJA], regras, morto=True), "baixar", "5♣ 6♣ 7♣")


def test_primeiro_compra_e_uma_vez_so(regras):
    recusa(montar("K♣ 3♠", regras=regras, fase="comprar"), "descartar", "K♣")
    recusa(montar("K♣ 3♠", regras=regras), "comprar", origem="monte")


def test_no_lixo_fechado_nao_se_leva_sem_usar_a_carta_de_cima():
    m = montar("3♦ 4♦ 5♦ K♠", fase="comprar", lixo="9♣")
    recusa(m, "comprar", origem="lixo")
    recusa(m, "comprar", "3♦ 4♦", origem="lixo")


def test_nao_ha_lixo_para_comprar(regras):
    recusa(montar("3♦ K♠", regras=regras, fase="comprar"), "comprar", origem="lixo")


def test_carta_de_fora_e_jogo_de_fora(regras):
    m = montar("5♣ 6♣ K♦ K♦", ["6♠ 7♠ 8♠"], regras)
    m.jogos[1] = [cs("7♣ 8♣ 9♣")]
    recusa(m, "baixar", "5♣ 6♣ 7♣")
    recusa(m, "baixar", "K♦ K♦ K♦")
    recusa(m, "acrescentar", "6♣", destino="jogo-1-0")
    recusa(m, "acrescentar", "6♣", destino="jogo-0-7")
    recusa(m, "acrescentar", "5♣", destino="jogo-0-0")


def test_fora_da_vez(regras):
    m = Buraco(regras, 0)
    with pytest.raises(JogadaIlegal):
        m.jogar(Jogada(1, "comprar", (), "monte"))
