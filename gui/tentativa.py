"""tentativa.py: a mesa do Buraco. Não abre janela e não conhece o Pygame.

As jogadas legais que o motor lista não são todas: jogos novos, ele só lista os de três cartas.
Por isso a mesa não procura a sua jogada na lista. Ela monta a jogada com as cartas que você
escolheu e pergunta ao motor: vale? Se não vale, mostra o motivo, com as palavras do motor.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, replace

from arrasto import ALTA, LARGA
from arrumacao import Posta, RoteiroMao, colunas
from contrato import VALORES, Jogada
from rodada import EU, LARGURA_DA_MAO, MAO_Y, MARGEM

NOMES = ("Você", "Bruno", "Carla", "Professor")         # você está no lugar da Ana
TEMPOS = {"comprar": 0.4, "baixar": 0.6, "acrescentar": 0.5, "descartar": 0.4, "bater": 0.6,
          "morto": 0.9, "virar": 0.7, "fechar": 2.5, "dar": 0.6}

PEQUENA, BAIXA = 60, 84                 # as cartas dos jogos, do monte e do lixo
MINI = 26                               # as de costas dos outros
MONTE, MORTOS = (16, 74), ((86, 74), (92, 80))
LIXO, FIM_DO_LIXO = (16, 204), 510      # o lixo desce em escada, com tudo à vista
LEQUE = ((0, 0), (170, 12), (390, 12), (610, 12))
JOGOS_X, JOGOS_L = 170, 650
FILAS = ((316, 408), (84, 176))         # nossos embaixo, deles em cima; duas filas para cada dupla
VAO, VAO_MINIMO, ENTRE = 22, 5, 12


@dataclass(frozen=True)
class Cena:
    """Tudo o que está na mesa num momento, visto da sua cadeira."""
    mao: tuple
    outros: tuple               # quantas cartas tem cada um; a sua posição fica em zero
    monte: int
    lixo: tuple
    mortos: int
    jogos: tuple                # os da sua dupla e os da outra
    pegou: tuple
    placar: tuple
    rodada: int
    fase: str


@dataclass(frozen=True)
class Lance:
    tipo: str                   # os das jogadas, e "morto", "virar" (o monte), "fechar" (a rodada) e "dar"
    quem: int | None
    cartas: tuple               # None no lugar da que você não pode ver
    depois: Cena
    origem: str = ""
    da_mao: tuple = ()          # as que saíram da mão de quem jogou
    pontos: tuple = ()          # no "fechar", quanto cada dupla fez


def cena(visao) -> Cena:
    mesa = visao.mesa
    jogos = tuple(tuple(mesa[f"jogo-{d}-{k}"] for k in range(sum(m.startswith(f"jogo-{d}-") for m in mesa)))
                  for d in (0, 1))
    return Cena(tuple(visao.mao), tuple(visao.cartas_dos_outros.get(j, 0) for j in range(len(NOMES))),
                len(mesa["monte"]), tuple(mesa["lixo"]), sum(m.startswith("morto-") for m in mesa), jogos,
                tuple(visao.extras["pegou_morto"]), (visao.placar[0], visao.placar[1]),
                visao.extras["rodada"], visao.extras["fase"])


# ---------- o que se vê de uma jogada ----------

def lances(antes: Cena, jogada, depois: Cena) -> list[Lance]:
    """Uma jogada pode acabar com a mão, com o monte ou com a rodada, e o motor faz tudo na mesma
    chamada. A mesa refaz o caminho, com uma cena para cada parada."""
    quem, tipo, cartas = jogada.jogador, jogada.tipo, tuple(jogada.cartas)
    if tipo == "comprar" and jogada.origem == "monte":
        nova = next((Counter(depois.mao) - Counter(antes.mao)).elements(), None)
        agora = depois
        lista = [Lance(tipo, quem, (nova,), agora, "monte")]
    elif tipo == "comprar":
        agora = replace(tirar(antes, quem, cartas), lixo=())        # o resto do lixo chega com a cena final
        if jogada.destino or cartas:
            agora = na_mesa(agora, quem % 2, (antes.lixo[-1], *cartas), jogada.destino)
        lista = [Lance(tipo, quem, antes.lixo, agora, "lixo", cartas)]
    elif tipo in ("baixar", "acrescentar"):
        agora = na_mesa(tirar(antes, quem, cartas), quem % 2, cartas, jogada.destino)
        lista = [Lance(tipo, quem, cartas, agora, da_mao=cartas)]
    else:
        agora = tirar(antes, quem, cartas)
        agora = replace(agora, lixo=(*antes.lixo, *cartas))
        lista = [Lance(tipo, quem, cartas, agora, da_mao=cartas)]

    mesma = depois.rodada == antes.rodada
    if mesma and depois.pegou != antes.pegou:
        novas = depois.mao if quem == EU else (None,) * depois.outros[quem]
        agora = replace(por(agora, quem, novas), mortos=agora.mortos - 1, pegou=depois.pegou)
        lista.append(Lance("morto", quem, novas, agora))
    if mesma and depois.mortos < agora.mortos:
        lista.append(Lance("virar", None, (), depois))
    if not mesma or depois.placar != antes.placar:
        lista.append(Lance("fechar", None, (), replace(agora, placar=depois.placar),
                           pontos=tuple(b - a for a, b in zip(antes.placar, depois.placar))))
    if not mesma:
        lista.append(Lance("dar", None, depois.mao, depois))
    lista[-1] = replace(lista[-1], depois=depois)
    return lista


def tirar(c: Cena, quem: int, cartas: tuple) -> Cena:
    if quem == EU:
        return replace(c, mao=tuple((Counter(c.mao) - Counter(cartas)).elements()))
    return replace(c, outros=tuple(n - len(cartas) * (j == quem) for j, n in enumerate(c.outros)))


def por(c: Cena, quem: int, cartas: tuple) -> Cena:
    if quem == EU:
        return replace(c, mao=(*c.mao, *cartas))
    return replace(c, outros=tuple(n + len(cartas) * (j == quem) for j, n in enumerate(c.outros)))


def na_mesa(c: Cena, dupla: int, cartas: tuple, destino: str) -> Cena:
    """Num jogo que já existe ("jogo-0-2"), ou num novo."""
    jogos = list(c.jogos[dupla])
    if destino:
        k = int(destino.rpartition("-")[2])
        jogos[k] = (*jogos[k], *cartas)
    else:
        jogos.append(cartas)
    return replace(c, jogos=tuple(tuple(jogos) if d == dupla else j for d, j in enumerate(c.jogos)))


# ---------- a ordem do desenho ----------

def em_ordem(jogo) -> tuple:
    """Da menor para a maior, com o curinga no buraco que ele tapa. O motor guarda na ordem em que
    as cartas chegaram, e tanto faz para ele. Isto não decide se o jogo vale: só onde cada carta fica."""
    soltos = [c for c in jogo if curinga(c)]
    fixas = [c for c in jogo if not curinga(c)]
    if len(fixas) > 1 and len({c.valor for c in fixas}) == 1:
        return (*sorted(fixas, key=str), *soltos)
    for fora in (None, *(c for c in soltos if c.valor == "2")):     # primeiro, todo 2 é só um 2
        naturais = [c for c in jogo if c.valor != "*"]
        livres = [c for c in jogo if c.valor == "*"]
        if fora:
            naturais.remove(fora)
            livres.append(fora)
        for as_vale in (1, 14):
            lugar = {as_vale if c.valor == "A" else VALORES.index(c.valor) + 1: c for c in naturais}
            if not lugar:
                continue
            buracos = [n for n in range(min(lugar), max(lugar)) if n not in lugar]
            if len(lugar) == len(naturais) and len({c.naipe for c in naturais}) == 1 and len(buracos) <= len(livres):
                lugar.update(zip(buracos, livres))
                sobram = livres[len(buracos):]
                fila = [lugar[n] for n in sorted(lugar)]
                return (*fila, *sobram) if max(lugar) < 14 else (*sobram, *fila)
    return tuple(jogo)


# ---------- onde fica cada coisa ----------

@dataclass(frozen=True)
class Baixada:
    """Uma carta de um jogo da mesa."""
    dupla: int
    jogo: int
    carta: object
    x: int
    y: int

    def contem(self, ponto) -> bool:
        return self.x <= ponto[0] < self.x + PEQUENA and self.y <= ponto[1] < self.y + BAIXA


def arrumar_jogos(jogos, dupla: int) -> list[Baixada]:
    """Os jogos crescem a partida inteira, e o lugar deles não. O vão entre as cartas é o maior
    que ainda deixa todos os jogos da dupla em duas filas."""
    for vao in range(VAO, VAO_MINIMO - 1, -1):
        itens, fila, x = [], 0, JOGOS_X
        for k, jogo in enumerate(jogos):
            largura = PEQUENA + vao * (len(jogo) - 1)
            if x > JOGOS_X and x + largura > JOGOS_X + JOGOS_L:
                fila, x = fila + 1, JOGOS_X
            y = FILAS[dupla][min(fila, 1)]
            itens += [Baixada(dupla, k, carta, x + i * vao, y) for i, carta in enumerate(em_ordem(jogo))]
            x += largura + ENTRE
        if fila < 2:
            break
    return itens


def arrumar_lixo(cartas) -> list[tuple]:
    """(carta, x, y): a de cima é a última, e a única inteira."""
    vao = min(24, (FIM_DO_LIXO - BAIXA - LIXO[1]) // max(1, len(cartas) - 1))
    return [(carta, LIXO[0], LIXO[1] + i * vao) for i, carta in enumerate(cartas)]


def parada(c: Cena, lance: Lance) -> Cena:
    """A cena sem o que está no ar. Quando um jogo muda, todos os da mesa andam: eles abrem lugar."""
    if lance.tipo == "comprar" and lance.origem == "monte":
        return replace(c, monte=c.monte - 1)
    if lance.tipo in ("comprar", "baixar", "acrescentar"):
        return replace(tirar(c, lance.quem, lance.da_mao), jogos=((), ()), lixo=() if lance.origem else c.lixo)
    if lance.tipo in ("descartar", "bater"):
        return tirar(c, lance.quem, lance.da_mao)
    if lance.tipo == "morto":
        return replace(c, mortos=c.mortos - 1)
    if lance.tipo == "dar":
        return replace(lance.depois, mao=(), outros=(0,) * len(NOMES))
    return replace(c, mortos=lance.depois.mortos) if lance.tipo == "virar" else c


# ---------- quem está do outro lado ----------

def curinga(carta) -> bool:
    return carta.valor in ("2", "*")


def vizinhas(a, b) -> bool:
    if a == b or a.naipe is None or b.naipe is None:
        return False
    return a.valor == b.valor or a.naipe == b.naipe and abs(VALORES.index(a.valor) - VALORES.index(b.valor)) <= 2


class Colega:
    """Um Jogador do contrato. Baixa o que pode, guarda os curingas e solta a carta que menos combina.

    Não pensa no que os adversários juntam, e só pega o lixo quando a lista de jogadas legais o oferece."""

    def __init__(self, rng) -> None:
        self.rng = rng

    def escolher(self, visao, jogadas):
        por_tipo = {t: [j for j in jogadas if j.tipo == t] for t in ("bater", "comprar", "acrescentar", "baixar", "descartar")}
        if por_tipo["bater"]:
            return por_tipo["bater"][0]
        if por_tipo["comprar"]:
            return self._comprar(visao, por_tipo["comprar"])
        for tipo in ("acrescentar", "baixar"):
            limpas = [j for j in por_tipo[tipo] if not any(map(curinga, j.cartas))]
            if limpas:
                return self.rng.choice(limpas)
        sujas = [j for j in por_tipo["acrescentar"] if self._pode_sujar(visao, j)]
        if sujas:
            return max(sujas, key=lambda j: len(visao.mesa[j.destino]))
        notas = {j: 100 * curinga(j.cartas[0]) + sum(vizinhas(j.cartas[0], c) for c in visao.mao) for j in por_tipo["descartar"]}
        if not notas:
            return jogadas[0]
        pior = min(notas.values())
        return self.rng.choice([j for j, n in notas.items() if n == pior])

    def _comprar(self, visao, jogadas):
        """Do lixo, se a de cima entra num jogo sem gastar curinga; no lixo aberto, se ele é grande."""
        do_lixo = [j for j in jogadas if j.origem == "lixo" and not any(map(curinga, j.cartas))]
        if do_lixo and (do_lixo[0].cartas or do_lixo[0].destino or len(visao.mesa["lixo"]) > 4):
            return max(do_lixo, key=lambda j: bool(j.destino))
        return next(j for j in jogadas if j.origem == "monte")

    @staticmethod
    def _pode_sujar(visao, jogada) -> bool:
        """O curinga só entra num jogo se a dupla já tem outro, de sete ou mais, sem nenhum."""
        lado = jogada.destino.rpartition("-")[0]
        return any(len(cartas) >= 7 and not any(map(curinga, cartas)) for monte, cartas in visao.mesa.items()
                   if monte.startswith(lado) and monte != jogada.destino)


class RoteiroBuraco(RoteiroMao):
    nomes, tempos, tipo_de_colega = NOMES, TEMPOS, Colega
    vazia = Cena((), (0,) * len(NOMES), 0, (), 0, ((), ()), (False, False), (0, 0), 0, "")
    cena_de, lances_de, parada = staticmethod(cena), staticmethod(lances), staticmethod(parada)

    def nova(self, semente: int) -> None:
        self.pontos = self.pontos_no_fim = ()   # os da última rodada que fechou
        super().nova(semente)

    def desescolher(self) -> None:
        self.escolhidas: list[Posta] = []
        self.saidas: list[tuple] = []           # (carta, de onde sai) na sua jogada

    # ---------- a pergunta ----------
    def tentar(self, tipo: str, postas=(), origem: str = "", destino: str = "", canto=None) -> bool:
        """Monta a jogada e pergunta ao motor. A lista de jogadas legais não entra aqui."""
        jogada = Jogada(EU, tipo, tuple(p.carta for p in postas), origem, destino)
        try:
            motivo = self.motor.motivo(jogada)
        except Exception as erro:
            self._falhou(erro)
            return False
        if motivo is not None:
            self.aviso = f"Não vale: {motivo}"
            return False
        lugar = {id(p): (x, y) for p, x, y in self.na_mao()}
        saidas = [(p.carta, canto or lugar[id(p)]) for p in postas]
        self.jogar(jogada)
        self.saidas = saidas
        self.ordem = [p for p in self.ordem if p not in postas]     # estas, e não as iguais a elas
        return not self.erro

    # ---------- a carta tocada e a largada ----------
    def tocar(self, posta: Posta) -> None:
        if posta in self.escolhidas:
            self.escolhidas.remove(posta)
        else:
            self.escolhidas.append(posta)

    def largar(self, posta: Posta, canto: tuple) -> None:
        """No lixo, a carta sai sozinha. Num jogo, leva as outras escolhidas, se ela é uma delas."""
        meio = (canto[0] + LARGA // 2, canto[1] + ALTA // 2)
        if self.no_lixo(meio):
            self.descartar(posta, canto)
        elif self.jogo_em(meio):
            self.no_jogo(self.jogo_em(meio), self.junto(posta))

    def junto(self, posta: Posta) -> list[Posta]:
        """As escolhidas, na ordem da mão, ou só esta."""
        return [p for p in self.minha() if p in self.escolhidas] if posta in self.escolhidas else [posta]

    @staticmethod
    def no_lixo(ponto) -> bool:
        return LIXO[0] - 10 <= ponto[0] < LIXO[0] + PEQUENA + 10 and LIXO[1] - 10 <= ponto[1] < FIM_DO_LIXO + 10

    def jogo_em(self, ponto) -> str:
        """O nome do jogo debaixo do ponto, como o motor o chama, ou nada."""
        itens = [i for d in (0, 1) for i in arrumar_jogos(self.cena.jogos[d], d)]
        return next((f"jogo-{i.dupla}-{i.jogo}" for i in reversed(itens) if i.contem(ponto)), "")

    # ---------- o que a pessoa pede ----------
    @property
    def fase(self) -> str:
        """"comprar" ou "baixar", se é a sua vez; nada, se a mesa se mexe ou se a partida acabou."""
        if self.ocupada or self.erro or self.contada:
            return ""
        return self.cena.fase

    def as_escolhidas(self) -> list[Posta]:
        return [p for p in self.minha() if p in self.escolhidas]

    def no_monte(self) -> None:
        if self.fase == "comprar":
            self.tentar("comprar", origem="monte")

    def na_pilha(self) -> None:
        """Um clique no lixo: na compra, leva o lixo com as cartas escolhidas; depois, descarta."""
        if self.fase == "comprar":
            self.tentar("comprar", self.as_escolhidas(), origem="lixo")
        elif self.fase and len(self.as_escolhidas()) == 1:
            self.descartar(self.as_escolhidas()[0])

    def no_jogo(self, nome: str, postas=None) -> None:
        """Na compra, a carta de cima do lixo vai para esse jogo; depois, vão as escolhidas."""
        postas = self.as_escolhidas() if postas is None else postas
        if self.fase == "comprar":
            self.tentar("comprar", origem="lixo", destino=nome)
        elif self.fase and postas:
            self.tentar("acrescentar", postas, destino=nome)

    def baixar(self) -> None:
        if self.fase == "baixar":
            self.tentar("baixar", self.as_escolhidas())

    def descartar(self, posta: Posta, canto=None) -> None:
        if self.fase == "baixar":
            self.tentar(self.ultima(), [posta], destino="lixo", canto=canto)

    def ultima(self) -> str:
        """A última carta da mão, depois do morto, sai batendo."""
        return "bater" if len(self.minha()) == 1 and self.cena.pegou[EU] else "descartar"

    def rever(self) -> None:
        outra = self.cena.rodada != self.inicio.rodada
        super().rever()
        if self.fila and outra:
            self.ordem = list(self.guardada)    # as cartas da rodada que acabou

    # ---------- a conta, que é do motor do estudante ----------
    @staticmethod
    def conta(jogo) -> tuple:
        """(pontos, é limpo?). Sem a aula 25, a mesa fica sem os números, e segue."""
        try:
            from baralho.buraco import avaliar_jogo, pontos_do_jogo
            return pontos_do_jogo(list(jogo)), avaliar_jogo(list(jogo))[1]
        except Exception:
            return 0, False

    # ---------- o que está no ar ----------
    def chegando(self) -> int:
        p = self.passo
        return len(p.depois.mao) - len(self.mostrada().mao) if p else 0

    def trajeto(self) -> list[tuple]:
        """(carta, de onde, para onde, largura na saída, largura na chegada) do que se mexe agora."""
        lance, c = self.passo, self.cena
        quem, fim = lance.quem, lance.depois
        if lance.tipo == "fechar":
            return []
        if lance.tipo == "virar":
            return [(None, MORTOS[0], MONTE, PEQUENA, PEQUENA)]
        if lance.tipo == "dar":
            voo = [(None, MONTE, LEQUE[j], PEQUENA, MINI) for j in range(1, len(NOMES))]
            return voo + self._para_a_mao(fim.mao, [MONTE] * len(fim.mao))
        if lance.tipo == "morto":
            de = MORTOS[c.mortos - 1]
            return self._para_a_mao(lance.cartas, [de] * len(lance.cartas), quem)
        if lance.tipo == "comprar" and lance.origem == "monte":
            return self._para_a_mao(lance.cartas, [MONTE], quem)
        if lance.tipo in ("descartar", "bater"):
            _, x, y = arrumar_lixo(fim.lixo)[-1]
            return [(lance.cartas[0], self._da_mao(quem, lance.cartas[0], list(self.saidas)), (x, y), self._largura(quem), PEQUENA)]
        return self._jogos_e_lixo(lance, c, fim)

    def _jogos_e_lixo(self, lance: Lance, c: Cena, fim: Cena) -> list[tuple]:
        """As cartas dos jogos, das que já estavam às que chegam, e o que sobra do lixo para a mão."""
        lixo = [(carta, (x, y)) for carta, x, y in arrumar_lixo(c.lixo)] if lance.origem else []
        topo = [lixo.pop()] if lixo and fim.jogos != c.jogos else []
        voo, chegam, saidas = [], [], list(self.saidas)
        for d in (0, 1):
            tinha: dict = {}
            for i in arrumar_jogos(c.jogos[d], d):
                tinha.setdefault((i.jogo, i.carta), []).append((i.x, i.y))
            for i in arrumar_jogos(fim.jogos[d], d):
                de = tinha.get((i.jogo, i.carta))
                if de:
                    voo.append((i.carta, de.pop(0), (i.x, i.y), PEQUENA, PEQUENA))
                elif topo and topo[0][0] == i.carta:
                    chegam.append((i.carta, topo.pop()[1], (i.x, i.y), PEQUENA, PEQUENA))
                else:
                    de = self._da_mao(lance.quem, i.carta, saidas)
                    chegam.append((i.carta, de, (i.x, i.y), self._largura(lance.quem), PEQUENA))
        return voo + chegam + self._para_a_mao([carta for carta, _ in lixo], [de for _, de in lixo], lance.quem)

    def _para_a_mao(self, cartas, saem, quem: int = EU) -> list[tuple]:
        if quem != EU:
            return [(carta, de, LEQUE[quem], PEQUENA, MINI) for carta, de in zip(cartas, saem)]
        xs = colunas(len(self.minha()) + len(cartas))[-len(cartas):] if cartas else []
        return [(carta, de, (x, MAO_Y), PEQUENA, LARGA) for carta, de, x in zip(cartas, saem, xs)]

    @staticmethod
    def _da_mao(quem: int, carta, saidas: list) -> tuple:
        """De onde sai a carta. Ao rever, o lugar já se perdeu: ela sai do meio da mão."""
        if quem != EU:
            return LEQUE[quem]
        saida = next((s for s in saidas if s[0] == carta), None)
        if saida is None:
            return (MARGEM + (LARGURA_DA_MAO - LARGA) // 2, MAO_Y)
        saidas.remove(saida)
        return saida[1]

    @staticmethod
    def _largura(quem: int) -> int:
        return LARGA if quem == EU else MINI

    # ---------- por dentro ----------
    def _fazer(self, jogada) -> None:
        novos = len(self.rodada)
        super()._fazer(jogada)
        for lance in self.rodada[novos:]:
            if lance.tipo == "fechar":
                self.pontos_no_fim = lance.pontos

    def _chegou_ao_fim(self) -> None:
        super()._chegou_ao_fim()
        self.pontos = self.pontos_no_fim

    def frase(self) -> str:
        texto = super().frase()
        if texto != "Sua vez":
            return texto
        return "Compre" if self.cena.fase == "comprar" else "Abaixe ou descarte"

    def _narrar(self, lance: Lance) -> str:
        if lance.tipo == "fechar":
            return "Fim da rodada: nós {:+}, eles {:+}".format(*lance.pontos).replace("-", "−")
        if lance.quem is None:
            return {"virar": "O morto vira o monte", "dar": "Cartas novas"}[lance.tipo]
        verbo = {"comprar": "pega o lixo" if lance.origem == "lixo" else "compra", "baixar": "abaixa um jogo",
                 "acrescentar": "completa um jogo", "descartar": "descarta", "bater": "bate!", "morto": "pega o morto"}
        return f"{NOMES[lance.quem]} {verbo[lance.tipo]}"

    def _resultado(self, fim) -> str:
        return "Vocês venceram" if EU in fim.vencedores else "Eles venceram"

    def _contar(self, fim) -> None:
        self.vitorias["nós" if EU in fim.vencedores else "eles"] += 1
