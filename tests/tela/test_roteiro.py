"""O roteiro da mesa (gui/roteiro.py), com um motor de mentira: sem janela, sem Pygame e sem regra."""
import sys
from pathlib import Path

from apoio import c
from contrato import Jogada, Situacao, Visao

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "gui"))
from roteiro import DURACAO, MAO, Passo, Roteiro, fechado, passos  # noqa: E402


def visao(mao="", banca="", sapato=5, pontos=0):
    """visao("Q♣ 9♥", "2♣ ?"): o ? é uma carta de costas."""
    ler = lambda texto: tuple(None if t == "?" else c(t) for t in texto.split())  # noqa: E731
    return Visao(0, 0, ler(mao), {}, {"banca": ler(banca), "sapato": (None,) * sapato}, {0: pontos})


class MotorDeMentira:
    """Segue uma lista de visões. A última é a do fim."""

    def __init__(self, visoes, vencedores=("banca",)):
        self.visoes, self.vencedores, self.i = visoes, vencedores, 0
        self.jogadas = []

    def visao(self, jogador):
        return self.visoes[self.i]

    def jogadas_legais(self):
        return [] if self.situacao().terminou else [Jogada(0, "pedir"), Jogada(0, "parar")]

    def jogar(self, jogada):
        self.jogadas.append(jogada.tipo)
        self.i += 1

    def situacao(self):
        fim = self.i == len(self.visoes) - 1
        return Situacao(fim, self.vencedores if fim else ())


COMECO = visao("Q♣ 9♥", "2♣ ?", 8, 19)
FIM = visao("Q♣ 9♥", "2♣ 4♦ 5♠ 3♠ 7♣", 5, 19)
PARAR = Jogada(0, "parar")


def mesa(*visoes, vencedores=("banca",)):
    return Roteiro(lambda semente: MotorDeMentira(visoes or (COMECO, FIM), vencedores), 730)


def ate_parar(r, agora=0.0):
    """Deixa o tempo passar, quadro a quadro. Devolve a hora em que a mesa parou."""
    for _ in range(10_000):
        r.passar_o_tempo(agora)
        if not r.ocupada:
            return agora
        agora += 1 / 60
    raise AssertionError("a fila não acaba")


# ---------- a diferença entre duas visões ----------

def test_a_banca_vira_uma_e_compra_tres_na_ordem():
    assert passos(COMECO, FIM) == [
        Passo("virar", "banca", 1, c("4♦")), Passo("chegar", "banca", 2, c("5♠")),
        Passo("chegar", "banca", 3, c("3♠")), Passo("chegar", "banca", 4, c("7♣"))]


def test_a_mesa_vazia_recebe_as_quatro_cartas():
    assert passos(None, COMECO) == [
        Passo("chegar", MAO, 0, c("Q♣")), Passo("chegar", MAO, 1, c("9♥")),
        Passo("chegar", "banca", 0, c("2♣")), Passo("chegar", "banca", 1, None)]


def test_pedir_da_um_passo_so():
    assert passos(COMECO, visao("Q♣ 9♥ 2♦", "2♣ ?", 7)) == [Passo("chegar", MAO, 2, c("2♦"))]


def test_nada_mudou_nenhum_passo():
    assert passos(COMECO, COMECO) == []


def test_cartas_iguais_de_baralhos_diferentes_contam():
    assert passos(visao("7♥", "2♣ ?"), visao("7♥ 7♥", "2♣ ?")) == [Passo("chegar", MAO, 1, c("7♥"))]


def test_monte_fechado_nao_da_passo():
    assert fechado((None, None)) and not fechado((c("2♣"), None))
    assert all(p.monte != "sapato" for p in passos(None, COMECO))


def test_monte_que_perdeu_ou_trocou_carta_nao_da_passo():
    assert passos(visao("7♥ 8♥", "2♣"), visao("8♥", "2♣")) == []
    assert passos(visao("7♥ 8♥", "2♣"), visao("8♥ 7♥ 9♥", "2♣")) == []
    assert passos(visao("7♥", "2♣ ? ?"), visao("7♥", "2♣ 4♦")) == []


# ---------- a fila ----------

def test_as_cartas_aparecem_uma_por_vez():
    r = mesa()
    vistas = []
    for quadro in range(200):
        r.passar_o_tempo(quadro / 60)
        n = sum(len(r.cartas.get(m, [])) for m in (MAO, "banca"))
        if not vistas or vistas[-1] != n:
            vistas.append(n)
    assert vistas == [0, 1, 2, 3, 4]


def test_cada_passo_dura_o_combinado():
    r = mesa()
    r.passar_o_tempo(0)
    assert r.passo == Passo("chegar", MAO, 0, c("Q♣"))
    assert r.andamento(0) == 0 and r.andamento(DURACAO / 2) == 0.5 and r.andamento(99) == 1
    r.passar_o_tempo(DURACAO - 0.01)
    assert r.passo.lugar == 0
    r.passar_o_tempo(DURACAO)
    assert r.passo.lugar == 1


def test_um_quadro_atrasado_nao_pula_passo():
    r = mesa()
    r.passar_o_tempo(0)
    r.passar_o_tempo(60)                    # o computador engasgou um minuto
    assert len(r.cartas[MAO]) == 1 and r.passo.lugar == 1


def test_o_monte_perde_uma_carta_quando_cada_uma_sai():
    r = mesa()
    assert len(r.cartas["sapato"]) == 12
    r.passar_o_tempo(0)
    assert len(r.cartas["sapato"]) == 11
    ate_parar(r)
    assert len(r.cartas["sapato"]) == 8


def test_virar_troca_a_carta_e_nao_mexe_no_monte():
    r = mesa()
    hora = ate_parar(r)
    r.jogar(PARAR)
    r.passar_o_tempo(hora)
    assert r.cartas["banca"] == [c("2♣"), None] and len(r.cartas["sapato"]) == 8
    r.passar_o_tempo(hora + DURACAO)
    assert r.cartas["banca"] == [c("2♣"), c("4♦")]


# ---------- o que se pode saber, e quando ----------

def test_o_resultado_espera_a_ultima_carta():
    r = mesa()
    hora = ate_parar(r)
    assert r.frase() == "Sua vez"
    r.jogar(PARAR)
    assert r.motor.situacao().terminou      # o motor já sabe
    assert r.frase() == "" and not r.vitorias
    ate_parar(r, hora)
    assert r.frase() == "A banca venceu" and r.vitorias["banca"] == 1


def test_os_pontos_esperam_a_carta():
    r = mesa(COMECO, visao("Q♣ 9♥ 5♦", "2♣ ?", 7, 24))
    hora = ate_parar(r)
    r.jogar(Jogada(0, "pedir"))
    assert r.placar == {0: 19}
    ate_parar(r, hora)
    assert r.placar == {0: 24}


def test_as_tres_frases_do_fim():
    for vencedores, frase, conta in (((0,), "Você venceu", "você"), ((), "Empate", "empate"),
                                     (("banca",), "A banca venceu", "banca")):
        r = mesa(vencedores=vencedores)
        hora = ate_parar(r)
        r.jogar(PARAR)
        ate_parar(r, hora)
        assert r.frase() == frase and dict(r.vitorias) == {conta: 1}


# ---------- cliques no meio do movimento ----------

def test_com_a_mesa_em_movimento_nao_ha_jogada():
    r = mesa()
    assert r.opcoes() == []
    r.jogar(PARAR)
    assert r.motor.jogadas == []


def test_dois_cliques_pedem_uma_carta_so():
    pediu = visao("Q♣ 9♥ A♦", "2♣ ?", 7, 20)
    r = mesa(COMECO, pediu, visao("Q♣ 9♥ A♦ K♦", "2♣ ?", 6, 30))
    ate_parar(r)
    pedir = r.opcoes()[0]
    r.jogar(pedir)
    r.jogar(pedir)
    assert r.motor.jogadas == ["pedir"]


def test_apressar_mostra_tudo_e_conta_uma_vez():
    r = mesa()
    r.apressar()
    r.jogar(PARAR)
    r.passar_o_tempo(5)
    r.apressar()
    r.apressar()
    assert not r.ocupada and r.cartas["banca"][-1] == c("7♣") and len(r.cartas["sapato"]) == 5
    assert r.frase() == "A banca venceu" and r.vitorias["banca"] == 1


def test_rever_repete_os_passos_sem_chamar_o_motor():
    r = mesa()
    r.apressar()
    r.jogar(PARAR)
    primeira = list(r.fila)
    ate_parar(r)
    r.rever()
    assert list(r.fila) == primeira and r.cartas["banca"] == [c("2♣"), None]
    ate_parar(r)
    assert r.motor.jogadas == ["parar"] and r.vitorias["banca"] == 1
    assert r.cartas["banca"][-1] == c("7♣") and len(r.cartas["sapato"]) == 5


def test_nova_partida_guarda_as_vitorias():
    r = mesa()
    r.apressar()
    r.jogar(PARAR)
    r.apressar()
    r.nova(5)
    assert r.semente == 5 and r.vitorias["banca"] == 1 and r.ocupada
    ate_parar(r)
    assert r.frase() == "Sua vez" and r.cartas[MAO] == [c("Q♣"), c("9♥")]
    r.jogar(PARAR)
    r.apressar()
    assert r.vitorias["banca"] == 2


# ---------- um motor pela metade ----------

def test_motor_por_escrever_diz_a_aula():
    def criar(semente):
        raise NotImplementedError("aula 06: escreva aqui")
    r = Roteiro(criar, 1)
    r.passar_o_tempo(0)
    assert "aula 06" in r.frase() and r.opcoes() == [] and not r.ocupada


def test_erro_no_meio_da_jogada_nao_derruba_a_mesa():
    r = mesa()
    r.apressar()
    def quebra(jogada):
        raise IndexError("pop from an empty deque")
    r.motor.jogar = quebra
    r.jogar(PARAR)
    assert "IndexError" in r.frase() and r.opcoes() == []
    r.rever()
    assert not r.ocupada
    r.nova(2)
    assert r.erro == ""
    ate_parar(r)
    assert r.frase() == "Sua vez"


def test_situacao_quebrada_nao_derruba_a_mesa():
    r = mesa()
    def quebra():
        raise TypeError("x")
    r.motor.situacao = quebra
    ate_parar(r)
    assert "TypeError" in r.frase()
