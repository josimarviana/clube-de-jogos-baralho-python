"""A mesa da Cacheta (gui/arrumacao.py), com um motor de mentira: sem janela e sem Pygame."""
import random
import sys
from collections import Counter
from pathlib import Path

from apoio import c
from contrato import Jogada, Situacao, Visao

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "gui"))
from arrasto import ALTA, LARGA  # noqa: E402
from arrumacao import (LEQUE, LIXO, MONTE, MOSTRA_Y, Colega, Posta, RoteiroCacheta, arrumar_jogos, cena,  # noqa: E402
                       colunas, conciliar, lances, parada, por_naipe, por_valor)
from rodada import LARGURA_DA_MAO, MAO_Y, MARGEM  # noqa: E402


def cs(texto):
    return tuple(c(t) for t in texto.split())


def visao(mao, lixo, vez=0, monte=20, ana=9, carla=9):
    return Visao(0, vez, cs(mao), {1: ana, 2: carla}, {"monte": (None,) * monte, "lixo": cs(lixo)},
                 {0: 0, 1: 0, 2: 0}, {})


def compra(quem, origem):
    return Jogada(quem, "comprar", origem=origem)


def solta(quem, texto, tipo="descartar"):
    return Jogada(quem, tipo, cs(texto), destino="lixo")


def jogo_de_mentira(cartas):
    """Só trincas: basta para os testes, e não entrega a aula 17."""
    return len({x.valor for x in cartas}) == 1 and len({x.naipe for x in cartas}) == len(cartas)


class MotorDeMentira:
    """Cada linha da história é (a jogada, a visão depois dela). As legais da sua vez vêm à parte."""

    def __init__(self, historia, legais=None, vencedores=None):
        self.historia, self.legais, self.i, self.vencedores = historia, legais, 0, vencedores
        self.perguntas = 0

    def vez(self):
        return self.historia[self.i][1].vez

    def visao(self, jogador):
        v = self.historia[self.i][1]
        return v if jogador == 0 else Visao(jogador, v.vez, DELA, {}, v.mesa, v.placar, {})

    def jogadas_legais(self):
        self.perguntas += 1
        if self.vez() == 0 and self.legais:
            return list(self.legais)
        return [self.historia[self.i + 1][0]]

    def jogar(self, jogada):
        assert jogada == self.historia[self.i + 1][0], jogada
        self.i += 1

    def situacao(self):
        fim = self.vencedores is not None and self.i == len(self.historia) - 1
        return Situacao(fim, self.vencedores if fim else ())


DELA = cs("7♣ 7♠ 7♦ K♠")


class Mesa(RoteiroCacheta):
    eh_jogo = staticmethod(jogo_de_mentira)

    @staticmethod
    def formas(mao):
        return [[mao[:3], mao[3:]]]


def mesa(*historia, legais=None, vencedores=None):
    r = Mesa(lambda semente: MotorDeMentira(historia, legais, vencedores), 1)
    r.passar_o_tempo(0.0)
    return r


def na_ordem(r):
    return " ".join(str(p.carta) for p in r.minha())


def andar(r, agora=0.0):
    vistas = []
    for _ in range(10_000):
        r.passar_o_tempo(agora)
        if not r.ocupada:
            return vistas
        if not vistas or vistas[-1] != r.frase():
            vistas.append(r.frase())
        agora += 1 / 60
    raise AssertionError("a fila não acaba")


def ponto(r, lugar):
    _, x, y = r.na_mao()[lugar]
    return x + 5, y + 60


def mudar(r, de, ate):
    a, b = ponto(r, de), ponto(r, ate)
    assert r.apertar(a)
    r.soltar(b)


# ---------- a ordem que é só sua ----------

def postas(texto):
    return [Posta(x) for x in cs(texto)]


def test_o_que_ficou_nao_sai_do_lugar():
    minha = postas("7♥ 4♣ K♦")
    nova = conciliar(minha, cs("4♣ K♦ 7♥ 2♠"))
    assert [str(p.carta) for p in nova] == ["7♥", "4♣", "K♦", "2♠"] and nova[:3] == minha


def test_o_que_saiu_some_e_o_que_chegou_vai_para_o_fim():
    assert [str(p.carta) for p in conciliar(postas("7♥ 4♣ K♦"), cs("9♠ 7♥ K♦"))] == ["7♥", "K♦", "9♠"]


def test_duas_cartas_iguais_sao_duas():
    minha = postas("5♦ 4♣ 5♦")
    assert conciliar(minha, cs("5♦ 5♦ 4♣")) == minha
    assert conciliar(minha, cs("4♣ 5♦")) == minha[:2]
    assert [str(p.carta) for p in conciliar(minha[:1], cs("5♦ 5♦"))] == ["5♦", "5♦"]


def test_posta_so_e_igual_a_ela_mesma():
    a, b = postas("5♦ 5♦")
    assert a != b and a == a and a.carta == b.carta and [a, b].index(b) == 1


def test_conciliar_nunca_perde_nem_inventa_carta():
    rng, todas = random.Random(3), cs("5♦ 5♦ 4♣ 4♣ K♠ 2♥ * *")
    for _ in range(300):
        antes, depois = (rng.sample(todas, rng.randrange(9)) for _ in range(2))
        nova = conciliar([Posta(x) for x in antes], depois)
        assert Counter(p.carta for p in nova) == Counter(depois)


def test_as_duas_ordens_deixam_o_coringa_no_fim():
    mao = cs("* 7♦ 10♥ 7♣ A♥ 9♥")
    assert [str(x) for x in sorted(mao, key=por_naipe)] == ["7♣", "A♥", "9♥", "10♥", "7♦", "*"]
    assert [str(x) for x in sorted(mao, key=por_valor)] == ["A♥", "7♣", "7♦", "9♥", "10♥", "*"]


# ---------- os lances ----------

def test_do_lixo_todos_veem_e_do_monte_so_quem_comprou():
    antes = cena(visao("4♣ 5♦", "K♣ 9♠"))
    [a] = lances(antes, compra(1, "lixo"), cena(visao("4♣ 5♦", "K♣", ana=10)))
    [b] = lances(antes, compra(1, "monte"), cena(visao("4♣ 5♦", "K♣ 9♠", monte=19, ana=10)))
    [d] = lances(antes, compra(0, "monte"), cena(visao("4♣ 5♦ 5♦", "K♣ 9♠", monte=19)))
    assert (a.carta, b.carta, d.carta) == (c("9♠"), None, c("5♦"))


def test_nenhuma_carta_em_dois_lugares():
    antes = cena(visao("4♣ 5♦", "K♣ 9♠"))
    casos = [(compra(0, "monte"), visao("4♣ 5♦ 5♦", "K♣ 9♠", monte=19)), (compra(1, "lixo"), visao("4♣ 5♦", "K♣", ana=10)),
             (solta(0, "5♦"), visao("4♣", "K♣ 9♠ 5♦")), (solta(2, "2♠"), visao("4♣ 5♦", "K♣ 9♠ 2♠", carla=8))]

    def total(x):
        return len(x.mao) + sum(x.outros) + x.monte + len(x.lixo)
    for jogada, depois in casos:
        [lance] = lances(antes, jogada, cena(depois))
        assert total(parada(antes, lance)) == total(antes) - 1 == total(lance.depois) - 1


# ---------- arrumar ----------

UMA = (None, visao("4♣ 5♦ K♠ 5♦ 7♥", "9♠"))


def test_a_mao_comeca_na_ordem_em_que_as_cartas_chegaram():
    assert na_ordem(mesa(UMA)) == "4♣ 5♦ K♠ 5♦ 7♥"


def test_arrastar_muda_a_ordem_e_o_motor_nao_e_chamado():
    r = mesa(UMA)
    mudar(r, 4, 0)
    assert na_ordem(r) == "7♥ 4♣ 5♦ K♠ 5♦"
    mudar(r, 1, 3)
    assert na_ordem(r) == "7♥ 5♦ K♠ 4♣ 5♦" and r.motor.i == 0 and r.escolhida is None


def test_a_carta_segurada_e_a_de_cima():
    r = mesa((None, visao("4♣ 5♦ K♠ 5♦ 7♥ 2♣ 3♣ 8♠ 9♦ J♥", "9♠")))
    _, x, y = r.na_mao()[5]
    r.apertar((x + 2, y + 60))
    assert r.pega.posta is r.minha()[5]
    assert not r.apertar((x, y - 20)) and not r.apertar((5, 5))


def test_clique_escolhe_e_outro_clique_desfaz():
    r = mesa(UMA)
    r.apertar(ponto(r, 1))
    r.soltar((ponto(r, 1)[0] + 3, ponto(r, 1)[1]))
    assert r.escolhida is r.minha()[1] and na_ordem(r) == "4♣ 5♦ K♠ 5♦ 7♥"
    r.apertar(ponto(r, 1))
    r.soltar(ponto(r, 1))
    assert r.escolhida is None


def test_solta_no_meio_da_mesa_a_carta_volta():
    r = mesa(UMA)
    r.apertar(ponto(r, 2))
    r.soltar((60, 300))
    assert na_ordem(r) == "4♣ 5♦ K♠ 5♦ 7♥" and r.pega is None


def test_os_dois_botoes_de_arrumar():
    r = mesa(UMA)
    r.arrumar_por(por_naipe)
    assert na_ordem(r) == "4♣ 7♥ K♠ 5♦ 5♦"
    r.arrumar_por(por_valor)
    assert na_ordem(r) == "4♣ 5♦ 5♦ 7♥ K♠"


# ---------- jogar sem perder a ordem ----------

VOLTA = [(None, visao("4♣ 5♦ K♠ 5♦ 7♥", "9♠")), (compra(0, "monte"), visao("4♣ 5♦ K♠ 5♦ 7♥ 2♣", "9♠", monte=19)),
         (solta(0, "5♦"), visao("4♣ K♠ 5♦ 7♥ 2♣", "9♠ 5♦", vez=1, monte=19)),
         (compra(1, "lixo"), visao("4♣ K♠ 5♦ 7♥ 2♣", "9♠", vez=1, monte=19, ana=10)),
         (solta(1, "K♠"), visao("4♣ K♠ 5♦ 7♥ 2♣", "9♠ K♠", vez=2, monte=19)),
         (compra(2, "monte"), visao("4♣ K♠ 5♦ 7♥ 2♣", "9♠ K♠", vez=2, monte=18, carla=10)),
         (solta(2, "K♠"), visao("4♣ K♠ 5♦ 7♥ 2♣", "9♠ K♠ K♠", monte=18))]


def test_a_carta_comprada_chega_no_fim_da_sua_ordem():
    r = mesa(*VOLTA)
    mudar(r, 4, 0)
    r.comprar("monte")
    r.passar_o_tempo(1.0)
    assert na_ordem(r) == "7♥ 4♣ 5♦ K♠ 5♦" and r.trajeto() == [(c("2♣"), MONTE, (colunas(6)[-1], MAO_Y))]
    assert [x for _, x, _ in r.na_mao()] == colunas(6)[:5]        # o lugar dela já está vago
    r.apressar()
    assert na_ordem(r) == "7♥ 4♣ 5♦ K♠ 5♦ 2♣"


def comprada():
    r = mesa(*VOLTA)
    mudar(r, 4, 0)
    r.comprar("monte")
    r.apressar()
    return r                                                       # 7♥ 4♣ 5♦ K♠ 5♦ 2♣


def test_sai_a_que_a_pessoa_soltou_e_nao_a_outra_igual():
    r = comprada()
    fica, vai = r.minha()[2], r.minha()[4]
    r.apertar(ponto(r, 4))
    r.soltar((LIXO[0] + 50, LIXO[1] + 60))
    r.passar_o_tempo(1.0)
    assert na_ordem(r) == "7♥ 4♣ 5♦ K♠ 2♣" and fica in r.minha() and vai not in r.minha()
    assert r.trajeto()[0][0] == c("5♦") and r.trajeto()[0][1] != LEQUE[1] and r.trajeto()[0][2] == LIXO


def test_descartar_a_escolhida():
    r = comprada()
    r.apertar(ponto(r, 2))
    r.soltar(ponto(r, 2))
    lugar = next((x, y) for p, x, y in r.na_mao() if p is r.escolhida)
    r.descartar(r.escolhida)
    r.passar_o_tempo(1.0)
    assert na_ordem(r) == "7♥ 4♣ K♠ 5♦ 2♣" and r.trajeto() == [(c("5♦"), lugar, LIXO)] and r.escolhida is None


def test_as_outras_jogam_e_a_sua_mao_pode_mudar_no_meio():
    r = comprada()
    r.descartar(r.minha()[2])
    for hora in (1.0, 2.0):
        r.passar_o_tempo(hora)
    assert r.passo.quem == 1 and r.trajeto() == [(c("5♦"), LIXO, LEQUE[1])]
    assert [x for _, x, _ in r.na_mao()] == colunas(5)
    mudar(r, 4, 0)
    assert na_ordem(r) == "2♣ 7♥ 4♣ K♠ 5♦" and r.ocupada
    assert "Carla descarta" in andar(r, 3.0) and na_ordem(r) == "2♣ 7♥ 4♣ K♠ 5♦"


def test_o_que_a_mesa_conta():
    r = comprada()
    r.descartar(r.minha()[2])
    assert andar(r) == ["Você descarta", "Ana compra do lixo", "Ana descarta", "Carla compra", "Carla descarta"]
    assert r.cena == cena(VOLTA[-1][1])


def test_no_lixo_antes_de_comprar_nada_acontece():
    r = mesa(*VOLTA)
    r.apertar(ponto(r, 1))
    r.soltar((LIXO[0] + 50, LIXO[1] + 60))
    assert r.motor.i == 0 and len(r.minha()) == 5 and not r.ocupada


def test_rever_nao_desarruma_a_mao():
    r = comprada()
    r.descartar(r.minha()[2])
    r.apressar()
    mudar(r, 4, 0)
    feitas, r.escolhida = r.motor.i, r.minha()[1]
    r.rever()
    assert r.escolhida is None and r.saida is None
    r.passar_o_tempo(50.0)
    assert r.passo.tipo == "descartar" and na_ordem(r) == "2♣ 7♥ 4♣ K♠ 5♦"
    andar(r, 50.0)
    assert na_ordem(r) == "2♣ 7♥ 4♣ K♠ 5♦" and r.motor.i == feitas


def test_o_motor_responde_uma_vez_por_jogada():
    r = mesa(*VOLTA)
    for _ in range(60):
        r.opcoes(), r.frase(), r.da_fase("comprar")
    assert r.motor.perguntas == 1 and r.frase() == "Compre"
    r.comprar("monte")
    r.apressar()
    assert r.frase() == "Descarte" and r.motor.perguntas == 2


# ---------- bater ----------

BATE = [(None, visao("7♣ 7♥ 7♦ K♠", "9♠")), (solta(0, "K♠", "bater"), visao("7♣ 7♥ 7♦", "9♠ K♠"))]


def test_quem_diz_bati_e_a_pessoa():
    r = mesa(*BATE, legais=[solta(0, "7♣"), solta(0, "K♠"), solta(0, "K♠", "bater")], vencedores=(0,))
    r.bater()
    assert r.motor.i == 0 and r.aviso == ""                 # nenhuma carta escolhida
    r.escolhida = r.minha()[0]
    r.bater()
    assert r.motor.i == 0 and r.aviso and r.escolhida is r.minha()[0]
    r.apertar(ponto(r, 3))
    r.soltar(ponto(r, 3))
    assert r.aviso == ""
    r.bater()
    r.passar_o_tempo(1.0)
    r.passar_o_tempo(2.0)
    assert r.passo.tipo == "mostrar" and r.mostrada().mostra == () and len(r.trajeto()) == 3
    r.rever()
    assert andar(r, 2.0) == ["Você bate!"] and r.frase() == "Você bateu" and r.vitorias["Você"] == 1
    assert r.cena.mostra[0] == cs("7♣ 7♥ 7♦") and r.minha() == []


def test_rever_a_batida_traz_a_mao_como_estava():
    r = mesa(*BATE, legais=[solta(0, "K♠"), solta(0, "K♠", "bater")], vencedores=(0,))
    mudar(r, 2, 0)
    mudar(r, 3, 1)
    r.escolhida = r.minha()[1]
    r.bater()
    r.apressar()
    assert r.minha() == [] and r.cena.mostra
    r.rever()
    assert na_ordem(r) == "7♦ K♠ 7♣ 7♥"
    andar(r)
    assert r.cena.mostra and r.vitorias["partidas"] == 1


def test_a_mao_da_carla_quem_mostra_e_a_carla():
    """A visão da sua cadeira não traz as cartas dela, nem no fim. Quem bate abaixa a mão."""
    r = mesa((None, visao("4♣ 5♦", "9♠")), (solta(0, "5♦"), visao("4♣", "9♠ 5♦", vez=2, carla=4)),
             (solta(2, "K♠", "bater"), visao("4♣", "9♠ 5♦ K♠", carla=3)), vencedores=(2,))
    r.descartar(r.minha()[1])
    assert andar(r) == ["Você descarta", "Carla bate!"]
    assert r.frase() == "Carla bateu" and r.cena.mostra[0] == cs("7♣ 7♠ 7♦") and r.cena.outros == (0, 9, 0)
    assert na_ordem(r) == "4♣" and r.vitorias["Carla"] == 1


def test_sem_a_funcao_da_aula_18_a_mao_aparece_inteira():
    class SemFormas(Mesa):
        @staticmethod
        def formas(mao):
            raise NotImplementedError("aula 18: escreva aqui")
    r = SemFormas(lambda semente: MotorDeMentira(BATE, None, (0,)), 1)
    r.escolhida = r.minha()[3]
    r.descartar(r.escolhida, tipo="bater")
    r.apressar()
    assert r.erro == "" and r.cena.mostra == (cs("7♣ 7♥ 7♦"),)


def test_o_monte_acaba_e_ninguem_bate():
    r = mesa((None, visao("4♣ 5♦", "9♠", monte=0)), (solta(0, "5♦"), visao("4♣", "9♠ 5♦", vez=1, monte=0)), vencedores=())
    r.descartar(r.minha()[1])
    r.apressar()
    assert r.frase() == "O monte acabou: empate" and r.vitorias["empate"] == r.vitorias["partidas"] == 1


# ---------- onde fica cada coisa ----------

def test_a_mao_cabe_com_ate_onze_cartas():
    for n in range(1, 12):
        xs = colunas(n)
        assert len(xs) == n and xs == sorted(set(xs)) and xs[0] >= MARGEM and xs[-1] + LARGA <= MARGEM + LARGURA_DA_MAO
    assert colunas(11)[0] < MARGEM + 10 and colunas(11)[-1] + LARGA > MARGEM + LARGURA_DA_MAO - 10


def test_os_jogos_de_quem_bate_cabem_e_nao_encostam_na_mao():
    for tamanhos in ((3, 3, 3), (3, 3, 4)):
        itens = arrumar_jogos([DELA[:1] * n for n in tamanhos])
        assert itens[0].x >= MARGEM and itens[-1].x + LARGA <= MARGEM + LARGURA_DA_MAO
        assert itens[3].x > itens[2].x + LARGA and LIXO[1] + ALTA + 30 < MOSTRA_Y < MAO_Y - ALTA
    assert arrumar_jogos(()) == []


def test_motor_sem_a_aula_vira_frase():
    def criar(semente):
        raise NotImplementedError("aula 18: escreva aqui")
    r = Mesa(criar, 1)
    r.comprar("monte")
    r.bater()
    assert r.frase() == "Falta escrever uma parte do motor (aula 18)" and r.minha() == [] and not r.apertar((400, 600))


# ---------- a Ana e a Carla da mesa ----------

def escolhe(mao, jogadas, lixo="9♠", semente=1):
    v = Visao(1, 1, cs(mao), {}, {"lixo": cs(lixo)}, {}, {})
    return Colega(random.Random(semente), jogo_de_mentira).escolher(v, jogadas)


def test_quem_pode_bater_bate():
    assert escolhe("7♣ 7♠ 7♦ K♠", [solta(1, "7♣"), solta(1, "K♠"), solta(1, "K♠", "bater")]).tipo == "bater"


def test_do_lixo_so_quando_fecha_jogo():
    duas = [compra(1, "monte"), compra(1, "lixo")]
    assert escolhe("7♣ 7♠ K♠", duas, "7♦").origem == "lixo"
    assert escolhe("7♣ 7♠ K♠", duas, "7♣").origem == "monte"                # igual não faz trinca
    assert escolhe("7♣ 7♠ 7♦ K♠", duas, "7♥").origem == "monte"             # o jogo já estava pronto
    assert escolhe("7♣ 7♠ K♠", duas[:1], "7♦").origem == "monte"


def test_descarta_a_que_menos_combina():
    mao = "7♣ 7♠ 7♦ K♠ 4♥ 5♥"
    todas = [solta(1, t) for t in mao.split()]
    assert {escolhe(mao, todas, semente=s) for s in range(20)} == {solta(1, "K♠")}
    mao = "7♣ 7♠ 7♦ 3♥ 4♥ 5♥ 6♥"                            # as do jogo pronto têm menos vizinhas, e ficam
    todas = [solta(1, t) for t in mao.split()]
    assert {escolhe(mao, todas, semente=s) for s in range(20)} == {solta(1, "3♥"), solta(1, "6♥")}
    mao = "7♣ 7♠ 7♦ 4♥ 5♥ *"
    assert escolhe(mao, [solta(1, t) for t in mao.split()]).cartas[0] in cs("4♥ 5♥")


def test_a_carla_mostra_a_mao_sem_a_carta_que_saiu():
    colega = Colega(random.Random(1), jogo_de_mentira)
    colega.mao = cs("5♦ 7♣ 5♦")
    assert colega.mostrar(solta(2, "5♦", "bater")) == [c("7♣"), c("5♦")]
