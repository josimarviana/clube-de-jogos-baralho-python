"""mesa_escopa.py: desenha a Escopa. Quais cartas combinam, quem sabe é o captura.py, que pergunta ao motor."""
from __future__ import annotations

import pygame

from arrasto import ALTA, LARGA, achar
from captura import LEQUE, MONTE, NOMES, PILHA, RoteiroEscopa, arrumar_mesa, parada, trajeto
from janela import DOURADO, Janela
from rodada import ERGUIDA, arrumar_mao

PEQUENA = 62                    # as cartas de costas da Carla


class JanelaEscopa(Janela):
    jogo, carta_larga, roteiro_do_jogo = "Escopa", LARGA, RoteiroEscopa

    def __init__(self, criar, semente: int) -> None:
        super().__init__(criar, semente)
        verso = self.imagens["verso"]
        self.costas = pygame.transform.smoothscale(verso, (PEQUENA, verso.get_height() * PEQUENA // LARGA))

    # ---------- o que a pessoa faz ----------
    def clicar(self, ponto) -> None:
        r = self.roteiro
        item = None if r.ocupada else achar(self._cartas(), ponto)
        if item:
            r.escolher(item.carta)
            self._listar_botoes()
        else:
            super().clicar(ponto)

    def _acoes(self) -> list:
        r = self.roteiro
        jogada, lista = r.pronta() if r.escolhidas else None, []
        if jogada:
            lista.append(("Deixar na mesa" if len(jogada.cartas) == 1 else "Levar", lambda: self.jogar(jogada)))
        return lista if r.erro else [*lista, ("Rever a rodada", r.rever)]

    # ---------- o desenho ----------
    def _cartas(self) -> list:
        """As da mesa e as da sua mão, na ordem do desenho."""
        r = self.roteiro
        c = parada(r.cena, r.passo) if r.passo else r.cena
        return [*arrumar_mesa(c.mesa), *arrumar_mao(c.mao, r.escolhidas)]

    def _mesa(self, agora: float) -> None:
        r = self.roteiro
        c = parada(r.cena, r.passo) if r.passo else r.cena
        self._monte(MONTE, c.monte, f"Monte {c.monte}")
        for quem, canto in enumerate(PILHA):
            escopas = f" · escopas {c.escopas[quem]}" if c.escopas[quem] else ""
            self._monte(canto, c.pilhas[quem], f"Levou {c.pilhas[quem]}{escopas}")
        self._leque(c.outros[1])
        cabem = r.cabem()
        for item in self._cartas():
            y = item.y - ERGUIDA * (item.monte == "mesa" and item.carta in r.escolhidas)
            self.tela.blit(self._imagem(item.carta), (item.x, y))
            if item.carta in cabem or item.carta in r.escolhidas:
                pygame.draw.rect(self.tela, DOURADO, (item.x - 2, y - 2, LARGA + 4, ALTA + 4),
                                 6 if item.carta in r.escolhidas else 3)
        if r.passo:
            t = 1 - (1 - r.andamento(agora)) ** 3
            for carta, de, ate in trajeto(r.cena, r.passo):
                self.tela.blit(self._imagem(carta), tuple(round(a + (b - a) * t) for a, b in zip(de, ate)))

    def _monte(self, canto, quantas: int, texto: str) -> None:
        for i in range(min(4, quantas)):
            self.tela.blit(self.imagens["verso"], (canto[0] - 3 * i, canto[1] - 3 * i))
        self._no_centro(texto, canto[0] + LARGA // 2, canto[1] - 34)

    def _leque(self, quantas: int) -> None:
        x, y = LEQUE[1]
        for i in range(quantas):
            self.tela.blit(self.costas, (x - 18 + 18 * i, y))
        self._no_centro(NOMES[1], x + PEQUENA // 2, y - 30)

    def _no_centro(self, texto: str, x: int, y: int) -> None:
        self._texto(texto, (x - self.fontes[19].size(texto)[0] // 2, y), 19)

    def _contas(self) -> tuple[str, str]:
        r = self.roteiro
        placar, v = r.cena.placar, r.vitorias
        comeco = f"Partidas: você {v['você']} · Carla {v['carla']}" if v["partidas"] else "Primeira rodada"
        return (f"Você {placar[0]} · Carla {placar[1]}",
                f"Última rodada: {r.pontos[0]} a {r.pontos[1]}" if r.pontos else comeco)
