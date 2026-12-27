"""captura.py: a mesa da Escopa. Não abre janela e não conhece o Pygame.

Uma jogada pode precisar de vários cliques: a carta da mão e as que ela leva. Enquanto a pessoa
escolhe, a jogada está pela metade, e o motor não sabe dela. A mesa também não sabe somar 15:
ela só procura, entre as jogadas legais, as que contêm as cartas escolhidas.
"""
from __future__ import annotations

from dataclasses import dataclass, replace

from arrasto import LARGA, NaMesa
from rodada import EU, LARGURA_DA_MAO, MARGEM, RoteiroRodada, arrumar_mao

NOMES = ("Você", "Carla")
TEMPOS = {"jogar": 0.5, "levar": 0.8, "fechar": 1.6, "dar": 0.6}

MONTE = (40, 546)
PILHA = ((670, 546), (670, 36))         # o que cada um já levou
LEQUE = ((0, 0), (384, 44))             # de onde saem as cartas de costas da Carla
FILAS = ((250,), (178, 326))            # a altura das cartas da mesa, em uma fila ou em duas
CABEM = 7                               # lado a lado, sem se cobrir


@dataclass(frozen=True)
class Cena:
    """Tudo o que está na mesa num momento, visto da sua cadeira."""
    mao: tuple
    outros: tuple               # quantas cartas tem cada um; a sua posição fica em zero
    mesa: tuple
    monte: int
    pilhas: tuple               # quantas cada um já levou
    escopas: tuple
    placar: tuple
    rodada: int


@dataclass(frozen=True)
class Lance:
    tipo: str                   # "jogar", "levar", "fechar" (a rodada) ou "dar"
    quem: int | None
    cartas: tuple               # a que foi jogada, ou as que foram levadas
    depois: Cena
    escopa: bool = False
    pontos: tuple = ()          # no "fechar", quanto cada um fez na rodada


def cena(visao) -> Cena:
    gente = range(len(NOMES))
    return Cena(tuple(visao.mao), tuple(visao.cartas_dos_outros.get(j, 0) for j in gente), tuple(visao.mesa["mesa"]),
                len(visao.mesa["monte"]), tuple(len(visao.mesa[f"capturadas-{j}"]) for j in gente),
                tuple(visao.extras["escopas"]), tuple(visao.placar[j] for j in gente), visao.extras["rodada"])


def lances(antes: Cena, jogada, depois: Cena) -> list[Lance]:
    """O que se vê de uma jogada. A última da rodada faz o motor contar os pontos, embaralhar
    e dar as cartas na mesma chamada: a visão que ele devolve já é da rodada seguinte."""
    quem, (carta, *levadas) = jogada.jogador, jogada.cartas
    agora = sem_a_carta(antes, quem, carta)
    agora = replace(agora, mesa=(*antes.mesa, carta))
    lista = [Lance("jogar", quem, (carta,), agora)]
    mesma = depois.rodada == antes.rodada
    if levadas:
        agora = replace(agora, mesa=tuple(c for c in agora.mesa if c not in jogada.cartas),
                        pilhas=somar(agora.pilhas, quem, len(jogada.cartas)),
                        escopas=depois.escopas if mesma else antes.escopas)
        lista.append(Lance("levar", quem, jogada.cartas, agora, agora.escopas != antes.escopas))
    if not mesma or depois.placar != antes.placar:
        fim = depois if mesma else replace(agora, mesa=(), pilhas=(0,) * len(NOMES), escopas=depois.escopas,
                                           monte=agora.monte + len(agora.mesa) + sum(agora.pilhas), placar=depois.placar,
                                           rodada=depois.rodada)
        lista.append(Lance("fechar", None, agora.mesa, fim,
                           pontos=tuple(b - a for a, b in zip(antes.placar, depois.placar))))
    if len(depois.mao) > len(agora.mao):
        lista.append(Lance("dar", None, (), depois))
    return lista


def sem_a_carta(c: Cena, quem: int, carta) -> Cena:
    if quem == EU:
        return replace(c, mao=tuple(x for x in c.mao if x != carta))
    return replace(c, outros=somar(c.outros, quem, -1))


def somar(quantas: tuple, quem: int, mais: int) -> tuple:
    return tuple(n + mais * (j == quem) for j, n in enumerate(quantas))


# ---------- onde fica cada coisa ----------

def arrumar_mesa(cartas) -> list[NaMesa]:
    """As cartas da mesa no centro, em uma ou duas filas. Se não cabem lado a lado, elas se cobrem."""
    ys = FILAS[len(cartas) > CABEM]
    na_fila = -(-len(cartas) // len(ys))
    itens = []
    for f, y in enumerate(ys):
        fila = cartas[f * na_fila:(f + 1) * na_fila]
        vao = min(LARGA + 8, (LARGURA_DA_MAO - LARGA) // max(1, len(fila) - 1))
        x = MARGEM + (LARGURA_DA_MAO - LARGA - vao * (len(fila) - 1)) // 2
        itens += [NaMesa("mesa", f * na_fila + i, c, x + i * vao, y) for i, c in enumerate(fila)]
    return itens


def trajeto(c: Cena, lance: Lance) -> list[tuple]:
    """(carta, de onde, para onde) de tudo o que está no ar. As cartas que ficam na mesa
    também andam: elas abrem espaço para a que chega e fecham o de quem saiu."""
    fim, lugar = lance.depois, {i.carta: (i.x, i.y) for i in arrumar_mesa(c.mesa)}
    novo = {i.carta: (i.x, i.y) for i in arrumar_mesa(fim.mesa)}
    if lance.tipo == "jogar":
        carta = lance.cartas[0]
        de = LEQUE[lance.quem] if lance.quem != EU else na_mao(c.mao, carta)
        return [*((x, lugar[x], novo[x]) for x in c.mesa), (carta, de, novo[carta])]
    if lance.tipo == "levar":
        return [(x, lugar[x], novo.get(x, PILHA[lance.quem])) for x in c.mesa]
    if lance.tipo == "fechar":
        # no fim da partida, a visão mostra em que pilha as cartas entraram; nas outras rodadas, não
        dono = next((j for j, n in enumerate(fim.pilhas) if n > c.pilhas[j]), None)
        return [(x, lugar[x], novo.get(x, MONTE if dono is None else PILHA[dono])) for x in c.mesa]
    voo = [(x, MONTE, na_mao(fim.mao, x)) for x in fim.mao]
    voo += [(None, MONTE, LEQUE[j]) for j, n in enumerate(fim.outros) for _ in range(n)]
    return voo + [(x, MONTE, novo[x]) for x in fim.mesa if x not in lugar]


def na_mao(mao, carta) -> tuple:
    return next((i.x, i.y) for i in arrumar_mao(mao) if i.carta == carta)


def parada(c: Cena, lance: Lance) -> Cena:
    """A cena sem o que está no ar."""
    if lance.tipo == "jogar":
        return replace(sem_a_carta(c, lance.quem, lance.cartas[0]), mesa=())
    if lance.tipo == "dar":
        return replace(c, monte=lance.depois.monte)
    return replace(c, mesa=())


# ---------- quem está do outro lado ----------

class Colega:
    """Um Jogador do contrato. Fica com a jogada que rende mais agora, e não pensa na resposta."""

    def __init__(self, rng) -> None:
        self.rng = rng

    def escolher(self, visao, jogadas):
        def rende(j):
            if len(j.cartas) == 1:
                return (0, 0, 0, 0)
            ouros = [c for c in j.cartas if c.naipe.value == "♦"]
            return (len(j.cartas) - 1 == len(visao.mesa["mesa"]), any(c.valor == "7" for c in ouros),
                    len(ouros), len(j.cartas))
        melhor = max(map(rende, jogadas))
        return self.rng.choice([j for j in jogadas if rende(j) == melhor])


class RoteiroEscopa(RoteiroRodada):
    nomes, tempos, tipo_de_colega = NOMES, TEMPOS, Colega
    vazia = Cena((), (0, 0), (), 0, (0, 0), (0, 0), (0, 0), 0)
    cena_de, lances_de = staticmethod(cena), staticmethod(lances)

    def nova(self, semente: int) -> None:
        self.escolhidas: tuple = ()             # a jogada pela metade: só a mesa sabe dela
        self.pontos = self.pontos_no_fim = ()   # os da última rodada que fechou
        super().nova(semente)

    # ---------- a jogada pela metade ----------
    def possiveis(self) -> list:
        """As jogadas legais que contêm todas as cartas escolhidas."""
        return [j for j in self.opcoes() if set(self.escolhidas) <= set(j.cartas)]

    def cabem(self) -> set:
        """As cartas que ainda podem entrar na escolha. Sem escolha, nenhuma: a mesa não dá dica."""
        if not self.escolhidas:
            return set()
        return {c for j in self.possiveis() for c in j.cartas} - set(self.escolhidas)

    def pronta(self):
        """A jogada feita só das cartas escolhidas, se ela existe."""
        return next((j for j in self.possiveis() if len(j.cartas) == len(self.escolhidas)), None)

    def escolher(self, carta) -> None:
        """Um clique numa carta, da mão ou da mesa."""
        if self.ocupada or self.erro:
            return
        if self.escolhidas == (carta,) and self.pronta():
            self.jogar(self.pronta())           # a mesma carta da mão, outra vez: deixar na mesa
        elif carta in self.escolhidas:
            self.escolhidas = tuple(c for c in self.escolhidas if c != carta)
        elif carta in self.cabem():
            self.escolhidas += (carta,)
            if self.pronta() and len(self.possiveis()) == 1:
                self.jogar(self.pronta())       # não falta nada, e nada mais cabe
        else:                                   # não combina com as outras: começa de novo por ela
            self.escolhidas = (carta,)
            if not self.possiveis():
                self.escolhidas = ()

    def jogar(self, jogada) -> None:
        if not self.ocupada:
            self.escolhidas = ()
        super().jogar(jogada)

    # ---------- por dentro ----------
    def _fazer(self, jogada) -> None:
        novos = len(self.rodada)
        super()._fazer(jogada)
        for lance in self.rodada[novos:]:
            if lance.tipo == "fechar":
                self.pontos_no_fim = lance.pontos

    def _pousar(self, lance) -> None:
        if lance.tipo == "fechar":
            self.pontos = lance.pontos
        super()._pousar(lance)

    def _chegou_ao_fim(self) -> None:
        super()._chegou_ao_fim()
        self.pontos = self.pontos_no_fim

    def _narrar(self, lance) -> str:
        if lance.tipo in ("fechar", "dar"):
            return {"fechar": "Fim da rodada", "dar": "Cartas novas"}[lance.tipo]
        if lance.escopa:
            return "Escopa!"
        if lance.quem == EU:
            return {"jogar": "Você joga", "levar": "Você leva"}[lance.tipo]
        return f"{NOMES[lance.quem]} {({'jogar': 'joga', 'levar': 'leva'})[lance.tipo]}"

    def _resultado(self, fim) -> str:
        return "Você venceu" if EU in fim.vencedores else f"{NOMES[fim.vencedores[0]]} venceu"

    def _contar(self, fim) -> None:
        self.vitorias["você" if EU in fim.vencedores else "carla"] += 1
