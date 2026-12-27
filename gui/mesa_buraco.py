"""mesa_buraco.py: desenha o Buraco. Quem monta a jogada e pergunta se ela vale é o tentativa.py."""
from __future__ import annotations

import pygame

from arrasto import LARGA
from arrumacao import por_naipe, por_valor
from janela import CREME, DOURADO, ESCURO, SUAVE, Janela
from rodada import ERGUIDA
from tentativa import (BAIXA, FILAS, JOGOS_X, LEQUE, LIXO, MINI, MONTE, MORTOS, NOMES, PEQUENA, RoteiroBuraco,
                       arrumar_jogos, arrumar_lixo)


class JanelaBuraco(Janela):
    jogo, carta_larga, roteiro_do_jogo = "Buraco", LARGA, RoteiroBuraco

    def __init__(self, criar, semente: int) -> None:
        super().__init__(criar, semente)
        self.menores = {n: {k: self._reduzir(i, n) for k, i in self.imagens.items()} for n in (PEQUENA, MINI)}
        self.contas: dict = {}

    @staticmethod
    def _reduzir(imagem, largura: int):
        return pygame.transform.smoothscale(imagem, (largura, imagem.get_height() * largura // imagem.get_width()))

    # ---------- o que a pessoa faz ----------
    def clicar(self, ponto) -> None:
        r = self.roteiro
        if r.apertar(ponto):                    # arrumar a mão e escolher cartas vale a qualquer hora
            return
        if r.fase:
            jogo = r.jogo_em(ponto)
            if pygame.Rect(MONTE, (PEQUENA, BAIXA)).collidepoint(ponto):
                r.no_monte()
            elif r.no_lixo(ponto):
                r.na_pilha()
            elif jogo:
                r.no_jogo(jogo)
            else:
                super().clicar(ponto)
            self._listar_botoes()
            return
        super().clicar(ponto)

    def arrastar(self, ponto) -> None:
        self.roteiro.arrastar(ponto)

    def soltar(self, ponto) -> None:
        self.roteiro.soltar(ponto)
        self._listar_botoes()

    def _acoes(self) -> list:
        r, lista = self.roteiro, []
        if r.erro:
            return []
        quantas = len(r.as_escolhidas())
        if r.fase == "comprar":
            lista = [("Comprar do monte", r.no_monte), ("Pegar o lixo", r.na_pilha)]
        elif r.fase and quantas == 1:
            lista = [(r.ultima().capitalize(), r.na_pilha)]
        elif r.fase and quantas > 2:
            lista = [("Abaixar um jogo", r.baixar)]
        if r.minha():
            lista += [("Arrumar por naipe", lambda: r.arrumar_por(por_naipe)),
                      ("Arrumar por valor", lambda: r.arrumar_por(por_valor))]
        return [*lista, ("Rever a rodada", r.rever)]

    # ---------- o desenho ----------
    def _mesa(self, agora: float) -> None:
        r = self.roteiro
        c = r.mostrada()
        verso = self.menores[PEQUENA]["verso"]
        for i in range(min(4, c.monte)):
            self.tela.blit(verso, (MONTE[0] - 2 * i, MONTE[1] - 2 * i))
        self._no_centro(str(c.monte), MONTE[0] + PEQUENA // 2, MONTE[1] + BAIXA + 2)
        for canto in MORTOS[:c.mortos]:
            self.tela.blit(verso, canto)
        self._no_centro(("Sem morto", "1 morto", "2 mortos")[c.mortos], MORTOS[0][0] + PEQUENA // 2 + 2, MORTOS[0][1] + BAIXA + 8)
        pygame.draw.rect(self.tela, SUAVE, (*LIXO, PEQUENA, BAIXA), 1)
        for carta, x, y in arrumar_lixo(c.lixo):
            self.tela.blit(self._pequena(carta), (x, y))
        self._texto(f"Lixo {len(c.lixo)}", (LIXO[0] + PEQUENA + 10, LIXO[1]), 16, SUAVE)
        for quem in range(1, len(NOMES)):
            self._leque(quem, c.outros[quem])
        for d, nome in ((0, "Nós"), (1, "Eles")):
            self._dupla(d, nome, c)
        na_mao = r.pega.posta if r.pega and r.pega.andou else None
        escolhidas = r.as_escolhidas()
        for posta, x, y in r.na_mao():
            if posta is not na_mao:
                self.tela.blit(self._imagem(posta.carta), (x, y - ERGUIDA * (posta in escolhidas)))
        if r.passo:
            self._voo(r.trajeto(), 1 - (1 - r.andamento(agora)) ** 3)
        if na_mao:
            self.tela.blit(self._imagem(na_mao.carta), r.pega.canto)

    def _voo(self, trajeto, t: float) -> None:
        """A carta muda de tamanho no caminho: na mão ela é grande, e na mesa, pequena."""
        for carta, de, ate, sai, chega in trajeto:
            canto = tuple(round(a + (b - a) * t) for a, b in zip(de, ate))
            largura = round(sai + (chega - sai) * t)
            pronta = self.menores.get(largura) if sai == chega else None
            nome = "verso" if carta is None else str(carta)
            self.tela.blit(pronta[nome] if pronta else self._reduzir(self.imagens[nome], largura), canto)

    def _pequena(self, carta):
        return self.menores[PEQUENA]["verso" if carta is None else str(carta)]

    def _dupla(self, d: int, nome: str, c) -> None:
        """Os jogos de uma dupla. A canastra ganha uma faixa: dourada, se é limpa."""
        itens = arrumar_jogos(c.jogos[d], d)
        for i in itens:
            self.tela.blit(self._pequena(i.carta), (i.x, i.y))
        pontos = 0
        for k, jogo in enumerate(c.jogos[d]):
            vale, limpo = self._conta(jogo)
            pontos += vale
            if len(jogo) > 6 and vale:
                deste = [i for i in itens if i.jogo == k]
                x, y, largura = deste[0].x, deste[0].y + BAIXA - 21, deste[-1].x + PEQUENA - deste[0].x
                pygame.draw.rect(self.tela, DOURADO if limpo else SUAVE, (x, y, largura, 21))
                self._no_centro(f"{'limpa' if limpo else 'suja'} {vale}", x + largura // 2, y, 16, ESCURO)
        morto = " · pegou o morto" if c.pegou[d] else ""
        self._texto(f"{nome}{f' · {pontos} na mesa' if pontos else ''}{morto}", (JOGOS_X, FILAS[d][0] - 24), 16, SUAVE)

    def _conta(self, jogo) -> tuple:
        if jogo not in self.contas:
            self.contas[jogo] = self.roteiro.conta(jogo)
        return self.contas[jogo]

    def _leque(self, quem: int, quantas: int) -> None:
        x, y = LEQUE[quem]
        vao = min(7, 80 // max(1, quantas - 1))
        for i in range(quantas):
            self.tela.blit(self.menores[MINI]["verso"], (x + i * vao, y))
        self._texto(f"{NOMES[quem]} {quantas}", (x + MINI + vao * max(0, quantas - 1) + 8, y + 7), 16)

    def _no_centro(self, texto: str, x: int, y: int, tamanho: int = 16, cor=CREME) -> None:
        self._texto(texto, (x - self.fontes[tamanho].size(texto)[0] // 2, y), tamanho, cor)

    def _recado(self) -> str:
        r = self.roteiro
        if r.aviso or not r.pontos:
            return r.aviso
        return "Última rodada: nós {:+}, eles {:+}".format(*r.pontos).replace("-", "−")

    def _contas(self) -> tuple[str, str]:
        r = self.roteiro
        placar = r.placar if r.contada else dict(enumerate(r.cena.placar))
        return (f"Nós {placar[0]} · Eles {placar[1]}", f"Partidas: nós {r.vitorias['nós']} · eles {r.vitorias['eles']}")
