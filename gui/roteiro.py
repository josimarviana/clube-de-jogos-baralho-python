"""roteiro.py: o que a mesa mostra, e em que ordem. Não abre janela e não conhece o Pygame.

O motor faz a jogada inteira de uma vez. A mesa mostra uma carta por vez:
compara a visão de antes com a de depois e põe a diferença numa fila de passos.
"""
from __future__ import annotations

from collections import Counter, deque
from dataclasses import dataclass

MAO = "mão"
DURACAO = 0.45      # segundos de cada passo


@dataclass(frozen=True)
class Passo:
    """Uma carta que se mexe. Leva tudo o que a tela precisa para desenhá-la mais tarde."""
    tipo: str        # "chegar" (vem do monte fechado) ou "virar" (estava de costas)
    monte: str       # "banca", MAO...
    lugar: int       # a posição no monte
    carta: object    # a Carta, ou None se ela chega de costas


def montes(visao) -> dict[str, tuple]:
    """A mão e os montes da mesa, todos num dicionário só."""
    return {MAO: visao.mao, **visao.mesa} if visao is not None else {}


def fechado(cartas) -> bool:
    """Um monte de compra: só cartas de costas."""
    return all(c is None for c in cartas)


def passos(antes, depois) -> list[Passo]:
    """O que mudou de uma visão para a outra, na ordem em que as cartas estão nos montes.

    antes é None quando a mesa está vazia. Monte fechado não dá passo: dele as cartas saem.
    Monte que perdeu ou trocou cartas também não: a mesa o mostra pronto, no fim da fila."""
    velhos, lista = montes(antes), []
    for monte, novas in montes(depois).items():
        velhas = velhos.get(monte, ())
        if fechado(novas) or len(novas) < len(velhas):
            continue
        if any(v is not None and v != n for v, n in zip(velhas, novas)):
            continue
        for lugar, carta in enumerate(novas):
            if lugar >= len(velhas):
                lista.append(Passo("chegar", monte, lugar, carta))
            elif velhas[lugar] != carta:
                lista.append(Passo("virar", monte, lugar, carta))
    return lista


class Roteiro:
    """A partida que a pessoa está vendo. O motor pode estar adiante; a fila diz quanto falta.

    criar(semente) devolve um Motor do contrato. As horas chegam de fora, em segundos."""
    duracao = DURACAO

    def __init__(self, criar, semente: int) -> None:
        self.criar = criar
        self.fila: deque[Passo] = deque()
        self.passo: Passo | None = None     # o que está em movimento
        self.comecou = 0.0
        self.vitorias = Counter()
        self.nova(semente)

    # ---------- o que a pessoa pede ----------
    def nova(self, semente: int) -> None:
        self.semente = semente
        self.erro, self.contada = "", False
        self.motor, self.final = None, None
        self.cartas: dict[str, list] = {}
        self.placar: dict = {}
        self.fila.clear()
        self.passo = None
        try:
            self.motor = self.criar(semente)
            self._mostrar(None, self.motor.visao(0))
        except Exception as erro:           # o motor é do estudante: a janela não pode cair com ele
            self._falhou(erro)

    def jogar(self, jogada) -> None:
        """Faz a jogada no motor e enfileira o que mudou. Com a mesa em movimento, não faz nada."""
        if self.ocupada or self.erro:
            return
        antes = self.final
        try:
            self.motor.jogar(jogada)
            self._mostrar(antes, self.motor.visao(0))
        except Exception as erro:
            self._falhou(erro)

    def rever(self) -> None:
        """Mostra a última jogada outra vez. O motor não é chamado."""
        if not self.ocupada and not self.erro:
            self._mostrar(self.antes, self.final)

    def apressar(self) -> None:
        """Um clique no meio do movimento: a fila acaba já."""
        self.fila.clear()
        self._chegou_ao_fim()

    # ---------- o relógio ----------
    def passar_o_tempo(self, agora: float) -> None:
        """Chamada a cada quadro: termina o passo que venceu e começa o próximo da fila."""
        if self.passo is not None and agora - self.comecou >= self.duracao:
            self._pousar(self.passo)
            self.passo = None
            if not self.fila:
                self._chegou_ao_fim()
        if self.passo is None and self.fila:
            self.passo, self.comecou = self.fila.popleft(), agora
            if self.passo.tipo == "chegar" and self.monte_fechado:
                self.cartas[self.monte_fechado].pop()

    def andamento(self, agora: float) -> float:
        """Quanto do passo já foi: de 0 a 1."""
        return min(1.0, max(0.0, (agora - self.comecou) / self.duracao))

    # ---------- o que a tela pergunta ----------
    @property
    def ocupada(self) -> bool:
        return self.passo is not None or bool(self.fila)

    def opcoes(self) -> list:
        """As jogadas dos botões. Enquanto a mesa se mexe, nenhuma."""
        if self.ocupada or self.erro:
            return []
        try:
            return self.motor.jogadas_legais()
        except Exception as erro:
            self._falhou(erro)
            return []

    def frase(self) -> str:
        """O resultado só aparece quando a última carta pousa."""
        if self.erro:
            return self.erro
        if self.ocupada:
            return ""
        try:
            fim = self.motor.situacao()
        except Exception as erro:
            self._falhou(erro)
            return self.erro
        if not fim.terminou:
            return "Sua vez"
        if not fim.vencedores:
            return "Empate"
        return "Você venceu" if 0 in fim.vencedores else "A banca venceu"

    # ---------- por dentro ----------
    def _mostrar(self, antes, depois) -> None:
        self.antes, self.final = antes, depois
        self.fila.extend(passos(antes, depois))
        self.placar = dict(antes.placar) if antes is not None else {}
        self.cartas = {m: list(c) for m, c in montes(antes).items()}
        self.monte_fechado = next((m for m, c in depois.mesa.items() if c and fechado(c)), None)
        if self.monte_fechado:
            chegam = sum(p.tipo == "chegar" for p in self.fila)
            self.cartas[self.monte_fechado] = [None] * (len(depois.mesa[self.monte_fechado]) + chegam)
        if not self.fila:
            self._chegou_ao_fim()

    def _pousar(self, passo: Passo) -> None:
        cartas = self.cartas.setdefault(passo.monte, [])
        if passo.tipo == "virar":
            cartas[passo.lugar] = passo.carta
        else:
            cartas.append(passo.carta)

    def _chegou_ao_fim(self) -> None:
        self.passo = None
        if self.erro or self.final is None:
            return
        self.cartas = {m: list(c) for m, c in montes(self.final).items()}
        self.placar = dict(self.final.placar)
        try:
            fim = self.motor.situacao()
        except Exception as erro:
            self._falhou(erro)
            return
        if fim.terminou and not self.contada:
            self.contada = True
            self.vitorias["empate" if not fim.vencedores else "você" if 0 in fim.vencedores else "banca"] += 1

    def _falhou(self, erro: Exception) -> None:
        self.fila.clear()
        self.passo = None
        texto = str(erro).replace(": escreva aqui", "")
        if isinstance(erro, NotImplementedError):
            self.erro = f"Falta escrever uma parte do motor ({texto or 'sem aula'})"
        else:
            self.erro = f"O motor parou: {type(erro).__name__}: {texto}"
