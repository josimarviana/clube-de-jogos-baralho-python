"""mesa_cacheta.py: desenha a Cacheta. A ordem da mão e o que se mexe, quem sabe é o arrumacao.py."""
from __future__ import annotations

import pygame

from arrasto import ALTA, LARGA
from arrumacao import LEQUE, LIXO, MONTE, NOMES, RoteiroCacheta, arrumar_jogos, por_naipe, por_valor
from janela import DOURADO, Janela
from rodada import ERGUIDA

PEQUENA = 62                    # as cartas de costas das outras


class JanelaCacheta(Janela):
    jogo, carta_larga, roteiro_do_jogo = "Cacheta", LARGA, RoteiroCacheta

    def __init__(self, criar, semente: int) -> None:
        super().__init__(criar, semente)
        verso = self.imagens["verso"]
        self.costas = pygame.transform.smoothscale(verso, (PEQUENA, verso.get_height() * PEQUENA // LARGA))

    # ---------- o que a pessoa faz ----------
    def clicar(self, ponto) -> None:
        r = self.roteiro
        if r.apertar(ponto):                    # a mão é sua: arrumar vale também na vez das outras
            return
        for origem, canto in (("monte", MONTE), ("lixo", LIXO)):
            if not r.ocupada and pygame.Rect(canto, (LARGA, ALTA)).collidepoint(ponto):
                if origem == "lixo" and r.escolhida:
                    r.descartar(r.escolhida)
                else:
                    r.comprar(origem)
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
        if r.da_fase("comprar"):
            lista = [(str(j).capitalize(), lambda j=j: self.jogar(j)) for j in r.opcoes()]
        elif r.da_fase("descartar") and r.escolhida:
            lista = [("Descartar", lambda: r.descartar(r.escolhida)), ("Bater", r.bater)]
        if r.minha():
            lista += [("Arrumar por naipe", lambda: r.arrumar_por(por_naipe)),
                      ("Arrumar por valor", lambda: r.arrumar_por(por_valor))]
        return lista if r.erro else [*lista, ("Rever a rodada", r.rever)]

    # ---------- o desenho ----------
    def _mesa(self, agora: float) -> None:
        r = self.roteiro
        c = r.mostrada()
        for i in range(min(4, c.monte)):
            self.tela.blit(self.imagens["verso"], (MONTE[0] - 3 * i, MONTE[1] - 3 * i))
        self._no_centro(f"Monte {c.monte}", MONTE[0] + LARGA // 2, MONTE[1] + ALTA + 4)
        pygame.draw.rect(self.tela, DOURADO if self._cabe_no_lixo() else (31, 107, 74), (*LIXO, LARGA, ALTA), 3)
        if c.lixo:
            self.tela.blit(self._imagem(c.lixo[-1]), LIXO)
            if self._cabe_no_lixo():
                pygame.draw.rect(self.tela, DOURADO, (LIXO[0] - 2, LIXO[1] - 2, LARGA + 4, ALTA + 4), 3)
        self._no_centro(f"Lixo {len(c.lixo)}", LIXO[0] + LARGA // 2, LIXO[1] + ALTA + 4)
        for quem in range(1, len(NOMES)):
            self._leque(quem, c.outros[quem])
        for item in arrumar_jogos(c.mostra):
            self.tela.blit(self._imagem(item.carta), (item.x, item.y))
        na_mao = r.pega.posta if r.pega and r.pega.andou else None
        for posta, x, y in r.na_mao():
            if posta is not na_mao:
                self.tela.blit(self._imagem(posta.carta), (x, y - ERGUIDA * (posta is r.escolhida)))
        if r.passo:
            t = 1 - (1 - r.andamento(agora)) ** 3
            for carta, de, ate in r.trajeto():
                self.tela.blit(self._imagem(carta), tuple(round(a + (b - a) * t) for a, b in zip(de, ate)))
        if na_mao:
            self.tela.blit(self._imagem(na_mao.carta), r.pega.canto)

    def _cabe_no_lixo(self) -> bool:
        r = self.roteiro
        return bool(r.pega and r.pega.andou and r.da_fase("descartar"))

    def _leque(self, quem: int, quantas: int) -> None:
        x, y = LEQUE[quem]
        vao = min(18, 98 // max(1, quantas - 1))
        largura = PEQUENA + vao * (max(1, quantas) - 1)
        for i in range(quantas):
            self.tela.blit(self.costas, (x + (160 - largura) // 2 + i * vao, y))
        self._no_centro(NOMES[quem], x + 80, y - 30)

    def _no_centro(self, texto: str, x: int, y: int) -> None:
        self._texto(texto, (x - self.fontes[19].size(texto)[0] // 2, y), 19)

    def _recado(self) -> str:
        return self.roteiro.aviso

    def _contas(self) -> tuple[str, str]:
        v = self.roteiro.vitorias
        return (" · ".join(f"{nome} {v[nome]}" for nome in NOMES), f"Empates: {v['empate']}")
