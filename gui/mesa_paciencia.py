"""mesa_paciencia.py: desenha a Paciência. Onde está cada carta, e o que é uma jogada, quem sabe é o arrasto.py."""
from __future__ import annotations

import pygame

from arrasto import ALTA, LARGA, VOO, NaMesa, RoteiroPaciencia, arrumar
from janela import DOURADO, SUAVE, Janela


class JanelaPaciencia(Janela):
    jogo, outro, carta_larga, roteiro_do_jogo = "Paciência", "21", LARGA, RoteiroPaciencia
    espera = False

    # ---------- o que a pessoa faz ----------
    def clicar(self, ponto) -> None:
        for ret, _, acao in self.botoes:
            if ret.collidepoint(ponto):
                acao()
                self._listar_botoes()
                return
        self.roteiro.apertar(ponto)

    def arrastar(self, ponto) -> None:
        self.roteiro.arrastar(ponto)

    def soltar(self, ponto) -> None:
        self.roteiro.soltar(ponto)

    def teclar(self, letra: str) -> None:
        if self.roteiro.mao is None:        # com uma carta na mão, o teclado espera
            self.roteiro.apressar()
            super().teclar(letra)

    def _acoes(self) -> list:
        r = self.roteiro
        lista = [("Comprar", lambda j=j: self.jogar(j)) for j in r.opcoes() if j.tipo == "comprar"]
        return lista if r.erro else [*lista, ("Desfazer", r.desfazer)]

    # ---------- o desenho ----------
    def _mesa(self, agora: float) -> None:
        r = self.roteiro
        fora, acesos = r.escondidas(), r.destinos()
        na_mesa = arrumar(self._com_a_que_chega())
        for item in na_mesa:
            if item.lugar < 0:
                self._marca(item)
            elif r.passo and (r.passo.monte, r.passo.lugar) == (item.monte, item.lugar):
                if r.passo.tipo == "virar":
                    self._virar((item.x, item.y), None, r.passo.carta, r.andamento(agora))
            elif not (fora and item.monte == fora[0] and item.lugar >= fora[1]):
                self.tela.blit(self._imagem(item.carta), (item.x, item.y))
        for monte in acesos:
            alvo = [i for i in na_mesa if i.monte == monte][-1]
            pygame.draw.rect(self.tela, DOURADO, (alvo.x - 2, alvo.y - 2, LARGA + 4, ALTA + 4), 3)
        if r.passo and r.passo.tipo == "chegar":
            de = next(i for i in na_mesa if i.monte == "monte")
            ate = next(i for i in na_mesa if (i.monte, i.lugar) == (r.passo.monte, r.passo.lugar))
            self._no_meio((r.passo.carta,), (de.x, de.y), (ate.x, ate.y), r.andamento(agora))
        if r.voo:
            destino = next((i for i in na_mesa if (i.monte, i.lugar) == (r.voo.monte, r.voo.lugar)), None)
            if destino:
                self._no_meio(r.voo.cartas, r.voo.canto, (destino.x, destino.y), (agora - r.voo.comecou) / VOO)
        if r.mao:
            self._no_meio(r.mao.cartas, r.mao.canto, r.mao.canto, 1)

    def _com_a_que_chega(self) -> dict:
        """As cartas da mesa, com o lugar da que está a caminho já aberto."""
        r = self.roteiro
        if r.passo and r.passo.tipo == "chegar":
            return {**r.cartas, r.passo.monte: [*r.cartas[r.passo.monte], r.passo.carta]}
        return r.cartas

    def _no_meio(self, cartas, de, ate, t: float) -> None:
        t = min(1.0, max(0.0, t))
        x, y = (round(a + (b - a) * t) for a, b in zip(de, ate))
        for i, carta in enumerate(cartas):
            self.tela.blit(self._imagem(carta), (x, y + 30 * i))

    def _marca(self, item: NaMesa) -> None:
        pygame.draw.rect(self.tela, SUAVE, (item.x, item.y, LARGA, ALTA), 1)
        if item.monte.startswith("fundacao-"):      # o ás que falta, apagado
            apagada = self.imagens["A" + item.monte[-1]].copy()
            apagada.set_alpha(50)
            self.tela.blit(apagada, (item.x, item.y))

    def _contas(self) -> tuple[str, str]:
        r = self.roteiro
        return f"Nas fundações: {r.placar.get(0, 0)} de 52", f"Partidas vencidas: {r.vitorias['você']}"
