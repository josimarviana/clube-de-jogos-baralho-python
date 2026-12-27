"""mesa_burro.py: desenha o Burro. O que se mexe, e de onde para onde, quem sabe é o rodada.py."""
from __future__ import annotations

import pygame

from arrasto import LARGA, achar
from janela import SUAVE, Janela
from rodada import FORA, LEQUE, MAO_Y, MONTE, NOMES, VAZA, RoteiroRodada, arrumar_mao, parada, trajeto

PEQUENA = 62                    # as cartas de costas dos colegas


class JanelaBurro(Janela):
    jogo, carta_larga, roteiro_do_jogo = "Burro", LARGA, RoteiroRodada

    def __init__(self, criar, semente: int) -> None:
        super().__init__(criar, semente)
        verso = self.imagens["verso"]
        self.costas = pygame.transform.smoothscale(verso, (PEQUENA, verso.get_height() * PEQUENA // LARGA))

    # ---------- o que a pessoa faz ----------
    def clicar(self, ponto) -> None:
        r = self.roteiro
        if r.ocupada:
            seguir = r.so_comprando
            r.apressar()
            self._listar_botoes()
            if not seguir:
                return
        jogada = r.clicada(achar(self._minha_mao(), ponto))
        if jogada is None and pygame.Rect(MONTE, (LARGA, 140)).collidepoint(ponto):
            jogada = next((j for j in r.opcoes() if j.tipo == "comprar"), None)
        if jogada:
            self.jogar(jogada)
            self._listar_botoes()
        else:
            super().clicar(ponto)

    def _acoes(self) -> list:
        r = self.roteiro
        lista = [(str(j).capitalize(), lambda j=j: self.jogar(j)) for j in r.opcoes() if not j.cartas]
        return lista if r.erro else [*lista, ("Rever a rodada", r.rever)]

    # ---------- o desenho ----------
    def _minha_mao(self) -> list:
        r = self.roteiro
        c = parada(r.cena, r.passo) if r.passo else r.cena
        return arrumar_mao(c.mao, [j.cartas[0] for j in r.opcoes() if j.cartas])

    def _mesa(self, agora: float) -> None:
        r = self.roteiro
        c = parada(r.cena, r.passo) if r.passo else r.cena
        for canto, quantas, nome in ((MONTE, c.monte, "Monte"), (FORA, c.fora, "Fora")):
            for i in range(min(4, quantas)):
                self.tela.blit(self.imagens["verso"], (canto[0] - 3 * i, canto[1] - 3 * i))
            self._no_centro(f"{nome} {quantas}", canto[0] + LARGA // 2, canto[1] + 144)
        for quem in range(1, len(NOMES)):
            self._leque(quem, c.outros[quem])
        for quem, carta in c.vaza:
            self.tela.blit(self._imagem(carta), VAZA[quem])
        self._no_centro(f"Você · {len(c.mao)}", 415, MAO_Y - 56)
        for item in self._minha_mao():
            self.tela.blit(self._imagem(item.carta), (item.x, item.y))
        if r.passo:
            t = 1 - (1 - r.andamento(agora)) ** 3
            for carta, de, ate in trajeto(r.cena, r.passo):
                self.tela.blit(self._imagem(carta), tuple(round(a + (b - a) * t) for a, b in zip(de, ate)))
            if r.passo.tipo == "passar":
                x, y = VAZA[r.passo.quem]
                self._no_centro("passa", x + LARGA // 2, y + 56)

    def _leque(self, quem: int, quantas: int) -> None:
        x, y = LEQUE[quem]
        vao = min(18, 88 // max(1, quantas - 1))
        largura = PEQUENA + vao * (max(1, quantas) - 1)
        for i in range(quantas):
            self.tela.blit(self.costas, (x + (150 - largura) // 2 + i * vao, y))
        nome = self.roteiro.nomes[quem]
        self._no_centro(f"{nome} · {quantas}" if quantas else f"{nome} {self._sem_cartas()}", x + 75, y - 28)

    def _sem_cartas(self) -> str:
        return "saiu" if self.roteiro.final else ""         # sem motor, ninguém chegou a jogar

    def _no_centro(self, texto: str, x: int, y: int) -> None:
        self._texto(texto, (x - self.fontes[19].size(texto)[0] // 2, y), 19)

    def _contas(self) -> tuple[str, str]:
        r, v = self.roteiro, self.roteiro.vitorias
        naipe = {"♣": "paus", "♥": "copas", "♠": "espadas", "♦": "ouros"}.get(r.vaza_de())
        return (f"A vaza é de {naipe}" if naipe else "Mesa vazia",
                f"Partidas: {v['partidas']} · você foi o burro: {v['burro']}")
