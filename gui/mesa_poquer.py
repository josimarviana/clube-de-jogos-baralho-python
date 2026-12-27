"""mesa_poquer.py: desenha o Pôquer. A régua, o fim da mão e o pote são do aposta.py."""
from __future__ import annotations

import pygame

from aposta import NOMES, REGUA, REGUA_Y, RoteiroPoquer, lugar_de
from arrasto import LARGA
from conversa import COSTAS
from janela import CREME, DOURADO, ESCURO, SUAVE, Janela
from mesa_truco import JanelaTruco
from rodada import EU, LEQUE, MAO_Y, arrumar_mao

CARTAS_DA_MESA, VAO = (190, 226), 92                    # a primeira das cinco, e a distância entre elas
MENOR = 82
POTE = (415, 356)
APOSTAS = ((415, 440), (99, 312), (415, 170), (725, 312))       # o meio da aposta de cada um
FICHAS = ((178, 87, 80), (92, 132, 196), (70, 150, 104))        # as três da capa: vermelha, azul e verde


class JanelaPoquer(JanelaTruco):
    """Do Truco, vêm os balões, as cartas menores e os botões que esperam."""
    jogo, roteiro_do_jogo = "Pôquer", RoteiroPoquer
    baloes = ((130, 610), (99, 340), (590, 88), (725, 340))

    def __init__(self, criar, semente: int) -> None:
        super().__init__(criar, semente)
        self.menores[MENOR] = {k: self._reduzir(i, MENOR) for k, i in self.imagens.items()}
        self.puxando = False

    # ---------- o que a pessoa faz ----------
    def clicar(self, ponto) -> None:
        if self.roteiro.limites() and self._na_regua(ponto):
            self.puxando = True
            self.arrastar(ponto)
        else:
            Janela.clicar(self, ponto)

    def arrastar(self, ponto) -> None:
        if self.puxando:
            self.roteiro.puxar(ponto[0])
            self._listar_botoes()

    def soltar(self, ponto) -> None:
        self.puxando = False

    @staticmethod
    def _na_regua(ponto) -> bool:
        return REGUA[0] - 16 <= ponto[0] <= REGUA[1] + 16 and abs(ponto[1] - REGUA_Y) <= 18

    # ---------- o desenho ----------
    def _cena(self):
        """Carta aberta e pote pago aparecem no começo do passo: é para isso que ele dura."""
        r = self.roteiro
        return r.passo.depois if r.passo and r.passo.tipo in ("abrir", "mostrar", "ganhar") else r.cena

    def _mesa(self, agora: float) -> None:
        r, c = self.roteiro, self._cena()
        for i, carta in enumerate(c.mesa):
            self._carta(carta, (CARTAS_DA_MESA[0] + i * VAO, CARTAS_DA_MESA[1]), MENOR, carta in c.cinco)
        if c.pote:
            self._ficha(f"Pote {c.pote}", POTE)
        for quem in range(1, len(NOMES)):
            self._pessoa(quem, c)
        for quem, quanto in enumerate(c.apostado):
            if quanto:
                self._ficha(str(quanto), APOSTAS[quem])
        self._no_centro(self._nome(EU, c), 415, MAO_Y - 76)
        for item in arrumar_mao(c.mao):
            self._carta(item.carta, (item.x, item.y), LARGA, item.carta in c.cinco)
        if r.limites():
            self._regua()
        if r.passo and r.passo.tipo == "falar":
            self._balao(r.passo.quem, r.passo.texto)

    def _carta(self, carta, canto, largura: int, ganhou: bool) -> None:
        imagem = self._imagem(carta) if largura == LARGA else self.menores[largura]["verso" if carta is None else str(carta)]
        self.tela.blit(imagem, canto)
        if ganhou:
            pygame.draw.rect(self.tela, DOURADO, imagem.get_rect(topleft=canto).inflate(8, 8), 4)

    def _nome(self, quem: int, c) -> str:
        botao = " · botão" if quem == c.botao and any(c.investido) else ""
        return f"{NOMES[quem]} · {c.fichas[quem]}{botao}"

    def _pessoa(self, quem: int, c) -> None:
        x, y = LEQUE[quem]
        self._no_centro(self._nome(quem, c), x + 75, y - 28)
        if not c.ativos[quem]:
            self._no_centro("correu" if c.fichas[quem] or c.investido[quem] else "saiu", x + 75, y + 30)
            return
        for i, carta in enumerate(c.abertas.get(quem, (None, None))):
            self._carta(carta, (x + 9 + i * (COSTAS + 8), y), COSTAS, carta is not None and carta in c.cinco)

    def _ficha(self, texto: str, meio) -> None:
        """Três fichas empilhadas e o número ao lado."""
        largura = 40 + self.fontes[19].size(texto)[0]
        x, y = meio[0] - largura // 2, meio[1]
        for i, cor in enumerate(FICHAS):
            ret = pygame.Rect(x, y + 6 - 6 * i, 30, 14)
            pygame.draw.ellipse(self.tela, cor, ret)
            pygame.draw.ellipse(self.tela, CREME, ret, 2)
        self._texto(texto, (x + 40, y - 6), 19, DOURADO)

    def _regua(self) -> None:
        minimo, tudo = self.roteiro.limites()
        valor = min(tudo, max(minimo, self.roteiro.valor))
        pygame.draw.line(self.tela, SUAVE, (REGUA[0], REGUA_Y), (REGUA[1], REGUA_Y), 4)
        x = lugar_de(valor, minimo, tudo)
        pygame.draw.rect(self.tela, CREME, (x - 7, REGUA_Y - 14, 14, 28))
        pygame.draw.rect(self.tela, ESCURO, (x - 7, REGUA_Y - 14, 14, 28), 2)
        self._texto(str(minimo), (REGUA[0] - 24 - self.fontes[16].size(str(minimo))[0], REGUA_Y - 10), 16, SUAVE)
        self._texto(str(tudo), (REGUA[1] + 24, REGUA_Y - 10), 16, SUAVE)

    def _recado(self) -> str:
        r = self.roteiro
        return f"Último pote: {r.ultima}" if r.ultima else ""

    def _contas(self) -> tuple[str, str]:
        r, c = self.roteiro, self._cena()
        total = c.pote + sum(c.apostado)
        return (f"Suas fichas: {c.fichas[EU]}",
                f"Partidas: {r.vitorias['partidas']} · suas: {r.vitorias['você']}" if r.contada else f"No pote, ao todo: {total}")
