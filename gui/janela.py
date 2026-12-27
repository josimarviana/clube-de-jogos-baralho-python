#!/usr/bin/env python3
"""janela.py: a mesa do 21, com o motor que você escreveu.

  python3 gui/janela.py             uma partida sorteada
  python3 gui/janela.py -s 730      sempre a mesma partida
  python3 gui/janela.py -r sapato   com seis baralhos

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
CREME, SUAVE, DOURADO = (247, 243, 232), (178, 207, 192), (232, 190, 90)

LARGURA, ALTURA, PAINEL = 1120, 700, 290
CARTA = 124
CARTA_ALTA = round(CARTA * 88 / 63)
MESA = LARGURA - PAINEL                 # onde ficam as cartas
LINHA = {"banca": 78, MAO: 452}         # a altura de cada monte
SAPATO = (MESA - CARTA - 40, 265)


class Janela:
    def __init__(self, criar, semente: int) -> None:
        pygame.init()
        self.tela = pygame.display.set_mode((LARGURA, ALTURA), pygame.SCALED | pygame.RESIZABLE)
        pygame.display.set_caption("Clube de Jogos · 21")
        self.imagens = carregar(largura=CARTA)
        self.fontes = {n: pygame.font.Font(str(RAIZ / "gui" / "fonte" / f"Inter-{p}.otf"), n)
                       for n, p in ((16, "Regular"), (19, "SemiBold"), (34, "SemiBold"))}
        self.fundo = self._fundo()
        self.sorteio = random.Random(semente)
        self.faltas = faltas()
        self.roteiro = Roteiro(criar, semente)
        self.palpite = ""
        self.botoes: list[tuple[pygame.Rect, str, object]] = []

    # ---------- o laço ----------
    def rodar(self) -> None:
        relogio = pygame.time.Clock()
        while True:
            for evento in pygame.event.get():       # a fila de eventos, do mais velho ao mais novo
                if evento.type == pygame.QUIT:
                    return
                if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                    self.clicar(evento.pos)
                elif evento.type == pygame.KEYDOWN:
                    self.teclar(evento.unicode)
            self.quadro(time.monotonic())
            pygame.display.flip()
            relogio.tick(60)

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

    def _listar_botoes(self) -> None:
        r = self.roteiro
        itens = []
        if not r.ocupada:
            jogadas = r.opcoes()
            itens = [(str(j).capitalize(), lambda j=j: self.jogar(j)) for j in jogadas]
            if jogadas:
                itens.append(("Palpite", self.pedir_palpite))
            if not r.erro:
                itens.append(("Rever a jogada", r.rever))
            itens.append(("Nova partida", self.nova))
        x, y = MESA + 25, ALTURA - 25 - 52 * len(itens)
        self.botoes = [(pygame.Rect(x, y + 52 * i, PAINEL - 50, 44), texto, acao)
                       for i, (texto, acao) in enumerate(itens)]

    # ---------- o desenho ----------
    def desenhar(self, agora: float) -> None:
        r = self.roteiro
        self.tela.blit(self.fundo, (0, 0))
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
        self._painel()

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
        largura = max(1, round(CARTA * abs(1 - 2 * t)))
        fina = pygame.transform.smoothscale(imagem, (largura, CARTA_ALTA))
        self.tela.blit(fina, (canto[0] + (CARTA - largura) // 2, canto[1]))

    def _painel(self) -> None:
        r, x = self.roteiro, MESA + 25
        pygame.draw.rect(self.tela, ESCURO, (MESA, 0, PAINEL, ALTURA))
        y = self._texto(r.frase() or "...", (x, 32), 34 if len(r.frase()) < 16 else 19, CREME, PAINEL - 50)
        if 0 in r.placar:
            y = self._texto(f"Seus pontos: {r.placar[0]}", (x, y + 14), 19, DOURADO)
        v = r.vitorias
        y = self._texto(f"Você {v['você']} · Banca {v['banca']} · Empates {v['empate']}", (x, y + 10), 16, SUAVE)
        y = self._texto(f"Partida {r.semente}", (x, y + 4), 16, SUAVE)
        if self.palpite and not r.ocupada:
            y = self._texto(self.palpite, (x, y + 14), 19, CREME, PAINEL - 50)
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
            self._texto(f"{i}   {texto}", (ret.x + 14, ret.y + 10), 19)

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


def main() -> None:
    p = argparse.ArgumentParser(description="A mesa do 21, com o seu motor.")
    p.add_argument("-s", "--semente", type=int)
    p.add_argument("-r", "--regra", choices=["padrao", "sapato"], default="padrao")
    a = p.parse_args()

    def criar(semente):
        from baralho.vinte_e_um import REGRAS, VinteEUm
        return VinteEUm(REGRAS[a.regra], semente)

    lista = faltas()
    print("Falta no motor:" if lista else "Nada a escrever no motor do 21. Quem confere são os testes: "
          "python3 -m pytest tests/aula06")
    for linha in lista:
        print("  " + linha)
    try:
        janela = Janela(criar, random.randrange(100_000) if a.semente is None else a.semente)
    except pygame.error as erro:
        sys.exit(f"Não consegui abrir a janela: {erro}")
    janela.rodar()
    pygame.quit()


if __name__ == "__main__":
    main()
