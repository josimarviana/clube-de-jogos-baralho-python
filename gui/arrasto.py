"""arrasto.py: a Paciência na mesa, com a carta na mão. Não abre janela e não conhece o Pygame.

Duas perguntas são só da tela: em que carta está o ponteiro, e onde a carta foi solta.
Enquanto ela está na mão, o motor não sabe de nada: a jogada só existe quando a carta cai.
"""
from __future__ import annotations

from dataclasses import dataclass

from roteiro import Passo, Roteiro, montes

LARGA, ALTA = 100, 140          # o tamanho da carta
PASSO_X, MARGEM = 114, 24       # de uma coluna à outra; da borda à primeira
TOPO, COLUNAS = 24, 190         # a altura da fileira de cima e a das colunas
FUNDO = 690                     # nada passa daqui
COSTAS, FRENTE = 12, 30         # quanto aparece de uma carta coberta
LEQUE = 24                      # no descarte aparecem três
PARADO = 6                      # menos que isso, em pixels, foi um clique
VOO = 0.12                      # segundos até a carta solta chegar ao lugar

FUNDACOES = ("fundacao-♣", "fundacao-♥", "fundacao-♠", "fundacao-♦")
BASES = {"monte": (MARGEM, TOPO), "descarte": (MARGEM + PASSO_X, TOPO),
         **{f: (MARGEM + (3 + i) * PASSO_X, TOPO) for i, f in enumerate(FUNDACOES)},
         **{f"coluna-{i + 1}": (MARGEM + i * PASSO_X, COLUNAS) for i in range(7)}}


@dataclass(frozen=True)
class NaMesa:
    """Uma carta e o seu canto. Lugar -1 é a marca do monte, que está lá mesmo sem carta."""
    monte: str
    lugar: int
    carta: object
    x: int
    y: int

    def contem(self, ponto) -> bool:
        return self.x <= ponto[0] < self.x + LARGA and self.y <= ponto[1] < self.y + ALTA


def arrumar(cartas: dict[str, list]) -> list[NaMesa]:
    """Todas as cartas na ordem do desenho: quem vem depois cobre quem veio antes."""
    lista = []
    for monte, (x, y) in BASES.items():
        lista.append(NaMesa(monte, -1, None, x, y))
        pilha = cartas.get(monte, ())
        if monte.startswith("coluna-"):
            costas = sum(c is None for c in pilha[:-1])
            frente = len(pilha) - 1 - costas
            vao = min(FRENTE, (FUNDO - ALTA - COLUNAS - costas * COSTAS) // max(1, frente))
            for lugar, carta in enumerate(pilha):
                lista.append(NaMesa(monte, lugar, carta, x, y))
                y += COSTAS if carta is None else vao
        else:
            primeira = max(0, len(pilha) - 3)       # das outras não aparece nada
            for lugar in range(primeira, len(pilha)):
                desvio = LEQUE * (lugar - primeira) if monte == "descarte" else 0
                lista.append(NaMesa(monte, lugar, pilha[lugar], x + desvio, y))
    return lista


def achar(na_mesa: list[NaMesa], ponto) -> NaMesa | None:
    """A carta que a pessoa vê debaixo do ponteiro: a última desenhada, e não a primeira da lista."""
    for item in reversed(na_mesa):
        if item.contem(ponto):
            return item
    return None


def coberto(canto, item: NaMesa) -> int:
    """Quantos pixels de uma carta naquele canto ficam em cima deste item."""
    largura = LARGA - abs(canto[0] - item.x)
    altura = ALTA - abs(canto[1] - item.y)
    return largura * altura if largura > 0 and altura > 0 else 0


def mudancas(antes, depois) -> list[Passo]:
    """O que se mexe sozinho depois da jogada: as cartas compradas e a que abre na coluna."""
    velhos, novos, lista = montes(antes), montes(depois), []
    for lugar in range(len(velhos["descarte"]), len(novos["descarte"])):
        lista.append(Passo("chegar", "descarte", lugar, novos["descarte"][lugar]))
    for monte, pilha in novos.items():
        fim = len(pilha) - 1
        if 0 <= fim < len(velhos[monte]) and velhos[monte][fim] is None and pilha[fim] is not None:
            lista.append(Passo("virar", monte, fim, pilha[fim]))
    return lista


@dataclass
class NaMao:
    """As cartas que a pessoa segura: a que ela pegou e as que estavam em cima dela."""
    monte: str
    lugar: int
    cartas: tuple
    canto: tuple            # onde está a primeira
    folga: tuple            # do canto ao ponteiro: a carta não pula quando é pega
    inicio: tuple           # onde o botão desceu
    andou: bool = False


@dataclass(frozen=True)
class Voo:
    """Cartas soltas, a caminho do lugar que o motor confirmou, ou de volta para o que era delas."""
    monte: str
    lugar: int
    cartas: tuple
    canto: tuple
    comecou: float


class RoteiroPaciencia(Roteiro):
    duracao = 0.12

    def nova(self, semente: int) -> None:
        self.mao: NaMao | None = None
        self.voo: Voo | None = None
        self.agora = 0.0
        super().nova(semente)

    # ---------- os três gestos ----------
    def apertar(self, ponto) -> None:
        """O botão desceu. Aqui o clique adiantado vale: a mesa termina de se arrumar e ele joga."""
        self.apressar()
        item = achar(arrumar(self.cartas), ponto)
        if self.erro or item is None:
            return
        if item.monte == "monte":
            compra = next((j for j in self.opcoes() if j.tipo == "comprar"), None)
            if compra:
                self.jogar(compra)
        elif item.carta is not None and self._sai(item):
            self.mao = NaMao(item.monte, item.lugar, tuple(self.cartas[item.monte][item.lugar:]),
                             (item.x, item.y), (ponto[0] - item.x, ponto[1] - item.y), ponto)

    def arrastar(self, ponto) -> None:
        """O ponteiro andou. O motor não é chamado."""
        mao = self.mao
        if mao is None:
            return
        mao.canto = (ponto[0] - mao.folga[0], ponto[1] - mao.folga[1])
        if max(abs(ponto[0] - mao.inicio[0]), abs(ponto[1] - mao.inicio[1])) >= PARADO:
            mao.andou = True

    def soltar(self, ponto) -> None:
        """O botão subiu: agora, sim, há uma jogada, ou nenhuma."""
        self.arrastar(ponto)
        mao, destinos = self.mao, self.destinos()
        self.mao = None
        if mao is None:
            return
        destino = self._embaixo(mao.canto, destinos) if mao.andou else \
            next((d for d in destinos if d.startswith("fundacao-")), None)
        monte, lugar = mao.monte, mao.lugar
        if destino:
            lugar_novo = len(self.cartas[destino])
            self.jogar(destinos[destino])
            if self.erro:
                return
            monte, lugar = destino, lugar_novo
        self.voo = Voo(monte, lugar, mao.cartas, mao.canto, self.agora)

    def destinos(self) -> dict[str, object]:
        """Para onde vai a carta que está na mão: monte -> jogada. Quem diz é o motor."""
        if self.mao is None:
            return {}
        carta, ultima = self.mao.cartas[0], len(self.mao.cartas) == 1
        return {j.destino: j for j in self.opcoes()
                if j.tipo == "mover" and j.origem == self.mao.monte
                and (j.cartas[:1] == (carta,) or not j.cartas and ultima)}

    def desfazer(self) -> None:
        self.apressar()
        try:
            if self.motor.historico:
                self.motor.desfazer()
                self._mostrar(None, self.motor.visao(0))
        except Exception as erro:
            self._falhou(erro)

    # ---------- o que muda em relação ao 21 ----------
    def jogar(self, jogada) -> None:
        self.apressar()
        super().jogar(jogada)

    def opcoes(self) -> list:
        """Os movimentos são curtos, e ninguém espera por eles: as opções não somem."""
        if self.erro:
            return []
        try:
            return self.motor.jogadas_legais()
        except Exception as erro:
            self._falhou(erro)
            return []

    def frase(self) -> str:
        return super().frase() or "Sua vez"

    def apressar(self) -> None:
        self.voo = None
        super().apressar()

    def passar_o_tempo(self, agora: float) -> None:
        self.agora = agora
        if self.voo and agora - self.voo.comecou >= VOO:
            self.voo = None
        super().passar_o_tempo(agora)

    def escondidas(self) -> tuple[str, int] | None:
        """O monte e o lugar a partir do qual as cartas não estão na mesa: estão na mão ou no ar."""
        fora = self.mao or self.voo
        return (fora.monte, fora.lugar) if fora else None

    def _mostrar(self, antes, depois) -> None:
        self.antes, self.final, self.monte_fechado = antes, depois, "monte"
        self.cartas = {m: list(c) for m, c in montes(depois).items()}
        self.placar = dict(depois.placar)
        if antes is not None:
            self.fila.extend(mudancas(antes, depois))
        for passo in self.fila:             # a mesa volta um pouco: isto ainda não aconteceu
            if passo.tipo == "virar":
                self.cartas[passo.monte][passo.lugar] = None
            else:
                self.cartas["descarte"].pop()
                self.cartas["monte"].append(None)
        if not self.fila:
            self._chegou_ao_fim()

    def _sai(self, item: NaMesa) -> bool:
        """Da coluna sai qualquer carta aberta, com as de cima; dos outros montes, só a última."""
        return item.monte.startswith("coluna-") or item.lugar == len(self.cartas[item.monte]) - 1

    def _embaixo(self, canto, destinos) -> str | None:
        """O destino mais coberto pela carta solta. Só concorrem os que o motor aceita."""
        cobertos = {}
        for item in arrumar(self.cartas):
            if item.monte in destinos:
                cobertos[item.monte] = max(cobertos.get(item.monte, 0), coberto(canto, item))
        melhor = max(cobertos, key=cobertos.get, default=None)
        return melhor if melhor and cobertos[melhor] > 0 else None
