"""A mesa do Buraco (gui/tentativa.py), com um motor de mentira: sem janela e sem Pygame."""
import random
import sys
from dataclasses import replace
from pathlib import Path

from apoio import c
from contrato import Jogada, Situacao, Visao

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "gui"))
from arrasto import LARGA  # noqa: E402
from rodada import MAO_Y  # noqa: E402
from tentativa import (BAIXA, FILAS, FIM_DO_LIXO, JOGOS_L, JOGOS_X, LEQUE, LIXO, MINI, MONTE, MORTOS, PEQUENA,  # noqa: E402
                       VAO, Colega, RoteiroBuraco, arrumar_jogos, arrumar_lixo, cena, em_ordem, lances, parada)


def cs(texto):
    return tuple(c(t) for t in texto.split())


def visao(mao, lixo="", nossos=(), deles=(), vez=0, fase="comprar", monte=20, outros=(5, 5, 5), mortos=2,
          pegou=(False, False), placar=(0, 0), rodada=0):
    mesa = {"monte": (None,) * monte, "lixo": cs(lixo), **{f"morto-{i}": (None,) * 11 for i in range(mortos)}}
    for d, jogos in enumerate((nossos, deles)):
        mesa.update({f"jogo-{d}-{k}": cs(jogo) for k, jogo in enumerate(jogos)})
    return Visao(0, vez, cs(mao), dict(zip((1, 2, 3), outros)), mesa, dict(enumerate(placar)),
                 {"fase": fase, "pegou_morto": pegou, "rodada": rodada})


def joga(quem, tipo, texto="", origem="", destino=""):
    return Jogada(quem, tipo, cs(texto), origem, destino)


COMPRA = joga(0, "comprar", origem="monte")


class MotorDeMentira:
    """Cada linha da história é (a jogada, a visão depois dela). Só a próxima da história vale."""

    def __init__(self, historia, vencedores=None):
        self.historia, self.i, self.vencedores = historia, 0, vencedores

    def vez(self):
        return self.historia[self.i][1].vez

    def visao(self, jogador):
        return self.historia[self.i][1]

    def jogadas_legais(self):
        assert self.vez() != 0, "na sua vez, a mesa não pede a lista"
        return [self.historia[self.i + 1][0]]

    def motivo(self, jogada):
        certa = self.historia[self.i + 1][0]
        igual = replace(jogada, cartas=()) == replace(certa, cartas=()) and sorted(map(str, jogada.cartas)) == sorted(map(str, certa.cartas))
        return None if igual else "é outra a jogada"

    def jogar(self, jogada):
        assert self.motivo(jogada) is None, jogada
        self.i += 1

    def situacao(self):
        fim = self.vencedores is not None and self.i == len(self.historia) - 1
        return Situacao(fim, self.vencedores if fim else ())


def mesa(*historia, vencedores=None):
    r = RoteiroBuraco(lambda semente: MotorDeMentira(historia, vencedores), 1)
    r.passar_o_tempo(0.0)
    assert not r.erro, r.erro
    return r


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


def na_ordem(r):
    return " ".join(str(p.carta) for p in r.minha())


def escolher(r, *lugares):
    for lugar in lugares:
        _, x, y = r.na_mao()[lugar]
        assert r.apertar((x + 5, y + 60))
        r.soltar((x + 5, y + 60))


def arrastar(r, lugar, ate):
    """Solta o meio da carta neste ponto."""
    _, x, y = r.na_mao()[lugar]
    assert r.apertar((x + 5, y + 60))
    r.soltar((ate[0] - LARGA // 2 + 5, ate[1] - 70 + 60))


NO_LIXO = (LIXO[0] + 20, LIXO[1] + 20)
NO_JOGO = (JOGOS_X + 5, FILAS[0][0] + 40)

# ---------- a cena ----------


def test_a_cena_tem_os_jogos_das_duas_duplas():
    v = cena(visao("5♥", "K♠ 9♦", ["3♥ 4♥ 5♥", "9♣ 9♠ 9♦"], ["K♠ K♥ K♦"], pegou=(True, False), mortos=1, placar=(10, 20)))
    assert v.jogos == ((cs("3♥ 4♥ 5♥"), cs("9♣ 9♠ 9♦")), (cs("K♠ K♥ K♦"),))
    assert (v.outros, v.monte, v.lixo, v.mortos, v.pegou, v.placar) == ((0, 5, 5, 5), 20, cs("K♠ 9♦"), 1, (True, False), (10, 20))


# ---------- a ordem do desenho ----------

def test_em_ordem():
    for chegou, aparece in (("7♥ 5♥ 6♥", "5♥ 6♥ 7♥"), ("5♥ 7♥ *", "5♥ * 7♥"), ("5♥ 7♥ 2♣", "5♥ 2♣ 7♥"), ("5♥ 6♥ *", "5♥ 6♥ *"),
                            ("4♥ 3♥ 2♥", "2♥ 3♥ 4♥"), ("4♥ 5♥ 2♥", "4♥ 5♥ 2♥"), ("4♥ 2♥ 6♥", "4♥ 2♥ 6♥"), ("K♠ A♠ Q♠", "Q♠ K♠ A♠"),
                            ("3♠ A♠ 2♠", "A♠ 2♠ 3♠"), ("A♠ K♠ *", "* K♠ A♠"), ("2♥ 3♥ 4♥ 2♥", "2♥ 3♥ 4♥ 2♥"), ("3♥ * 2♥", "2♥ 3♥ *"),
                            ("9♠ * 9♣", "9♠ 9♣ *"), ("5♥ 5♠ 2♥", "5♠ 5♥ 2♥"), ("10♦ 9♦ J♦", "9♦ 10♦ J♦")):
        assert " ".join(map(str, em_ordem(cs(chegou)))) == aparece, chegou


def test_em_ordem_nao_perde_carta():
    rng = random.Random(3)
    todas = [f"{v}{n}" for v in "A 2 3 4 5 6 7 8 9 10 J Q K".split() for n in "♣♥♠♦"] * 2 + ["*"] * 4
    for _ in range(3000):
        jogo = cs(" ".join(rng.sample(todas, rng.randint(1, 9))))
        assert sorted(map(str, em_ordem(jogo))) == sorted(map(str, jogo))


# ---------- onde fica cada coisa ----------

def test_poucos_jogos_ficam_folgados():
    itens = arrumar_jogos((cs("5♥ 6♥ 7♥"), cs("9♣ 9♠ 9♦")), 0)
    assert [i.x - JOGOS_X for i in itens[:3]] == [0, VAO, 2 * VAO]
    assert {i.y for i in itens} == {FILAS[0][0]} and [i.jogo for i in itens] == [0, 0, 0, 1, 1, 1]
    assert itens[3].x > itens[2].x + PEQUENA


def test_muitos_jogos_se_apertam_e_nao_saem_da_mesa():
    rng, sequencia = random.Random(5), cs("3♥ 4♥ 5♥ 6♥ 7♥ 8♥ 9♥ 10♥ J♥")
    for _ in range(300):
        jogos = tuple(sequencia[:rng.randint(3, 9)] for _ in range(rng.randint(1, 11)))
        for dupla in (0, 1):
            itens = arrumar_jogos(jogos, dupla)
            assert len(itens) == sum(map(len, jogos)) and {i.y for i in itens} <= set(FILAS[dupla])
            assert all(JOGOS_X <= i.x and i.x + PEQUENA <= JOGOS_X + JOGOS_L for i in itens)
            for a, b in zip(itens, itens[1:]):
                assert (b.x - a.x >= 5) if a.jogo == b.jogo else (b.x >= a.x + PEQUENA or b.y > a.y)


def test_as_duplas_nao_se_misturam_nem_encostam_na_mao():
    assert FILAS[1][1] + BAIXA < FILAS[0][0] and FILAS[0][1] + BAIXA < MAO_Y - 14
    assert FILAS[0][0] + BAIXA < FILAS[0][1] and FILAS[1][0] + BAIXA < FILAS[1][1]


def test_o_lixo_inteiro_fica_a_vista():
    for quantas in (1, 2, 12, 40):
        lista = arrumar_lixo(cs("5♥ " * quantas))
        ys = [y for _, _, y in lista]
        assert ys[0] == LIXO[1] and ys == sorted(set(ys)) and ys[-1] + BAIXA <= FIM_DO_LIXO


# ---------- o que se vê de uma jogada ----------

def tipos(lista):
    return [x.tipo for x in lista]


def test_a_compra_dos_outros_e_fechada():
    a, d = cena(visao("5♥", vez=1)), cena(visao("5♥", vez=1, monte=19, outros=(6, 5, 5)))
    (x,) = lances(a, joga(1, "comprar", origem="monte"), d)
    assert (x.cartas, x.depois, x.origem) == ((None,), d, "monte")


def test_a_sua_compra_tem_a_carta_mesmo_repetida():
    a, d = cena(visao("5♥ 9♣")), cena(visao("5♥ 9♣ 5♥", monte=19, fase="baixar"))
    assert lances(a, COMPRA, d)[0].cartas == cs("5♥")


def test_o_lixo_vai_para_o_jogo_e_para_a_mao():
    a = cena(visao("5♥ 6♥ K♣", "Q♠ 5♥ 7♥"))
    d = cena(visao("K♣ Q♠ 5♥", "", ["7♥ 5♥ 6♥"], fase="baixar"))
    (x,) = lances(a, joga(0, "comprar", "5♥ 6♥", "lixo"), d)
    assert (x.da_mao, x.cartas, x.depois) == (cs("5♥ 6♥"), cs("Q♠ 5♥ 7♥"), d)
    assert parada(a, x).mao == cs("K♣") and parada(a, x).lixo == () == parada(a, x).jogos[0]


def test_da_mao_para_o_morto():
    a = cena(visao("5♥ 6♥ 7♥", fase="baixar"))
    d = cena(visao("A♥ A♠ A♦ A♣", "", ["5♥ 6♥ 7♥"], fase="baixar", mortos=1, pegou=(True, False)))
    x, y = lances(a, joga(0, "baixar", "5♥ 6♥ 7♥"), d)
    assert (x.tipo, x.depois.mao, x.depois.mortos, x.depois.jogos[0]) == ("baixar", (), 2, (cs("5♥ 6♥ 7♥"),))
    assert (y.tipo, y.cartas, y.depois) == ("morto", cs("A♥ A♠ A♦ A♣"), d) and parada(x.depois, y).mortos == 1


def test_o_que_ja_estava_na_mesa_espera_o_morto():
    nossos = ["9♣ 9♠ 9♦", "4♥ 5♥ 6♥"]
    fim = dict(fase="baixar", mortos=1, pegou=(True, False))
    a = cena(visao("7♥", nossos=nossos, fase="baixar"))
    x, _ = lances(a, joga(0, "acrescentar", "7♥", destino="jogo-0-1"), cena(visao("A♥", nossos=[nossos[0], "4♥ 5♥ 6♥ 7♥"], **fim)))
    assert x.depois.jogos[0] == (cs(nossos[0]), cs("4♥ 5♥ 6♥ 7♥"))
    a = cena(visao("K♠ K♥ K♦", nossos=nossos, fase="baixar"))
    x, _ = lances(a, joga(0, "baixar", "K♠ K♥ K♦"), cena(visao("A♥", nossos=[*nossos, "K♠ K♥ K♦"], **fim)))
    assert x.depois.jogos[0] == (*map(cs, nossos), cs("K♠ K♥ K♦"))
    a = cena(visao("K♥ K♦", "K♠", nossos))
    x, _ = lances(a, joga(0, "comprar", "K♥ K♦", "lixo"), cena(visao("A♥", "", [*nossos, "K♠ K♥ K♦"], **fim)))
    assert (x.depois.lixo, x.depois.mao, x.depois.jogos[0][2]) == ((), (), cs("K♠ K♥ K♦"))


def test_o_morto_dos_outros_e_fechado():
    a = cena(visao("5♥", vez=1, fase="baixar", outros=(1, 5, 5)))
    d = cena(visao("5♥", "K♠", vez=2, mortos=1, pegou=(False, True), outros=(11, 5, 5)))
    x, y = lances(a, joga(1, "descartar", "K♠", destino="lixo"), d)
    assert x.depois.outros[1] == 0 and x.depois.lixo == cs("K♠") and y.cartas == (None,) * 11


def test_o_morto_que_ninguem_pegou_vira_o_monte():
    a = cena(visao("5♥", vez=1, fase="baixar", monte=0))
    d = cena(visao("5♥", "K♠", vez=2, monte=11, mortos=1, outros=(4, 5, 5)))
    x, y = lances(a, joga(1, "descartar", "K♠", destino="lixo"), d)
    assert (x.depois.monte, y.tipo, y.depois) == (0, "virar", d) and parada(x.depois, y).mortos == 1


def test_o_fim_da_rodada():
    a = cena(visao("5♥", "9♠", ["3♥ 4♥ 5♥"], vez=1, fase="baixar", outros=(1, 2, 3), placar=(100, 50)))
    d = cena(visao("K♠ K♥", vez=1, outros=(11, 11, 11), placar=(80, 350), rodada=1))
    x, y, z = lances(a, joga(1, "bater", "K♠", destino="lixo"), d)
    assert tipos((x, y, z)) == ["bater", "fechar", "dar"] and y.pontos == (-20, 300)
    assert y.depois.jogos == a.jogos and y.depois.lixo == cs("9♠ K♠") and y.depois.placar == (80, 350) and x.depois.placar == (100, 50)
    assert z.depois == d and parada(y.depois, z).mao == () and parada(y.depois, z).jogos == ((), ())


def test_o_fim_da_partida_nao_da_cartas():
    a = cena(visao("5♥", nossos=["3♥ 4♥ 5♥"], fase="baixar", placar=(2900, 50)))
    d = cena(visao("", "5♥", ["3♥ 4♥ 5♥"], fase="baixar", placar=(3300, 0)))
    x, y = lances(a, joga(0, "bater", "5♥", destino="lixo"), d)
    assert tipos((x, y)) == ["bater", "fechar"] and y.depois == d and y.pontos == (400, -50)


# ---------- a pergunta ----------

QUATRO = (visao("5♥ 6♥ 7♥ 8♥ K♣ Q♣", fase="baixar"), visao("K♣ Q♣", nossos=["5♥ 6♥ 7♥ 8♥"], fase="baixar"))


def test_quatro_cartas_de_uma_vez_sem_pedir_a_lista():
    r = mesa((None, QUATRO[0]), (joga(0, "baixar", "5♥ 6♥ 7♥ 8♥"), QUATRO[1]))
    escolher(r, 0, 1, 2, 3)
    r.baixar()
    assert not r.aviso and andar(r) == ["Você abaixa um jogo"] and na_ordem(r) == "K♣ Q♣" and not r.escolhidas


def test_o_motivo_do_motor_aparece_e_nada_muda():
    r = mesa((None, QUATRO[0]), (joga(0, "baixar", "5♥ 6♥ 7♥ 8♥"), QUATRO[1]))
    escolher(r, 0, 1, 4)
    r.baixar()
    assert r.aviso == "Não vale: é outra a jogada" and not r.ocupada and r.motor.i == 0 and len(r.escolhidas) == 3
    escolher(r, 4)
    assert r.aviso == "" and len(r.escolhidas) == 2


def test_o_motor_que_falha_ao_responder_nao_derruba_a_mesa():
    r = mesa((None, QUATRO[0]), (joga(0, "baixar", "5♥ 6♥ 7♥ 8♥"), QUATRO[1]))
    r.motor.motivo = lambda jogada: 1 / 0
    escolher(r, 0, 1, 2)
    r.baixar()
    assert "ZeroDivisionError" in r.erro and r.fase == ""


def test_fora_da_hora_a_mesa_nem_pergunta():
    r = mesa((None, visao("5♥ 6♥ 7♥", "K♠")), (COMPRA, visao("5♥ 6♥ 7♥ 8♥", "K♠", monte=19, fase="baixar")))
    escolher(r, 0)
    r.baixar()
    r.descartar(r.minha()[0])
    assert r.aviso == "" and not r.ocupada and r.frase() == "Compre"
    r.no_monte()
    assert r.ocupada and r.fase == ""
    r.no_monte()
    r.passar_o_tempo(0.0)
    assert r.mostrada().monte == 19 and r.chegando() == 1 and len(r.minha()) == 3
    andar(r)
    assert r.frase() == "Abaixe ou descarte" and r.fase == "baixar" and na_ordem(r) == "5♥ 6♥ 7♥ 8♥"
    r.no_monte()
    r.na_pilha()                                # nada escolhido: nada a descartar
    assert not r.ocupada and r.aviso == r.erro == ""


# ---------- o lixo ----------

def test_pegar_o_lixo_com_as_cartas_escolhidas():
    r = mesa((None, visao("6♥ K♣ 5♥", "Q♠ 7♥")), (joga(0, "comprar", "5♥ 6♥", "lixo"), visao("K♣ Q♠", "", ["7♥ 5♥ 6♥"], fase="baixar")))
    r.na_pilha()
    assert r.aviso
    escolher(r, 2, 0)
    r.na_pilha()
    r.passar_o_tempo(0.0)
    voo = {str(carta): (de, ate, sai, chega) for carta, de, ate, sai, chega in r.trajeto()}
    assert voo["7♥"][:2] == ((LIXO[0], LIXO[1] + 24), (JOGOS_X + 2 * VAO, FILAS[0][0]))
    assert voo["5♥"][2:] == (LARGA, PEQUENA) and voo["5♥"][0][0] > voo["6♥"][0][0] and voo["5♥"][1] == (JOGOS_X, FILAS[0][0])
    assert voo["Q♠"][0] == LIXO and voo["Q♠"][1] == (r.na_mao()[0][1] + LARGA + 8, MAO_Y) and voo["Q♠"][2:] == (PEQUENA, LARGA)
    assert len(voo) == 4 and andar(r) == ["Você pega o lixo"] and na_ordem(r) == "K♣ Q♠"


def test_pegar_o_lixo_para_um_jogo_da_mesa():
    r = mesa((None, visao("K♣", "Q♠ 7♥", ["4♥ 5♥ 6♥"])),
             (joga(0, "comprar", origem="lixo", destino="jogo-0-0"), visao("K♣ Q♠", "", ["4♥ 5♥ 6♥ 7♥"], fase="baixar")))
    r.no_jogo(r.jogo_em(NO_JOGO))
    r.passar_o_tempo(0.0)
    assert [str(v[0]) for v in r.trajeto()] == ["4♥", "5♥", "6♥", "7♥", "Q♠"]
    assert r.trajeto()[0][1:3] == ((JOGOS_X, FILAS[0][0]),) * 2


def test_o_lixo_aberto_vai_todo_para_a_mao():
    r = mesa((None, visao("K♣", "Q♠ 7♥")), (joga(0, "comprar", origem="lixo"), visao("K♣ 7♥ Q♠", "", fase="baixar")))
    r.na_pilha()
    r.passar_o_tempo(0.0)
    assert [str(v[0]) for v in r.trajeto()] == ["Q♠", "7♥"] and r.chegando() == 2
    andar(r)
    assert sorted(na_ordem(r).split()) == sorted("K♣ 7♥ Q♠".split())


# ---------- os jogos que crescem ----------

ENCOSTA = ((None, visao("8♥ K♣ 7♥", nossos=["4♥ 5♥ 6♥"], fase="baixar")),
           (joga(0, "acrescentar", "7♥ 8♥", destino="jogo-0-0"), visao("K♣", nossos=["4♥ 5♥ 6♥ 7♥ 8♥"], fase="baixar")))


def test_arrastar_uma_escolhida_leva_as_outras():
    r = mesa(*ENCOSTA)
    escolher(r, 0, 2)
    arrastar(r, 0, NO_JOGO)
    assert andar(r) == ["Você completa um jogo"] and na_ordem(r) == "K♣"


def test_arrastar_outra_carta_leva_so_ela():
    r = mesa(*ENCOSTA)
    escolher(r, 0, 2)
    arrastar(r, 1, NO_JOGO)
    assert r.aviso and r.motor.i == 0 and [str(p.carta) for p in r.junto(r.minha()[1])] == ["K♣"]


def test_clicar_no_jogo_leva_as_escolhidas():
    r = mesa(*ENCOSTA)
    r.no_jogo("jogo-0-0")
    assert r.aviso == ""                        # sem carta escolhida, nem pergunta
    escolher(r, 0, 2)
    r.no_jogo("jogo-0-0")
    assert r.ocupada


def test_o_nome_do_jogo_e_o_do_motor():
    r = mesa((None, visao("K♣", nossos=["4♥ 5♥ 6♥", "9♣ 9♠ 9♦"], deles=["K♠ K♥ K♦"])))
    segundo = next(i for i in arrumar_jogos(r.cena.jogos[0], 0) if i.jogo == 1)
    assert r.jogo_em((segundo.x + 2, segundo.y + 2)) == "jogo-0-1"
    assert r.jogo_em((JOGOS_X + 2, FILAS[1][0] + 2)) == "jogo-1-0" and r.jogo_em((JOGOS_X - 3, FILAS[0][0] + 2)) == ""


def test_os_jogos_da_mesa_andam_do_lugar_antigo_ao_novo():
    muitos = ["4♥ 5♥ 6♥ 7♥ 8♥ 9♥"] * 8
    r = mesa((None, visao("J♣ J♠ J♦ K♣", nossos=muitos, fase="baixar")),
             (joga(0, "baixar", "J♣ J♠ J♦"), visao("K♣", nossos=[*muitos, "J♣ J♠ J♦"], fase="baixar")))
    escolher(r, 0, 1, 2)
    r.baixar()
    r.passar_o_tempo(0.0)
    voo = r.trajeto()
    antes = [(i.x, i.y) for i in arrumar_jogos(r.cena.jogos[0], 0)]
    assert [v[1] for v in voo[:48]] == antes and [v[2] for v in voo[:48]] != antes and len(voo) == 51
    assert r.mostrada().jogos == ((), ())


# ---------- o descarte e a batida ----------

def test_descartar_largando_no_lixo_a_carta_certa_entre_duas_iguais():
    for sai, fica in ((0, 2), (2, 0)):
        largar_uma_das_iguais(sai, fica)


def largar_uma_das_iguais(sai_a, fica_a):
    r = mesa((None, visao("5♥ K♣ 5♥", "9♠", fase="baixar")), (joga(0, "descartar", "5♥", destino="lixo"), visao("K♣ 5♥", "9♠ 5♥", vez=0)))
    fica = r.minha()[fica_a]
    arrastar(r, sai_a, NO_LIXO)
    r.passar_o_tempo(0.0)
    ((carta, de, ate, sai, chega),) = r.trajeto()
    assert (str(carta), ate, sai, chega) == ("5♥", (LIXO[0], LIXO[1] + 24), LARGA, PEQUENA)
    assert abs(de[0] + LARGA // 2 - NO_LIXO[0]) < 2 and fica in r.minha() and len(r.minha()) == 2
    andar(r)
    assert fica in r.minha() and sorted(na_ordem(r).split()) == sorted(["5♥", "K♣"])


def test_descartar_pelo_lixo_so_com_uma_escolhida():
    r = mesa((None, visao("5♥ K♣", "9♠", fase="baixar")), (joga(0, "descartar", "K♣", destino="lixo"), visao("5♥", "9♠ K♣")))
    escolher(r, 0, 1)
    r.na_pilha()
    assert not r.ocupada and r.aviso == ""      # com duas escolhidas, nem pergunta
    escolher(r, 0)
    r.na_pilha()
    assert andar(r) == ["Você descarta"]


def test_a_ultima_carta_bate_so_depois_do_morto():
    for pegou, tipo in ((True, "bater"), (False, "descartar")):
        r = mesa((None, visao("5♥", fase="baixar", pegou=(pegou, False))))
        assert r.ultima() == tipo
    assert mesa((None, visao("5♥ 6♥", fase="baixar", pegou=(True, False)))).ultima() == "descartar"


def partida_que_acaba():
    fim = visao("", "5♥", ["3♥ 4♥ 5♥"], fase="baixar", placar=(3300, 0), pegou=(True, True), mortos=0)
    r = mesa((None, visao("5♥", nossos=["3♥ 4♥ 5♥"], fase="baixar", placar=(2900, 50), pegou=(True, True), mortos=0)),
             (joga(0, "bater", "5♥", destino="lixo"), fim), vencedores=(0, 2))
    r.descartar(r.minha()[0])
    return r


def test_a_batida_que_vence():
    r = partida_que_acaba()
    assert r.pontos == ()
    assert andar(r) == ["Você bate!", "Fim da rodada: nós +400, eles −50"]
    assert r.frase() == "Vocês venceram" and r.vitorias["nós"] == 1 and r.pontos == (400, -50) and r.fase == ""
    r.rever()
    assert na_ordem(r) == "5♥" and andar(r)[0] == "Você bate!" and r.vitorias["nós"] == 1


def test_a_rodada_nova_e_rever_a_que_acabou():
    nova = visao("K♠ K♥ 3♣", vez=0, rodada=1, placar=(300, 0))
    r = mesa((None, visao("5♥", fase="baixar", pegou=(True, False))), (joga(0, "bater", "5♥", destino="lixo"), nova))
    r.descartar(r.minha()[0])
    assert andar(r) == ["Você bate!", "Fim da rodada: nós +300, eles +0", "Cartas novas"]
    assert na_ordem(r) == "K♠ K♥ 3♣" and r.cena.placar == (300, 0) and r.frase() == "Compre"
    r.rever()
    assert na_ordem(r) == "5♥" and r.cena.placar == (0, 0)
    andar(r)
    assert na_ordem(r) == "K♠ K♥ 3♣"


def test_rever_traz_a_ordem_da_rodada_que_acabou():
    r = mesa((None, visao("5♥ 9♣ K♠", fase="baixar")), (joga(0, "descartar", "K♠", destino="lixo"), visao("5♥ 9♣", "K♠", vez=1, outros=(1, 5, 5))),
             (joga(1, "bater", "Q♠", destino="lixo"), visao("3♥ 3♦ 3♣", rodada=1, placar=(-50, 300))))
    r.ordem.reverse()                           # K♠ 9♣ 5♥
    r.descartar(r.minha()[0])
    r.apressar()
    assert na_ordem(r) == "3♥ 3♦ 3♣" and r.pontos == (-50, 300)
    r.rever()
    assert na_ordem(r) == "K♠ 9♣ 5♥"


# ---------- os outros ----------

def test_os_tres_jogam_e_o_que_voa_sai_do_leque():
    r = mesa((None, visao("5♥ 9♣", fase="baixar")), (joga(0, "descartar", "9♣", destino="lixo"), visao("5♥", "9♣", vez=1)),
             (joga(1, "comprar", origem="monte"), visao("5♥", "9♣", vez=1, fase="baixar", outros=(6, 5, 5), monte=19)),
             (joga(1, "baixar", "K♠ K♥ K♦"), visao("5♥", "9♣", deles=["K♠ K♥ K♦"], vez=1, fase="baixar", outros=(3, 5, 5), monte=19)),
             (joga(1, "descartar", "8♠", destino="lixo"), visao("5♥", "9♣ 8♠", deles=["K♠ K♥ K♦"], outros=(2, 5, 5), monte=19)))
    r.descartar(r.minha()[1])
    voos = {}
    for i in range(200):
        r.passar_o_tempo(i / 20)
        if r.passo:
            voos.setdefault((r.passo.quem, r.passo.tipo), r.trajeto())
    assert not r.ocupada
    assert voos[1, "comprar"] == [(None, MONTE, LEQUE[1], PEQUENA, MINI)]
    assert [v[1] for v in voos[1, "baixar"]] == [LEQUE[1]] * 3 and voos[1, "baixar"][0][2:] == ((JOGOS_X, FILAS[1][0]), MINI, PEQUENA)
    assert voos[1, "descartar"][0][:3] == (c("8♠"), LEQUE[1], (LIXO[0], LIXO[1] + 24))


def test_o_morto_e_as_cartas_novas_no_ar():
    r = mesa((None, visao("5♥", fase="baixar")), (joga(0, "descartar", "5♥", destino="lixo"),
                                                  visao("A♥ A♠", "5♥", mortos=1, pegou=(True, False))))
    r.descartar(r.minha()[0])
    r.passar_o_tempo(0.0)
    r.passar_o_tempo(1.0)
    assert r.passo.tipo == "morto"
    assert r.chegando() == 2 and [v[1] for v in r.trajeto()] == [MORTOS[1]] * 2 and r.trajeto()[0][3:] == (PEQUENA, LARGA)


def escolha(mao, jogadas, **resto):
    return Colega(random.Random(1)).escolher(visao(mao, **resto), jogadas)


def test_a_colega_bate_assim_que_pode():
    bater = joga(0, "bater", "5♥", destino="lixo")
    assert escolha("5♥", [joga(0, "acrescentar", "5♥", destino="jogo-0-0"), bater], fase="baixar") == bater


def test_a_colega_abaixa_o_limpo_e_guarda_o_curinga():
    limpo, sujo = joga(0, "baixar", "5♥ 6♥ 7♥"), joga(0, "baixar", "9♠ 9♣ *")
    solta = [joga(0, "descartar", t, destino="lixo") for t in ("5♥", "K♣", "*")]
    assert escolha("5♥ 6♥ 7♥ 9♠ 9♣ *", [sujo, limpo], fase="baixar") == limpo
    for semente in range(20):
        colega = Colega(random.Random(semente))
        assert colega.escolher(visao("5♥ 6♥ K♣ *", fase="baixar"), [sujo, *solta]) == solta[1]


def test_a_colega_so_suja_um_jogo_se_ja_tem_canastra_limpa():
    suja = joga(0, "acrescentar", "*", destino="jogo-0-1")
    solta = joga(0, "descartar", "K♣", destino="lixo")
    limpa = "3♥ 4♥ 5♥ 6♥ 7♥ 8♥ 9♥"
    assert escolha("* K♣", [suja, solta], fase="baixar", nossos=[limpa, "9♠ 9♣ 9♦"]) == suja
    assert escolha("* K♣", [suja, solta], fase="baixar", nossos=["3♥ 4♥ 5♥", "9♠ 9♣ 9♦"]) == solta
    assert escolha("* K♣", [suja, solta], fase="baixar", nossos=["3♠ 3♣ 3♦", limpa]) == solta


def test_a_colega_e_o_lixo():
    par, com_curinga = joga(0, "comprar", "5♥ 6♥", "lixo"), joga(0, "comprar", "5♥ *", "lixo")
    na_mesa = joga(0, "comprar", origem="lixo", destino="jogo-0-0")
    aberto = joga(0, "comprar", origem="lixo")
    assert escolha("5♥ 6♥ *", [COMPRA, com_curinga, par], lixo="7♥") == par
    assert escolha("5♥ 6♥ *", [COMPRA, com_curinga], lixo="7♥") == COMPRA
    assert escolha("5♥ 6♥ *", [COMPRA, par, na_mesa], lixo="7♥") == na_mesa
    assert escolha("5♥", [COMPRA, aberto], lixo="7♥ 8♥ 9♥ J♥") == COMPRA
    assert escolha("5♥", [COMPRA, aberto], lixo="7♥ 8♥ 9♥ J♥ 3♠") == aberto
