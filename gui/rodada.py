"""rodada.py: a mesa com outras pessoas. Não abre janela e não conhece o Pygame.

Entre um clique seu e o próximo, os outros três jogam. Cada jogada vira um ou mais passos,
e cada passo leva a mesa como ela fica depois dele. A tela só conhece a sua visão.
"""
from __future__ import annotations

import random
from collections import Counter
from dataclasses import dataclass, replace

from arrasto import ALTA, LARGA, NaMesa
from roteiro import Roteiro

EU = 0
NOMES = ("Você", "Ana", "Bruno", "Carla")
TEMPOS = {"jogar": 0.5, "comprar": 0.15, "passar": 0.6, "recolher": 0.7}
SEM_FIM = 2000                  # tantas jogadas dos outros, sem voltar a você: há um erro no motor

MONTE, FORA = (60, 330), (670, 330)
VAZA = ((365, 326), (252, 238), (365, 150), (478, 238))         # a carta de cada um, no centro
LEQUE = ((0, 0), (24, 200), (350, 44), (650, 200))              # as cartas de costas de cada um
MAO_Y, MARGEM, LARGURA_DA_MAO = 546, 30, 770
ERGUIDA = 14                    # quanto sobe a carta que se pode jogar
ORDEM = "2 3 4 5 6 7 8 9 10 J Q K A".split()


@dataclass(frozen=True)
class Cena:
    """Tudo o que está na mesa num momento, visto da sua cadeira."""
    mao: tuple                  # as suas cartas
    outros: tuple               # quantas tem cada um; a sua posição fica em zero
    vaza: tuple                 # (quem, carta), na ordem em que caíram
    monte: int
    fora: int


@dataclass(frozen=True)
class Lance:
    """Um movimento na mesa, com a cena que ele deixa."""
    tipo: str                   # "jogar", "comprar", "passar" ou "recolher"
    quem: int | None            # no "recolher", ninguém: a visão não diz quem levou
    carta: object               # None se você não pode vê-la
    depois: Cena


def cena(visao) -> Cena:
    outros = tuple(visao.cartas_dos_outros.get(j, 0) for j in range(len(NOMES)))
    return Cena(tuple(visao.mao), outros, tuple(zip(visao.extras["vaza_de"], visao.mesa["vaza"])),
                len(visao.mesa["monte"]), len(visao.mesa["fora"]))


def lances(antes: Cena, jogada, depois: Cena) -> list[Lance]:
    """O que se vê de uma jogada. A última carta da vaza não está em cena nenhuma do motor:
    quando ele responde, já recolheu. Quem sabe dela é a jogada."""
    quem = jogada.jogador
    if jogada.tipo == "comprar":
        nova = Counter(depois.mao) - Counter(antes.mao)     # vazia, se quem comprou foi outro
        return [Lance("comprar", quem, next(iter(nova), None), depois)]
    meio = antes
    if jogada.tipo == "jogar":
        carta = jogada.cartas[0]
        meio = sem_a_carta(antes, quem, carta)
        meio = replace(meio, vaza=(*meio.vaza, (quem, carta)))
        lista = [Lance("jogar", quem, carta, meio)]
    else:
        lista = [Lance("passar", quem, None, meio)]
    if len(depois.vaza) < len(meio.vaza):
        lista.append(Lance("recolher", None, None, depois))
    return lista


def sem_a_carta(c: Cena, quem: int, carta) -> Cena:
    if quem == EU:
        lugar = c.mao.index(carta)
        return replace(c, mao=c.mao[:lugar] + c.mao[lugar + 1:])
    return replace(c, outros=tuple(n - (j == quem) for j, n in enumerate(c.outros)))


# ---------- onde fica cada coisa ----------

def arrumar_mao(mao, legais=()) -> list[NaMesa]:
    """As suas cartas, por naipe e valor, na ordem do desenho. O motor não sabe desta ordem."""
    cartas = sorted(mao, key=lambda c: ("♣♥♠♦".index(c.naipe.value), ORDEM.index(c.valor)))
    vao = min(LARGA + 8, (LARGURA_DA_MAO - LARGA) // max(1, len(cartas) - 1))
    x = MARGEM + (LARGURA_DA_MAO - LARGA - vao * (len(cartas) - 1)) // 2 if cartas else MARGEM
    return [NaMesa("mão", i, c, x + i * vao, MAO_Y - ERGUIDA * (c in legais)) for i, c in enumerate(cartas)]


def onde(quem: int, carta, c: Cena) -> tuple:
    """O lugar de uma carta na mão de alguém: a sua carta, ou o leque dos outros."""
    if quem != EU:
        return LEQUE[quem]
    return next((i.x, i.y) for i in arrumar_mao(c.mao) if i.carta == carta)


def trajeto(c: Cena, lance: Lance) -> list[tuple]:
    """(carta, de onde, para onde) de tudo o que está no ar neste lance."""
    if lance.tipo == "jogar":
        return [(lance.carta, onde(lance.quem, lance.carta, c), VAZA[lance.quem])]
    if lance.tipo == "comprar":
        return [(lance.carta, MONTE, onde(lance.quem, lance.carta, lance.depois))]
    if lance.tipo == "recolher":
        return [(carta, VAZA[quem], FORA) for quem, carta in c.vaza]
    return []


def parada(c: Cena, lance: Lance) -> Cena:
    """A cena sem o que está no ar: nenhuma carta aparece em dois lugares."""
    if lance.tipo == "jogar":
        return sem_a_carta(c, lance.quem, lance.carta)
    if lance.tipo == "comprar":
        return replace(c, monte=c.monte - 1)
    return replace(c, vaza=()) if lance.tipo == "recolher" else c


# ---------- quem está do outro lado ----------

class Colega:
    """Um Jogador do contrato: recebe a visão dele e as jogadas legais, nunca o motor.

    Ao sair, escolhe o naipe de que tem mais cartas, como ensina o Como jogar. No resto, sorteia."""

    def __init__(self, rng: random.Random) -> None:
        self.rng = rng

    def escolher(self, visao, jogadas):
        naipes = Counter(j.cartas[0].naipe for j in jogadas if j.cartas)
        if naipes:
            mais = max(naipes.values())
            jogadas = [j for j in jogadas if naipes[j.cartas[0].naipe] == mais]
        return self.rng.choice(jogadas)


class RoteiroRodada(Roteiro):
    """O motor joga a rodada inteira de uma vez; a mesa a conta lance por lance.

    O que é do Burro está nestas linhas e no _narrar, no _resultado e no _contar: outro jogo troca só isso."""
    nomes, tempos, tipo_de_colega = NOMES, TEMPOS, Colega
    vazia = Cena((), (0,) * len(NOMES), (), 0, 0)
    cena_de, lances_de = staticmethod(cena), staticmethod(lances)

    def nova(self, semente: int) -> None:
        self.cena = self.inicio = self.vazia
        self.rodada: list[Lance] = []
        super().nova(semente)

    def _mostrar(self, antes, depois) -> None:
        """Só no começo da partida: daí em diante, quem enche a fila é o jogar."""
        self.final, self.placar = depois, dict(depois.placar)
        self.cena = self.inicio = self.cena_de(depois)
        self.colegas = {j: self.tipo_de_colega(random.Random(f"{self.semente}/{j}")) for j in range(1, len(self.nomes))}
        self._os_outros()
        self.fila.extend(self.rodada)

    # ---------- o que a pessoa pede ----------
    def jogar(self, jogada) -> None:
        if self.ocupada or self.erro:
            return
        self.inicio, self.rodada = self.cena, []
        try:
            self._fazer(jogada)
            self._os_outros()
        except Exception as erro:
            self._falhou(erro)
            return
        self.fila.extend(self.rodada)

    def rever(self) -> None:
        """Mostra outra vez tudo desde a sua última jogada. O motor não é chamado."""
        if not self.ocupada and not self.erro and self.rodada:
            self.cena = self.inicio
            self.fila.extend(self.rodada)

    def clicada(self, item):
        """A jogada da carta clicada, ou None."""
        return next((j for j in self.opcoes() if j.cartas[:1] == (item.carta,)), None) if item else None

    @property
    def so_comprando(self) -> bool:
        """No ar há só uma compra sua. Ela não esconde nada, e o clique adiantado pode valer."""
        return self.ocupada and all((p.tipo, p.quem) == ("comprar", EU) for p in (self.passo, *self.fila) if p)

    # ---------- o que a tela pergunta ----------
    @property
    def duracao(self) -> float:
        return self.tempos[self.passo.tipo]

    def frase(self) -> str:
        if self.erro:
            return self.erro
        if self.ocupada:
            return self._narrar(self.passo) if self.passo else ""
        try:
            fim = self.situacao()
        except Exception as erro:
            self._falhou(erro)
            return self.erro
        return self._resultado(fim) if fim.terminou else "Sua vez"

    def vaza_de(self) -> str:
        """O naipe que está valendo na cena mostrada: o da primeira carta."""
        return self.cena.vaza[0][1].naipe.value if self.cena.vaza else ""

    def situacao(self):
        return self.motor.situacao()

    # ---------- por dentro ----------
    def _fazer(self, jogada) -> None:
        self.motor.jogar(jogada)
        depois = self.motor.visao(EU)
        self.rodada += self.lances_de(self.cena_de(self.final), jogada, self.cena_de(depois))
        self.final = depois

    def _os_outros(self) -> None:
        """Os colegas jogam até a vez voltar, ou até o fim. Uma foto por jogada, e não por rodada."""
        for _ in range(SEM_FIM):
            vez = self.motor.vez()
            if self.situacao().terminou or vez == EU:
                return
            self._fazer(self.colegas[vez].escolher(self.motor.visao(vez), self.motor.jogadas_legais()))
        raise RuntimeError("a vez não volta para você")

    def _narrar(self, lance: Lance) -> str:
        if lance.tipo == "recolher":
            return "Fim da vaza"
        if lance.quem == EU:
            return {"jogar": "Você joga", "comprar": "Você compra", "passar": "Você passa"}[lance.tipo]
        return f"{NOMES[lance.quem]} {({'jogar': 'joga', 'comprar': 'compra', 'passar': 'passa'})[lance.tipo]}"

    def _resultado(self, fim) -> str:
        if not fim.vencedores:
            return "Ninguém é o burro"
        ficou = [NOMES[j] for j in range(len(NOMES)) if j not in fim.vencedores]
        return "Você é o burro" if EU not in fim.vencedores else f"Burro: {', '.join(ficou)}"

    def _contar(self, fim) -> None:
        self.vitorias["burro"] += bool(fim.vencedores) and EU not in fim.vencedores

    def _pousar(self, lance: Lance) -> None:
        self.cena = lance.depois

    def _chegou_ao_fim(self) -> None:
        self.passo = None
        if self.erro or self.final is None:
            return
        self.cena = self.cena_de(self.final)
        self.placar = dict(self.final.placar)
        fim = self.situacao()
        if fim.terminou and not self.contada:
            self.contada = True
            self.vitorias["partidas"] += 1
            self._contar(fim)
