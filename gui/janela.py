#!/usr/bin/env python3
"""janela.py: a mesa do Clube, com o motor que você escreveu. Abre no 21; um botão troca de jogo.

  python3 gui/janela.py                  uma partida sorteada de 21
  python3 gui/janela.py paciencia        a Paciência
  python3 gui/janela.py burro            o Burro, com três colegas
  python3 gui/janela.py escopa           a Escopa, contra a Carla
  python3 gui/janela.py cacheta          a Cacheta, com a Ana e a Carla
  python3 gui/janela.py buraco           o Buraco, com a Carla, contra o Bruno e o professor
  python3 gui/janela.py truco            o Truco, com a Carla, contra o Bruno e o professor
  python3 gui/janela.py poquer           o Pôquer, com o Bruno, a Carla e o professor
  python3 gui/janela.py -s 730           sempre a mesma partida
  python3 gui/janela.py 21 -r sapato     com seis baralhos
  python3 gui/janela.py paciencia -r uma-a-uma

Aqui só se desenha e se avisa onde foi o clique. A ordem das cartas está no roteiro.py; as regras, no motor.
"""
from __future__ import annotations

import argparse
import os
import random
import sys
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
MOTOR = Path(os.environ.get("MOTOR", RAIZ / "student-engine")).resolve()
KIT = RAIZ / "assets" / "baralho-do-clube"
sys.path[:0] = [str(RAIZ / "gui"), str(KIT), str(MOTOR), str(RAIZ / "contracts")]
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

try:
    import pygame
except ImportError:
    sys.exit("Falta o Pygame. Instale com:  python3 -m pip install pygame-ce")

from carregar import carregar          # noqa: E402  (o Baralho do Clube)
from revisao import faltas             # noqa: E402
from roteiro import MAO, Roteiro       # noqa: E402

# as cores do livro 3
FUNDO_1, FUNDO_2, ESCURO = (11, 46, 34), (31, 107, 74), (20, 67, 47)
CREME, SUAVE, DOURADO, APAGADO = (247, 243, 232), (178, 207, 192), (232, 190, 90), (96, 130, 113)

LARGURA, ALTURA, PAINEL = 1120, 700, 290
CARTA = 124
MESA = LARGURA - PAINEL                 # onde ficam as cartas
LINHA = {"banca": 78, MAO: 452}         # a altura de cada monte
SAPATO = (MESA - CARTA - 40, 265)


class Janela:
    """A janela do 21. As dos outros jogos herdam dela o laço, o painel e os botões."""
    jogo, carta_larga, roteiro_do_jogo = "21", CARTA, Roteiro
    espera = True                       # com a mesa em movimento, os botões somem

    def __init__(self, criar, semente: int) -> None:
        pygame.init()
        self.tela = pygame.display.get_surface()        # ao trocar de jogo, a janela já está aberta
        if self.tela is None:
            self.tela = pygame.display.set_mode((LARGURA, ALTURA), pygame.SCALED | pygame.RESIZABLE)
        pygame.display.set_caption(f"Clube de Jogos · {self.jogo}")
        self.imagens = carregar(largura=self.carta_larga)
        self.fontes = {n: pygame.font.Font(str(RAIZ / "gui" / "fonte" / f"Inter-{p}.otf"), n)
                       for n, p in ((16, "Regular"), (19, "SemiBold"), (34, "SemiBold"))}
        self.fundo = self._fundo()
        self.sorteio = random.Random(semente)
        self.faltas = faltas(jogo=self.jogo)
        self.roteiro = self.roteiro_do_jogo(criar, semente)
        self.escolhendo = False             # os botões mostram a lista de jogos
        self.outro = ""                     # o jogo que a pessoa escolheu nela
        self.palpite = ""
        self.apagados: set[str] = set()     # os botões que ainda não valem
        self.botoes: list[tuple[pygame.Rect, str, object]] = []

    # ---------- o laço ----------
    def rodar(self) -> bool:
        """Devolve True se a pessoa pediu outro jogo, e False se fechou a janela."""
        relogio = pygame.time.Clock()
        while not self.outro:
            for evento in pygame.event.get():       # a fila de eventos, do mais velho ao mais novo
                if evento.type == pygame.QUIT:
                    return False
                if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                    self.clicar(evento.pos)
                elif evento.type == pygame.MOUSEMOTION:
                    self.arrastar(evento.pos)
                elif evento.type == pygame.MOUSEBUTTONUP and evento.button == 1:
                    self.soltar(evento.pos)
                elif evento.type == pygame.KEYDOWN:
                    self.teclar(evento.unicode)
            self.quadro(time.monotonic())
            pygame.display.flip()
            relogio.tick(60)
        return True

    def quadro(self, agora: float) -> None:
        self.roteiro.passar_o_tempo(agora)
        self._listar_botoes()
        self.desenhar(agora)

    # ---------- o que a pessoa faz ----------
    def clicar(self, ponto) -> None:
        if self.roteiro.ocupada:
            self.roteiro.apressar()
            self._listar_botoes()
            return
        for ret, _, acao in self.botoes:
            if ret.collidepoint(ponto):
                acao()
                self._listar_botoes()       # o próximo clique da fila já vê a mesa nova
                return

    def arrastar(self, ponto) -> None:
        """No 21 não se arrasta carta."""

    def soltar(self, ponto) -> None:
        """No 21, o clique vale quando o botão desce."""

    def teclar(self, letra: str) -> None:
        """1, 2...: o botão com esse número, de cima para baixo."""
        if self.roteiro.ocupada:
            self.roteiro.apressar()
        elif letra.isdecimal() and 1 <= int(letra) <= len(self.botoes):
            self.botoes[int(letra) - 1][2]()
        self._listar_botoes()

    def jogar(self, jogada) -> None:
        self.palpite = ""
        self.roteiro.jogar(jogada)

    def nova(self) -> None:
        self.palpite = ""
        self.roteiro.nova(self.sorteio.randrange(100_000))

    def pedir_palpite(self) -> None:
        try:
            from baralho.mesa import palpites
            chance, jogada = palpites(self.roteiro.motor, self.sorteio, 300)[0]
            self.palpite = f"Palpite: {jogada} ({chance:.0%})"
        except NotImplementedError:
            self.palpite = "O palpite é da aula 32"
        except Exception as erro:
            self.palpite = f"Sem palpite: {type(erro).__name__}"

    def escolher_jogo(self) -> None:
        self.escolhendo = not self.escolhendo

    def ir_para(self, jogo: str) -> None:
        self.outro = jogo

    def _acoes(self) -> list:
        """Os botões que são deste jogo: (texto, o que fazer)."""
        r = self.roteiro
        jogadas = r.opcoes()
        itens = [(str(j).capitalize(), lambda j=j: self.jogar(j)) for j in jogadas]
        if jogadas:
            itens.append(("Palpite", self.pedir_palpite))
        return itens if r.erro else [*itens, ("Rever a jogada", r.rever)]

    def _listar_botoes(self) -> None:
        r = self.roteiro
        itens = []
        if self.escolhendo:
            itens = [(jogo, lambda jogo=jogo: self.ir_para(jogo)) for jogo in JOGOS if jogo != self.jogo]
            itens.append(("Voltar", self.escolher_jogo))
        elif not r.ocupada or not self.espera:
            itens = [*self._acoes(), ("Nova partida", self.nova), ("Outro jogo", self.escolher_jogo)]
        x, y = MESA + 25, ALTURA - 25 - 52 * len(itens)
        self.botoes = [(pygame.Rect(x, y + 52 * i, PAINEL - 50, 44), texto, acao)
                       for i, (texto, acao) in enumerate(itens)]

    # ---------- o desenho ----------
    def desenhar(self, agora: float) -> None:
        self.tela.blit(self.fundo, (0, 0))
        self._mesa(agora)
        self._painel()

    def _mesa(self, agora: float) -> None:
        r = self.roteiro
        for i in range(min(4, len(r.cartas.get(r.monte_fechado, ())) if r.motor else 0)):
            self.tela.blit(self.imagens["verso"], (SAPATO[0] - 3 * i, SAPATO[1] - 3 * i))
        for monte, y in LINHA.items():
            cartas = r.cartas.get(monte, [])
            total = len(cartas) + sum(p.monte == monte and p.tipo == "chegar"
                                      for p in (r.passo, *r.fila) if p)
            self._texto("Banca" if monte == "banca" else "Você", (45, y - 34), 19)
            for lugar, carta in enumerate(cartas):
                if r.passo and (r.passo.tipo, r.passo.monte, r.passo.lugar) == ("virar", monte, lugar):
                    self._virar(self._lugar(monte, lugar, total), carta, r.passo.carta, r.andamento(agora))
                else:
                    self.tela.blit(self._imagem(carta), self._lugar(monte, lugar, total))
            if r.passo and r.passo.monte == monte and r.passo.tipo == "chegar":
                self._chegar(self._lugar(monte, r.passo.lugar, total), r.passo.carta, r.andamento(agora))

    def _lugar(self, monte: str, lugar: int, total: int) -> tuple[int, int]:
        """O canto da carta. Quando não cabem lado a lado, elas se cobrem."""
        cabe = MESA - 90 - CARTA
        vao = min(CARTA + 14, cabe // max(1, total - 1))
        return 45 + lugar * vao, LINHA[monte]

    def _imagem(self, carta):
        return self.imagens["verso" if carta is None else str(carta)]

    def _chegar(self, destino, carta, t: float) -> None:
        t = 1 - (1 - t) ** 3                # sai depressa e pousa devagar
        x = SAPATO[0] + (destino[0] - SAPATO[0]) * t
        y = SAPATO[1] + (destino[1] - SAPATO[1]) * t
        self.tela.blit(self._imagem(carta), (round(x), round(y)))

    def _virar(self, canto, de, para, t: float) -> None:
        """A carta afina até sumir e volta com a outra face."""
        imagem = self._imagem(de if t < 0.5 else para)
        largura = max(1, round(imagem.get_width() * abs(1 - 2 * t)))
        fina = pygame.transform.smoothscale(imagem, (largura, imagem.get_height()))
        self.tela.blit(fina, (canto[0] + (imagem.get_width() - largura) // 2, canto[1]))

    def _painel(self) -> None:
        r, x = self.roteiro, MESA + 25
        pygame.draw.rect(self.tela, ESCURO, (MESA, 0, PAINEL, ALTURA))
        y = self._texto(r.frase() or "...", (x, 32), 34 if len(r.frase()) < 16 else 19, CREME, PAINEL - 50)
        if 0 in r.placar:
            y = self._texto(self._contas()[0], (x, y + 14), 19, DOURADO)
        y = self._texto(self._contas()[1], (x, y + 10), 16, SUAVE)
        y = self._texto(f"Partida {r.semente}", (x, y + 4), 16, SUAVE)
        if self._recado() and not r.ocupada:
            y = self._texto(self._recado(), (x, y + 14), 19, CREME, PAINEL - 50)
        if self.faltas:
            y = self._texto("Falta no motor:", (x, y + 18), 19, DOURADO)
            for linha in self.faltas[:3]:
                y = self._texto(linha, (x, y + 6), 16, CREME, PAINEL - 50)
            if len(self.faltas) > 3:
                self._texto(f"e mais {len(self.faltas) - 3}, no terminal", (x, y + 6), 16, SUAVE)
        rato = pygame.mouse.get_pos()
        for i, (ret, texto, _) in enumerate(self.botoes, 1):
            pygame.draw.rect(self.tela, FUNDO_2 if ret.collidepoint(rato) else FUNDO_1, ret)
            pygame.draw.rect(self.tela, SUAVE, ret, 1)
            self._texto(f"{i}   {texto}", (ret.x + 14, ret.y + 10), 19, APAGADO if texto in self.apagados else CREME)

    def _recado(self) -> str:
        return self.palpite

    def _contas(self) -> tuple[str, str]:
        v = self.roteiro.vitorias
        return (f"Seus pontos: {self.roteiro.placar.get(0)}",
                f"Você {v['você']} · Banca {v['banca']} · Empates {v['empate']}")

    def _texto(self, texto: str, ponto, tamanho: int, cor=CREME, largura: int = 0) -> int:
        """Escreve, quebrando a linha na largura pedida. Devolve a altura em que parou."""
        fonte, (x, y) = self.fontes[tamanho], ponto
        linhas, linha = [], ""
        for palavra in texto.split(" "):
            nova = f"{linha} {palavra}" if linha else palavra
            if largura and linha and fonte.size(nova)[0] > largura:
                linhas.append(linha)
                nova = palavra
            linha = nova
        for linha in [*linhas, linha]:
            self.tela.blit(fonte.render(linha, True, cor), (x, y))
            y += fonte.get_linesize()
        return y

    def _fundo(self):
        """O degradê do livro 3, do canto de cima ao de baixo."""
        dois = pygame.Surface((2, 2))
        meio = tuple((a + b) // 2 for a, b in zip(FUNDO_1, FUNDO_2))
        for ponto, cor in (((0, 0), FUNDO_1), ((1, 0), meio), ((0, 1), meio), ((1, 1), FUNDO_2)):
            dois.set_at(ponto, cor)
        return pygame.transform.smoothscale(dois, (LARGURA, ALTURA)).convert()


def criar_21(regra: str):
    def criar(semente):
        from baralho.vinte_e_um import REGRAS, VinteEUm
        return VinteEUm(REGRAS[regra], semente)
    return criar


def criar_paciencia(regra: str):
    def criar(semente):
        from baralho.paciencia import REGRAS, Paciencia
        return Paciencia(REGRAS[regra], semente)
    return criar


def criar_burro(regra: str):
    def criar(semente):
        from baralho.burro import REGRAS, Burro
        return Burro(REGRAS[regra], semente)      # você e três colegas
    return criar


def criar_escopa(regra: str):
    def criar(semente):
        from baralho.escopa import REGRAS, Escopa
        return Escopa(REGRAS[regra], semente)     # duas pessoas
    return criar


def criar_cacheta(regra: str):
    def criar(semente):
        from baralho.cacheta import REGRAS, Cacheta
        return Cacheta(REGRAS[regra], semente, jogadores=3)     # você, a Ana e a Carla
    return criar


def criar_buraco(regra: str):
    def criar(semente):
        from baralho.buraco import REGRAS, Buraco
        return Buraco(REGRAS[regra], semente)     # duas duplas
    return criar


def criar_truco(regra: str):
    def criar(semente):
        from baralho.truco import REGRAS, Truco
        return Truco(REGRAS[regra], semente)      # duas duplas
    return criar


def criar_poquer(regra: str):
    def criar(semente):
        from baralho.poquer import REGRAS, Poquer
        return Poquer(REGRAS[regra], semente, jogadores=4)
    return criar


# jogo -> (como criar o motor, as regras, a aula dos testes)
JOGOS = {"21": (criar_21, ("padrao", "sapato"), "aula06"),
         "Paciência": (criar_paciencia, ("padrao", "uma-a-uma", "tres-voltas"), "aula10"),
         "Burro": (criar_burro, ("padrao", "compra-uma"), "aula13"),
         "Escopa": (criar_escopa, ("padrao", "a-21"), "aula21"),
         "Cacheta": (criar_cacheta, ("padrao", "dez-cartas", "com-coringas"), "aula18"),
         "Buraco": (criar_buraco, ("padrao", "aberto"), "aula25"),
         "Truco": (criar_truco, ("padrao", "mao-vale-2", "paulista"), "aula28"),
         "Pôquer": (criar_poquer, ("padrao", "limite-fixo"), "aula32")}


def main() -> None:
    from mesa_buraco import JanelaBuraco
    from mesa_burro import JanelaBurro
    from mesa_cacheta import JanelaCacheta
    from mesa_escopa import JanelaEscopa
    from mesa_paciencia import JanelaPaciencia
    from mesa_poquer import JanelaPoquer
    from mesa_truco import JanelaTruco

    janelas = {"21": Janela, "Paciência": JanelaPaciencia, "Burro": JanelaBurro, "Escopa": JanelaEscopa,
               "Cacheta": JanelaCacheta, "Buraco": JanelaBuraco, "Truco": JanelaTruco,
               "Pôquer": JanelaPoquer}
    pedidos = {"21": "21", "paciencia": "Paciência", "burro": "Burro", "escopa": "Escopa",
               "cacheta": "Cacheta", "buraco": "Buraco", "truco": "Truco", "poquer": "Pôquer"}

    p = argparse.ArgumentParser(description="A mesa do Clube, com o seu motor.")
    p.add_argument("jogo", nargs="?", choices=list(pedidos), default="21")
    p.add_argument("-s", "--semente", type=int)
    p.add_argument("-r", "--regra", default="padrao",
                   help="21: padrao, sapato; paciencia: padrao, uma-a-uma, tres-voltas; burro: padrao, compra-uma; "
                        "escopa: padrao, a-21; cacheta: padrao, dez-cartas, com-coringas; buraco: padrao, aberto; "
                        "truco: padrao, mao-vale-2, paulista; poquer: padrao, limite-fixo")
    a = p.parse_args()
    jogo, regra, semente = pedidos[a.jogo], a.regra, a.semente
    if regra not in JOGOS[jogo][1]:
        p.error(f"no jogo {a.jogo}, a regra é uma destas: {', '.join(JOGOS[jogo][1])}")

    while True:
        criar, _, aula = JOGOS[jogo]
        lista = faltas(jogo=jogo)
        print(f"{jogo}: falta no motor:" if lista else f"{jogo}: nada a escrever no motor. Quem confere são os testes: "
              f"python3 -m pytest tests/{aula}")
        for linha in lista:
            print("  " + linha)
        try:
            janela = janelas[jogo](criar(regra), random.randrange(100_000) if semente is None else semente)
        except pygame.error as erro:
            sys.exit(f"Não consegui abrir a janela: {erro}")
        if not janela.rodar():
            break
        jogo, regra, semente = janela.outro, "padrao", None
    pygame.quit()


if __name__ == "__main__":
    from janela import main              # o mesmo módulo que a mesa da Paciência importa
    main()
