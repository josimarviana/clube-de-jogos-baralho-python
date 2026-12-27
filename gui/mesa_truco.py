"""mesa_truco.py: desenha o Truco. As falas, e a hora em que valem, são do conversa.py."""
from __future__ import annotations

import pygame

from arrasto import LARGA, achar
from conversa import (BALAO, COSTAS, FEITAS, MINI, MONTE, NOMES, VIRA, RoteiroTruco, dizer_pontos, lugares_da_feita, parada,
                      trajeto)
from janela import CREME, DOURADO, ESCURO, SUAVE, Janela
from mesa_burro import JanelaBurro
from rodada import VAZA, arrumar_mao


class JanelaTruco(JanelaBurro):
    """Do Burro, vêm o lugar das quatro pessoas e as cartas de costas."""
    jogo, roteiro_do_jogo = "Truco", RoteiroTruco
    baloes = BALAO

    def __init__(self, criar, semente: int) -> None:
        super().__init__(criar, semente)
        self.menores = {n: {k: self._reduzir(i, n) for k, i in self.imagens.items()} for n in (COSTAS, MINI)}

    @staticmethod
    def _reduzir(imagem, largura: int):
        return pygame.transform.smoothscale(imagem, (largura, imagem.get_height() * largura // imagem.get_width()))

    # ---------- o que a pessoa faz ----------
    def clicar(self, ponto) -> None:
        r = self.roteiro
        jogada = None if r.ocupada else r.clicada(achar(self._minha_mao(), ponto))
        if jogada:
            self.jogar(jogada)
            self._listar_botoes()
        else:
            Janela.clicar(self, ponto)      # um botão, ou só apressar

    def _acoes(self) -> list:
        r = self.roteiro
        falas = [(texto, lambda j=j: r.falar(j)) for texto, j in r.falas()]
        self.apagados = set() if r.pronta else {texto for texto, _ in falas}
        return falas if r.erro else [*falas, ("Rever a rodada", r.rever)]

    # ---------- o desenho ----------
    def _minha_mao(self) -> list:
        r = self.roteiro
        c = parada(r.cena, r.passo) if r.passo else r.cena
        return arrumar_mao(c.mao, [j.cartas[0] for j in r.opcoes() if j.cartas])

    def _mesa(self, agora: float) -> None:
        r = self.roteiro
        c = parada(r.cena, r.passo) if r.passo else r.cena
        for i in range(min(4, c.monte)):
            self.tela.blit(self.imagens["verso"], (MONTE[0] - 3 * i, MONTE[1] - 3 * i))
        for carta in c.vira:
            self.tela.blit(self._imagem(carta), VIRA)
            self._no_centro("Vira", VIRA[0] + LARGA // 2, VIRA[1] + 144)
        for quem in range(1, len(NOMES)):
            self._leque(quem, c.outros[quem])
        for quem, carta in c.vaza:
            self.tela.blit(self._imagem(carta), VAZA[quem])
        for k, (cartas, dupla) in enumerate(c.feitas):
            for carta, canto in zip(cartas, lugares_da_feita(k)):
                self.tela.blit(self.menores[MINI][str(carta)], canto)
            nome = {0: "nós", 1: "eles", None: "cangou"}[dupla]
            self._texto(nome, (FEITAS[k][0] + 4 * (MINI + 3) + 6, FEITAS[k][1] + 14), 16, SUAVE)
        for item in self._minha_mao():
            self.tela.blit(self._imagem(item.carta), (item.x, item.y))
        if r.passo:
            t = 1 - (1 - r.andamento(agora)) ** 3
            for carta, de, ate, sai, chega in trajeto(r.cena, r.passo):
                canto = tuple(round(a + (b - a) * t) for a, b in zip(de, ate))
                imagem, largura = self._imagem(carta), round(sai + (chega - sai) * t)
                self.tela.blit(imagem if largura == LARGA else self._reduzir(imagem, largura), canto)
        if c.fala:
            self._balao(*c.fala)
        if r.passo and r.passo.tipo == "falar":
            self._balao(r.passo.quem, r.passo.texto)

    def _sem_cartas(self) -> str:
        return ""                       # aqui ninguém sai: a mão acaba, e vem outra

    def _balao(self, quem: int, texto: str) -> None:
        largura, altura = self.fontes[34].size(texto)
        ret = pygame.Rect(0, 0, largura + 28, altura + 4)
        ret.center = self.baloes[quem]
        pygame.draw.rect(self.tela, CREME, ret)
        pygame.draw.rect(self.tela, DOURADO, ret, 3)
        self._texto(texto, (ret.x + 14, ret.y + 2), 34, ESCURO)

    def _recado(self) -> str:
        r = self.roteiro
        if r.cena.ferro:
            return "Mão de ferro: ninguém grita"
        return f"Última mão: {dizer_pontos(r.pontos)}" if r.pontos else ""

    def _contas(self) -> tuple[str, str]:
        r, c = self.roteiro, self.roteiro.cena
        vale = f"A mão vale {c.valor}" + (f" · pediram {c.pedido}" if c.pedido else "")
        return (f"Nós {c.placar[0]} · Eles {c.placar[1]}",
                f"Partidas: nós {r.vitorias['nós']} · eles {r.vitorias['eles']}" if r.contada else vale)
