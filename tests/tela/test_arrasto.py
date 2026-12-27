"""A carta na mão (gui/arrasto.py), com um motor de mentira: sem janela, sem Pygame e sem regra."""
import sys
from pathlib import Path

from apoio import c
from contrato import Jogada, Situacao, Visao

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "gui"))
from arrasto import (ALTA, BASES, COLUNAS, COSTAS, FRENTE, FUNDACOES, FUNDO, LARGA, LEQUE, VOO,  # noqa: E402
                     RoteiroPaciencia, achar, arrumar, coberto, mudancas)


def visao(pontos=0, **montes):
    """visao(c1="? 7♥", monte="? ?", copas="A♥"): o ? é uma carta de costas."""
    nomes = {f"c{i}": f"coluna-{i}" for i in range(1, 8)}
    nomes |= {"paus": "fundacao-♣", "copas": "fundacao-♥", "espadas": "fundacao-♠", "ouros": "fundacao-♦",
              "monte": "monte", "descarte": "descarte"}
    mesa = {nome: tuple(None if t == "?" else c(t) for t in montes.get(curto, "").split())
            for curto, nome in nomes.items()}
    return Visao(0, 0, (), {}, mesa, {0: pontos})


def mover(carta, origem, destino):
    return Jogada(0, "mover", (c(carta),), origem, destino)


class MotorDeMentira:
    """Cada passo da lista é (visão, jogadas legais). Jogar vai para o próximo; desfazer volta."""

    def __init__(self, passos, vencedores=()):
        self.passos, self.i, self.feitas, self.vencedores = passos, 0, [], vencedores

    historico = property(lambda self: tuple(self.feitas))

    def visao(self, jogador):
        return self.passos[self.i][0]

    def jogadas_legais(self):
        return self.passos[self.i][1]

    def jogar(self, jogada):
        self.feitas.append(jogada)
        self.i += 1

    def desfazer(self):
        self.feitas.pop()
        self.i -= 1

    def situacao(self):
        fim = bool(self.vencedores) and self.i == len(self.passos) - 1
        return Situacao(fim, self.vencedores if fim else ())


COMPRAR = Jogada(0, "comprar")
ANTES = visao(c1="? ? 6♠ 5♥", c2="7♦", c3="7♥", monte="? ? ? ?", descarte="A♣")
NO_7 = mover("6♠", "coluna-1", "coluna-2")
NO_OUTRO_7 = mover("6♠", "coluna-1", "coluna-3")
DEPOIS = visao(c1="? 9♣", c2="7♦ 6♠ 5♥", c3="7♥", monte="? ? ? ?", descarte="A♣")


def partida(*passos, vencedores=()):
    r = RoteiroPaciencia(lambda semente: MotorDeMentira(passos, vencedores), 1)
    r.passar_o_tempo(10.0)
    return r


def comum():
    return partida((ANTES, [COMPRAR, NO_7, NO_OUTRO_7, mover("5♥", "coluna-1", "coluna-4"),
                            mover("A♣", "descarte", "fundacao-♣")]), (DEPOIS, [COMPRAR]))


def canto(r, monte, lugar=-1):
    return next((i.x, i.y) for i in arrumar(r.cartas) if (i.monte, i.lugar) == (monte, lugar))


def em(r, monte, lugar, dx=10, dy=5):
    x, y = canto(r, monte, lugar)
    return x + dx, y + dy


# ---------- a arrumação ----------

def test_a_coluna_mostra_mais_das_cartas_abertas():
    ys = [i.y for i in arrumar({"coluna-1": [None, None, c("6♠"), c("5♥")]}) if i.monte == "coluna-1"]
    assert ys == [COLUNAS, COLUNAS, COLUNAS + COSTAS, COLUNAS + 2 * COSTAS, COLUNAS + 2 * COSTAS + FRENTE]


def test_a_maior_coluna_possivel_cabe_na_janela():
    cheia = [None] * 6 + [c(f"{v}♠") for v in "K Q J 10 9 8 7 6 5 4 3 2 A".split()]
    itens = [i for i in arrumar({"coluna-7": cheia}) if i.monte == "coluna-7"]
    assert itens[-1].y + ALTA <= FUNDO
    assert itens[-1].y - itens[-2].y >= 20          # o número da carta coberta ainda se lê


def test_do_descarte_aparecem_as_tres_ultimas():
    itens = [i for i in arrumar({"descarte": [c("A♣"), c("2♣"), c("3♣"), c("4♣")]}) if i.monte == "descarte"]
    x = BASES["descarte"][0]
    assert [(i.lugar, i.x) for i in itens] == [(-1, x), (1, x), (2, x + LEQUE), (3, x + 2 * LEQUE)]


def test_todo_monte_tem_marca_mesmo_vazio():
    assert {i.monte for i in arrumar({})} == set(BASES) and len(arrumar({})) == 13


# ---------- em que carta está o ponteiro ----------

def test_entre_cartas_que_se_cobrem_vale_a_de_cima():
    itens = arrumar({"coluna-1": [c("7♥"), c("6♠"), c("5♥")]})
    x, y = BASES["coluna-1"]
    assert achar(itens, (x + 5, y + 5)).carta == c("7♥")
    assert achar(itens, (x + 5, y + FRENTE)).carta == c("6♠")
    assert achar(itens, (x + 5, y + 2 * FRENTE + 60)).carta == c("5♥")      # aqui as três se cobrem


def test_fora_de_tudo_nao_ha_carta():
    assert achar(arrumar({}), (5, 5)) is None
    x, y = BASES["coluna-1"]
    assert achar(arrumar({}), (x + LARGA, y)) is None and achar(arrumar({}), (x, y + ALTA)) is None


def test_coberto_conta_os_pixels():
    marca = arrumar({})[0]
    assert coberto((marca.x, marca.y), marca) == LARGA * ALTA
    assert coberto((marca.x + LARGA - 1, marca.y + ALTA - 1), marca) == 1
    assert coberto((marca.x + LARGA, marca.y), marca) == 0
    assert coberto((marca.x + 2 * LARGA, marca.y + 2 * ALTA), marca) == 0


# ---------- pegar, arrastar, soltar ----------

def test_pega_a_carta_e_as_que_estao_em_cima():
    r = comum()
    r.apertar(em(r, "coluna-1", 2))
    assert r.mao.cartas == (c("6♠"), c("5♥")) and r.escondidas() == ("coluna-1", 2)
    assert set(r.destinos()) == {"coluna-2", "coluna-3"}


def test_a_carta_nao_pula_quando_e_pega():
    r = comum()
    ponto = em(r, "coluna-1", 2, 33, 7)
    r.apertar(ponto)
    r.arrastar((ponto[0] + 50, ponto[1] + 20))
    x, y = canto(r, "coluna-1", 2)
    assert r.mao.canto == (x + 50, y + 20)


def test_enquanto_a_carta_esta_na_mao_o_motor_nao_sabe():
    r = comum()
    r.apertar(em(r, "coluna-1", 2))
    for i in range(50):
        r.arrastar((300 + i, 300))
    assert r.motor.historico == ()


def test_carta_de_costas_nao_sai():
    r = comum()
    r.apertar(em(r, "coluna-1", 0))
    assert r.mao is None


def test_do_descarte_so_sai_a_ultima():
    r = partida((visao(descarte="2♣ 9♦ K♠"), []))
    r.apertar(em(r, "descarte", 0))
    assert r.mao is None
    r.apertar(em(r, "descarte", 2))
    assert r.mao.cartas == (c("K♠"),)


def test_soltar_no_destino_faz_a_jogada():
    r = comum()
    r.apertar(em(r, "coluna-1", 2))
    r.soltar(em(r, "coluna-2", 0, 20, 40))
    assert r.motor.historico == (NO_7,)
    assert (r.voo.monte, r.voo.lugar, r.voo.cartas) == ("coluna-2", 1, (c("6♠"), c("5♥")))
    assert r.escondidas() == ("coluna-2", 1)


def test_entre_dois_destinos_vale_o_mais_coberto():
    for desvio, destino in ((30, NO_7), (80, NO_OUTRO_7)):
        r = comum()
        r.apertar(em(r, "coluna-1", 2, 0, 0))
        x, y = canto(r, "coluna-2")
        r.soltar((x + desvio, y))
        assert r.motor.historico == (destino,)


def test_soltar_onde_nao_cabe_devolve_a_carta():
    r = comum()
    r.apertar(em(r, "coluna-1", 2))
    r.soltar(em(r, "coluna-6", -1))
    assert r.motor.historico == () and r.mao is None
    assert (r.voo.monte, r.voo.lugar) == ("coluna-1", 2)
    r.passar_o_tempo(10.0 + VOO / 2)
    assert r.voo is not None
    r.passar_o_tempo(10.0 + VOO + 0.01)
    assert r.voo is None and r.escondidas() is None


def test_um_clique_manda_para_a_fundacao():
    r = partida((ANTES, [mover("A♣", "descarte", "coluna-2"), mover("A♣", "descarte", "fundacao-♣")]), (DEPOIS, []))
    ponto = em(r, "descarte", 0)
    r.apertar(ponto)
    r.soltar((ponto[0] + 3, ponto[1] - 2))          # a mão treme um pouco
    assert r.motor.historico == (mover("A♣", "descarte", "fundacao-♣"),)


def test_um_clique_sem_fundacao_nao_joga():
    r = comum()
    ponto = em(r, "coluna-1", 2)
    r.apertar(ponto)
    r.soltar(ponto)
    assert r.motor.historico == ()


def test_quem_foi_longe_e_voltou_nao_clicou():
    r = comum()
    ponto = em(r, "descarte", 0)
    r.apertar(ponto)
    r.arrastar((ponto[0] + 200, ponto[1]))
    r.soltar(ponto)
    assert r.motor.historico == ()


def test_jogada_que_o_motor_da_sem_carta_vale_para_a_ultima():
    sem_carta = Jogada(0, "mover", (), "coluna-1", "coluna-2")
    r = partida((ANTES, [sem_carta, Jogada(0, "mover", (), "descarte", "coluna-6")]), (DEPOIS, []))
    r.apertar(em(r, "coluna-1", 2))
    assert r.destinos() == {}
    r.soltar((5, 5))
    r.apertar(em(r, "coluna-1", 3))
    assert r.destinos() == {"coluna-2": sem_carta}


def test_soltar_sem_ter_pegado_nao_faz_nada():
    r = comum()
    r.soltar((300, 300))
    assert r.motor.historico == () and r.voo is None


# ---------- o que se mexe sozinho ----------

def test_a_coluna_abre_a_carta_que_ficou_por_cima():
    assert [(p.tipo, p.monte, p.lugar, p.carta) for p in mudancas(ANTES, DEPOIS)] == [("virar", "coluna-1", 1, c("9♣"))]
    r = comum()
    r.apertar(em(r, "coluna-1", 2))
    r.soltar(em(r, "coluna-2", 0, 20, 40))
    assert r.cartas["coluna-1"] == [None, None]
    r.passar_o_tempo(10.1)
    r.passar_o_tempo(10.3)
    assert r.cartas["coluna-1"] == [None, c("9♣")] and not r.ocupada


def compra():
    return partida((ANTES, [COMPRAR]), (visao(c1="? ? 6♠ 5♥", monte="?", descarte="A♣ 2♦ 3♦ 4♦"), [COMPRAR]),
                   (visao(c1="? ? 6♠ 5♥", descarte="A♣ 2♦ 3♦ 4♦ 5♦"), []))


def test_as_compradas_chegam_uma_por_vez():
    r = compra()
    r.apertar(em(r, "monte", -1))
    assert r.motor.historico == (COMPRAR,) and r.cartas["descarte"] == [c("A♣")] and len(r.cartas["monte"]) == 4
    assert [p.carta for p in r.fila] == [c("2♦"), c("3♦"), c("4♦")]
    r.passar_o_tempo(20.0)
    r.passar_o_tempo(20.2)
    assert r.cartas["descarte"] == [c("A♣"), c("2♦")] and len(r.cartas["monte"]) == 2    # a segunda já saiu


def test_o_clique_adiantado_joga():
    r = compra()
    r.apertar(em(r, "monte", -1))
    r.apertar(em(r, "monte", -1))
    assert len(r.motor.historico) == 2
    r.apressar()
    assert r.cartas["monte"] == [] and len(r.cartas["descarte"]) == 5


def test_o_clique_adiantado_pega_a_carta_que_ainda_nao_pousou():
    r = compra()
    r.apertar(em(r, "monte", -1))
    x, y = BASES["descarte"]
    r.apertar((x + 2 * LEQUE + 50, y + 50))
    assert r.mao.cartas == (c("4♦"),) and not r.ocupada


def test_o_botao_comprar_tambem_nao_espera():
    r = compra()
    r.jogar(COMPRAR)
    r.jogar(COMPRAR)
    assert [p.carta for p in r.fila] == [c("5♦")] and r.cartas["descarte"][-1] == c("4♦")


def test_apressar_pousa_a_carta_solta():
    r = comum()
    r.apertar(em(r, "coluna-1", 2))
    r.soltar((5, 5))
    r.apressar()
    assert r.voo is None and r.escondidas() is None


def test_desfazer_a_volta_do_monte_nao_compra_carta_por_carta():
    r = partida((visao(descarte="2♦ 3♦"), [COMPRAR]), (visao(monte="? ?"), [COMPRAR]))
    r.jogar(COMPRAR)
    r.desfazer()
    assert not r.ocupada and r.cartas["descarte"] == [c("2♦"), c("3♦")] and r.cartas["monte"] == []


def test_a_volta_do_descarte_ao_monte_nao_tem_passo():
    assert mudancas(visao(descarte="2♦ 3♦"), visao(monte="? ?")) == []


def test_sem_compra_legal_o_monte_nao_faz_nada():
    r = partida((ANTES, []), (DEPOIS, []))
    r.apertar(em(r, "monte", -1))
    assert r.motor.historico == ()


# ---------- desfazer, fim e erro ----------

def test_desfazer_mostra_a_mesa_de_antes():
    r = comum()
    r.desfazer()                                    # sem jogada, nada acontece
    assert not r.erro
    r.jogar(NO_7)
    r.desfazer()
    assert r.motor.historico == () and not r.ocupada
    assert r.cartas["coluna-1"] == [None, None, c("6♠"), c("5♥")]


def test_vencer_conta_uma_vez():
    r = partida((ANTES, [NO_7]), (DEPOIS, []), vencedores=(0,))
    assert r.frase() == "Sua vez"
    r.jogar(NO_7)
    r.apressar()
    r.apressar()
    assert r.frase() == "Você venceu" and r.vitorias["você"] == 1


def test_a_vitoria_conta_mesmo_sem_nada_a_mostrar():
    r = partida((visao(descarte="A♣"), [NO_7]), (visao(1, paus="A♣"), []), vencedores=(0,))
    r.jogar(NO_7)
    assert not r.ocupada and r.vitorias["você"] == 1 and r.placar == {0: 1}


def test_o_resultado_espera_a_carta_abrir():
    r = partida((ANTES, [NO_7]), (DEPOIS, []), vencedores=(0,))
    r.jogar(NO_7)
    assert r.motor.situacao().terminou and r.frase() == "Sua vez"


def test_motor_que_quebra_no_meio_vira_frase():
    r = comum()

    def quebra(jogada):
        raise NotImplementedError("aula 10: escreva aqui")
    r.motor.jogar = quebra
    r.apertar(em(r, "coluna-1", 2))
    r.soltar(em(r, "coluna-2", 0, 20, 40))
    assert r.frase() == "Falta escrever uma parte do motor (aula 10)"
    assert r.opcoes() == [] and r.voo is None and r.mao is None


def test_nova_partida_larga_a_carta():
    r = comum()
    r.apertar(em(r, "coluna-1", 2))
    r.nova(2)
    assert r.mao is None and r.voo is None and r.semente == 2


def test_os_nomes_das_fundacoes_sao_os_do_contrato():
    from contrato import Naipe
    assert set(FUNDACOES) == {f"fundacao-{n.value}" for n in Naipe}
