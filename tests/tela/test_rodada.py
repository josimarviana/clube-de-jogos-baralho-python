"""A rodada dos colegas (gui/rodada.py), com um motor de mentira: sem janela e sem Pygame."""
import random
import sys
from pathlib import Path

from apoio import c
from contrato import Jogada, Situacao, Visao

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "gui"))
from arrasto import LARGA, achar  # noqa: E402
from rodada import (ERGUIDA, EU, FORA, LARGURA_DA_MAO, LEQUE, MAO_Y, MARGEM, MONTE, VAZA, Cena, Colega,  # noqa: E402
                    RoteiroRodada, arrumar_mao, cena, lances, parada, trajeto)


def visao(mao, outros, vaza="", monte=10, fora=0, vez=0):
    """visao("7♥ 5♣", (4, 5, 5), "0:K♥ 1:2♥"): na vaza, quem jogou e a carta."""
    pares = [t.split(":") for t in vaza.split()]
    return Visao(0, vez, tuple(c(t) for t in mao.split()), {i + 1: n for i, n in enumerate(outros)},
                 {"monte": (None,) * monte, "vaza": tuple(c(x) for _, x in pares), "fora": (c("A♣"),) * fora},
                 {0: len(mao.split()), **{i + 1: n for i, n in enumerate(outros)}},
                 {"vaza_de": tuple(int(j) for j, _ in pares), "naipe": ""})


def joga(quem, carta):
    return Jogada(quem, "jogar", (c(carta),))


COMPRA = [Jogada(j, "comprar") for j in range(4)]
PASSA = [Jogada(j, "passar") for j in range(4)]

# uma vaza inteira: você sai com o K♥; a Ana segue; o Bruno compra e segue; a Carla fecha
HISTORIA = [
    (None, visao("K♥ 5♣", (2, 2, 2))),
    (joga(0, "K♥"), visao("5♣", (2, 2, 2), "0:K♥", vez=1)),
    (joga(1, "2♥"), visao("5♣", (1, 2, 2), "0:K♥ 1:2♥", vez=2)),
    (COMPRA[2], visao("5♣", (1, 3, 2), "0:K♥ 1:2♥", monte=9, vez=2)),
    (joga(2, "9♥"), visao("5♣", (1, 2, 2), "0:K♥ 1:2♥ 2:9♥", monte=9, vez=3)),
    (joga(3, "3♥"), visao("5♣", (1, 2, 1), monte=9, fora=4, vez=0)),
]


class MotorDeMentira:
    """Segue a história: cada linha é (a jogada que se espera, a sua visão depois dela)."""

    def __init__(self, historia, vencedores=None):
        self.historia, self.i, self.vencedores, self.pedidas = historia, 0, vencedores, []

    def vez(self):
        return self.historia[self.i][1].vez

    def visao(self, jogador):
        self.pedidas.append(jogador)
        return self.historia[self.i][1]

    def jogadas_legais(self):
        return [self.historia[self.i + 1][0]] if self.i + 1 < len(self.historia) else []

    def jogar(self, jogada):
        assert jogada == self.historia[self.i + 1][0]
        self.i += 1

    def situacao(self):
        fim = self.vencedores is not None and self.i == len(self.historia) - 1
        return Situacao(fim, self.vencedores if fim else ())


def partida(historia=HISTORIA, vencedores=None):
    return RoteiroRodada(lambda semente: MotorDeMentira(historia, vencedores), 1)


def ate_parar(r, agora=0.0):
    """Deixa o tempo passar. Devolve as cenas e as frases que apareceram, sem repetir."""
    vistas = []
    for _ in range(10_000):
        r.passar_o_tempo(agora)
        if not r.ocupada:
            return vistas
        if not vistas or vistas[-1] != (r.cena, r.frase()):
            vistas.append((r.cena, r.frase()))
        agora += 1 / 60
    raise AssertionError("a fila não acaba")


def cenas(historia):
    return [cena(v) for _, v in historia]


# ---------- uma jogada, um ou mais lances ----------

def test_a_visao_vira_cena():
    assert cenas(HISTORIA)[3] == Cena((c("5♣"),), (0, 1, 3, 2), ((0, c("K♥")), (1, c("2♥"))), 9, 0)


def test_quem_joga_leva_a_carta_para_a_vaza():
    cs = cenas(HISTORIA)
    for i in (1, 2, 4):
        [lance] = lances(cs[i - 1], HISTORIA[i][0], cs[i])
        assert (lance.tipo, lance.quem, lance.carta) == ("jogar", HISTORIA[i][0].jogador, HISTORIA[i][0].cartas[0])
        assert lance.depois == cs[i]            # a conta da mesa e a do motor dão a mesma cena


def test_a_ultima_carta_da_vaza_aparece_antes_de_recolher():
    cs = cenas(HISTORIA)
    ultima, fim = lances(cs[4], HISTORIA[5][0], cs[5])
    assert ultima.carta == c("3♥") and ultima.depois.vaza == (*cs[4].vaza, (3, c("3♥")))
    assert ultima.depois.outros == (0, 1, 2, 1) and ultima.depois.fora == 0
    assert (fim.tipo, fim.quem, fim.carta, fim.depois) == ("recolher", None, None, cs[5])


def test_a_carta_que_o_colega_compra_e_segredo():
    cs = cenas(HISTORIA)
    [lance] = lances(cs[2], HISTORIA[3][0], cs[3])
    assert (lance.tipo, lance.quem, lance.carta) == ("comprar", 2, None)


def test_a_carta_que_voce_compra_aparece():
    antes, depois = cena(visao("5♣ 9♦", (1, 1, 1))), cena(visao("5♣ 9♦ 2♠", (1, 1, 1), monte=9))
    [lance] = lances(antes, COMPRA[0], depois)
    assert lance.carta == c("2♠") and lance.depois == depois


def test_passar_tambem_pode_fechar_a_vaza():
    antes, depois = cena(visao("5♣", (1, 1, 1), "0:K♥ 1:2♥ 2:3♥", 0)), cena(visao("5♣", (1, 1, 1), "", 0, 3))
    assert [(x.tipo, x.quem) for x in lances(antes, PASSA[3], depois)] == [("passar", 3), ("recolher", None)]
    [so_um] = lances(antes, PASSA[3], antes)
    assert so_um.depois == antes


# ---------- onde e por onde ----------

def test_a_sua_mao_fica_por_naipe_e_valor():
    mao = [c(t) for t in "A♦ 3♠ K♣ 10♣ 2♦ 9♣ Q♣".split()]
    assert [str(i.carta) for i in arrumar_mao(mao)] == "9♣ 10♣ Q♣ K♣ 3♠ 2♦ A♦".split()


def test_a_mao_cabe_com_qualquer_tamanho():
    todas = [c(v + n) for n in "♣♥♠♦" for v in "2 3 4 5 6 7 8 9 10 J Q K A".split()]
    for n in range(1, 53):
        itens = arrumar_mao(todas[:n])
        assert itens[0].x >= MARGEM and itens[-1].x + LARGA <= MARGEM + LARGURA_DA_MAO
        assert all(achar(itens, (i.x + 5, i.y + 60)) == i for i in itens)       # dá para clicar em todas
        assert abs((itens[0].x - MARGEM) - (MARGEM + LARGURA_DA_MAO - itens[-1].x - LARGA)) <= 1
    assert arrumar_mao([]) == []


def test_so_a_carta_que_se_pode_jogar_sobe():
    ys = {str(i.carta): i.y for i in arrumar_mao([c("5♣"), c("K♥")], [c("K♥")])}
    assert ys == {"5♣": MAO_Y, "K♥": MAO_Y - ERGUIDA}


def test_o_trajeto_de_cada_lance():
    cs = cenas(HISTORIA)
    minha = next((i.x, i.y) for i in arrumar_mao(cs[0].mao) if i.carta == c("K♥"))
    assert trajeto(cs[0], lances(cs[0], HISTORIA[1][0], cs[1])[0]) == [(c("K♥"), minha, VAZA[0])]
    assert trajeto(cs[1], lances(cs[1], HISTORIA[2][0], cs[2])[0]) == [(c("2♥"), LEQUE[1], VAZA[1])]
    assert trajeto(cs[2], lances(cs[2], HISTORIA[3][0], cs[3])[0]) == [(None, MONTE, LEQUE[2])]
    ultima, fim = lances(cs[4], HISTORIA[5][0], cs[5])
    assert trajeto(ultima.depois, fim) == [(carta, VAZA[j], FORA) for j, carta in ultima.depois.vaza]
    assert trajeto(cs[4], lances(cs[4], PASSA[3], cs[4])[0]) == []


def test_nenhuma_carta_em_dois_lugares():
    cs = cenas(HISTORIA)
    assert parada(cs[0], lances(cs[0], HISTORIA[1][0], cs[1])[0]).mao == (c("5♣"),)
    assert parada(cs[1], lances(cs[1], HISTORIA[2][0], cs[2])[0]).outros == (0, 1, 2, 2)
    assert parada(cs[2], lances(cs[2], HISTORIA[3][0], cs[3])[0]).monte == 9
    ultima, fim = lances(cs[4], HISTORIA[5][0], cs[5])
    assert parada(ultima.depois, fim).vaza == ()
    passe = lances(cs[4], PASSA[3], cs[4])[0]
    assert parada(cs[4], passe) == cs[4]


# ---------- a rodada ----------

def test_a_mesa_conta_a_rodada_lance_por_lance():
    r = partida()
    r.jogar(HISTORIA[1][0])
    assert r.motor.i == 5 and r.cena == cenas(HISTORIA)[0]         # o motor já acabou; a mesa nem começou
    vistas = ate_parar(r)
    assert [f for _, f in vistas] == ["Você joga", "Ana joga", "Bruno compra", "Bruno joga", "Carla joga", "Fim da vaza"]
    assert [v[0] for v in vistas[:5]] == cenas(HISTORIA)[:5] and len(vistas[5][0].vaza) == 4
    assert r.cena == cenas(HISTORIA)[5] and r.frase() == "Sua vez" and r.placar[0] == 1


def test_a_tela_so_conhece_a_sua_visao():
    r = partida()
    r.motor.pedidas.clear()
    r.jogar(HISTORIA[1][0])
    # uma visão de cada colega, para ele escolher; todas as outras são a sua
    assert [j for j in r.motor.pedidas if j != EU] == [1, 2, 2, 3]
    assert r.motor.pedidas.count(EU) == 5


def test_com_a_mesa_em_movimento_nao_ha_jogada():
    r = partida()
    r.jogar(HISTORIA[1][0])
    assert r.opcoes() == [] and not r.so_comprando
    r.jogar(HISTORIA[1][0])
    assert r.motor.i == 5
    r.apressar()
    assert r.cena == cenas(HISTORIA)[5] and not r.ocupada


def test_comprar_nao_faz_ninguem_esperar():
    r = partida([(None, visao("5♣", (1, 1, 1), "3:K♥")), (COMPRA[0], visao("5♣ 2♠", (1, 1, 1), "3:K♥", 9)),
                 (COMPRA[0], visao("5♣ 2♠ 3♥", (1, 1, 1), "3:K♥", 8))])
    assert not r.so_comprando
    r.jogar(COMPRA[0])
    assert r.so_comprando
    r.passar_o_tempo(1.0)
    assert r.so_comprando and r.frase() == "Você compra" and r.duracao < 0.2


def test_rever_conta_a_mesma_rodada_sem_o_motor():
    r = partida()
    r.rever()
    assert not r.ocupada                    # nada foi jogado ainda
    r.jogar(HISTORIA[1][0])
    primeira = ate_parar(r)
    r.motor = None
    r.rever()
    r.motor = MotorDeMentira(HISTORIA)
    r.motor.i = 5
    assert ate_parar(r, 100.0) == primeira


def test_rever_mostra_so_a_ultima_rodada():
    r = partida([(None, visao("5♣", (1, 1, 1), "3:K♥")), (COMPRA[0], visao("5♣ 2♠", (1, 1, 1), "3:K♥", 9)),
                 (COMPRA[0], visao("5♣ 2♠ 3♥", (1, 1, 1), "3:K♥", 8))])
    for _ in range(2):
        r.jogar(COMPRA[0])
        ate_parar(r)
    r.rever()
    assert [x.carta for x in r.fila] == [c("3♥")] and len(r.cena.mao) == 2


def test_se_a_vez_comeca_com_outro_ele_joga():
    r = partida([(None, visao("5♣", (2, 1, 1), vez=3)), (joga(3, "4♠"), visao("5♣", (2, 1, 0), "3:4♠"))])
    assert [x.quem for x in r.fila] == [3]
    ate_parar(r)
    assert r.cena.vaza == ((3, c("4♠")),) and r.vaza_de() == "♠"


def test_quem_saiu_ve_os_outros_ate_o_fim():
    r = partida([(None, visao("5♣", (1, 1, 2), "3:K♣")), (joga(0, "5♣"), visao("", (1, 1, 2), "3:K♣ 0:5♣", vez=1)),
                 (joga(1, "2♣"), visao("", (0, 1, 2), "3:K♣ 0:5♣ 1:2♣", vez=2)),
                 (joga(2, "3♣"), visao("", (0, 0, 2), fora=4, vez=3))], vencedores=(0, 1, 2))
    r.jogar(joga(0, "5♣"))
    assert r.vitorias["partidas"] == 0
    ate_parar(r)
    r.apressar()
    assert r.frase() == "Burro: Carla" and r.vitorias["partidas"] == 1 and r.vitorias["burro"] == 0


def test_as_frases_do_fim():
    fim = [(None, visao("5♣", (1, 1, 1))), (joga(0, "5♣"), visao("", (0, 0, 0), fora=4))]
    for vencedores, frase, burro in (((1, 2, 3), "Você é o burro", 1), ((), "Ninguém é o burro", 0)):
        r = partida(fim, vencedores)
        r.jogar(joga(0, "5♣"))
        assert r.vitorias["partidas"] == 0
        ate_parar(r)
        assert r.frase() == frase and r.vitorias["burro"] == burro


def test_a_carta_clicada():
    r = partida()
    itens = arrumar_mao(r.cena.mao)
    assert [str(i.carta) for i in itens] == ["5♣", "K♥"]
    assert r.clicada(itens[1]) == HISTORIA[1][0]
    assert r.clicada(itens[0]) is None and r.clicada(None) is None


# ---------- o motor do estudante pode ter erro ----------

def test_a_vez_que_nao_volta_vira_frase():
    class Preso(MotorDeMentira):
        vez = lambda self: 1  # noqa: E731
        jogar = lambda self, jogada: None  # noqa: E731
    r = RoteiroRodada(lambda semente: Preso([(None, visao("5♣", (1, 1, 1), "1:2♥ 2:3♥")), (PASSA[1], None)]), 1)
    assert r.frase() == "O motor parou: RuntimeError: a vez não volta para você" and not r.ocupada


def test_motor_que_quebra_no_meio_da_rodada():
    r = partida()

    def quebra(jogador):
        if r.motor.i == 2:                  # depois que a Ana já jogou
            raise NotImplementedError("aula 13: escreva aqui")
        return HISTORIA[r.motor.i][1]
    r.motor.visao = quebra
    r.jogar(HISTORIA[1][0])
    assert r.frase() == "Falta escrever uma parte do motor (aula 13)" and not r.ocupada
    r.jogar(HISTORIA[1][0])
    assert r.opcoes() == []


# ---------- os colegas ----------

def test_o_colega_sai_do_naipe_que_mais_tem():
    jogadas = [joga(1, t) for t in "2♥ 5♣ 9♣ K♣ 3♦".split()]
    saiu = {str(Colega(random.Random(s)).escolher(None, jogadas).cartas[0]) for s in range(60)}
    assert saiu == {"5♣", "9♣", "K♣"}


def test_o_colega_compra_e_passa_quando_e_so_o_que_ha():
    assert Colega(random.Random(1)).escolher(None, [COMPRA[1]]) == COMPRA[1]


def test_a_mesma_semente_da_os_mesmos_colegas():
    escolhas = [[r.colegas[1].rng.random(), r.colegas[2].rng.random()] for r in (partida(), partida())]
    assert escolhas[0] == escolhas[1] and escolhas[0][0] != escolhas[0][1]
