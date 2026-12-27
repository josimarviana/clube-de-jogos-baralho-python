"""arrumacao.py: a mesa da Cacheta. Não abre janela e não conhece o Pygame.

A ordem da sua mão é sua: o motor não sabe dela e não pergunta. Depois de cada jogada, a mesa
confere as duas mãos: tira o que saiu, põe no fim o que chegou e não mexe no resto.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, replace
from itertools import combinations

from arrasto import ALTA, LARGA, PARADO, NaMesa, coberto
from contrato import VALORES
from rodada import EU, LARGURA_DA_MAO, MAO_Y, MARGEM, RoteiroRodada

NOMES = ("Você", "Ana", "Carla")
TEMPOS = {"comprar": 0.45, "descartar": 0.45, "bater": 0.45, "mostrar": 0.9}

MONTE, LIXO = (300, 178), (430, 178)
LEQUE = ((0, 0), (90, 44), (580, 44))   # as cartas de costas de cada uma
MOSTRA_Y = 362                          # onde quem bate abaixa os três jogos
VAO_DO_JOGO, ENTRE_JOGOS = 58, 24
NAIPES = "♣♥♠♦"


@dataclass(frozen=True)
class Cena:
    """Tudo o que está na mesa num momento, visto da sua cadeira."""
    mao: tuple                  # na ordem do motor
    outros: tuple               # quantas cartas tem cada uma; a sua posição fica em zero
    monte: int
    lixo: tuple
    mostra: tuple = ()          # os jogos de quem bateu


@dataclass(frozen=True)
class Lance:
    tipo: str                   # "comprar", "descartar", "bater" ou "mostrar"
    quem: int
    carta: object               # None se você não pode vê-la
    depois: Cena
    origem: str = ""


@dataclass(eq=False)
class Posta:
    """Uma carta na sua mão. São dois baralhos: pode haver outra igual, e ela não é esta.
    Sem o __eq__ do dataclass, duas postas só são iguais se forem a mesma."""
    carta: object


def cena(visao) -> Cena:
    outros = tuple(visao.cartas_dos_outros.get(j, 0) for j in range(len(NOMES)))
    return Cena(tuple(visao.mao), outros, len(visao.mesa["monte"]), tuple(visao.mesa["lixo"]))


def lances(antes: Cena, jogada, depois: Cena) -> list[Lance]:
    """Do lixo, todo mundo vê o que foi comprado. Do monte, só quem comprou."""
    if jogada.tipo != "comprar":
        return [Lance(jogada.tipo, jogada.jogador, jogada.cartas[0], depois)]
    if jogada.origem == "lixo":
        carta = antes.lixo[-1]
    else:
        carta = next((Counter(depois.mao) - Counter(antes.mao)).elements(), None)
    return [Lance("comprar", jogada.jogador, carta, depois, jogada.origem)]


# ---------- a ordem que é só sua ----------

def conciliar(minha: list[Posta], do_motor) -> list[Posta]:
    """A sua ordem, com as cartas que o motor diz que você tem.

    Conta em vez de procurar: com dois 5♦ na mão, sai um e fica o outro."""
    faltam = Counter(do_motor)
    ficam = []
    for posta in minha:
        if faltam[posta.carta]:
            faltam[posta.carta] -= 1
            ficam.append(posta)
    return ficam + [Posta(carta) for carta in faltam.elements()]


def por_naipe(carta) -> tuple:
    """O coringa vai para o fim, nas duas ordens."""
    if carta.naipe is None:
        return (len(NAIPES), 0)
    return (NAIPES.index(carta.naipe.value), VALORES.index(carta.valor))


def por_valor(carta) -> tuple:
    if carta.naipe is None:
        return (len(VALORES), 0)
    return (VALORES.index(carta.valor), NAIPES.index(carta.naipe.value))


# ---------- onde fica cada coisa ----------

def colunas(quantas: int) -> list[int]:
    """O x de cada carta da mão. Quando não cabem lado a lado, elas se cobrem."""
    vao = min(LARGA + 8, (LARGURA_DA_MAO - LARGA) // max(1, quantas - 1))
    x = MARGEM + (LARGURA_DA_MAO - LARGA - vao * (quantas - 1)) // 2
    return [x + i * vao for i in range(quantas)]


def arrumar_jogos(jogos) -> list[NaMesa]:
    """Os jogos de quem bateu, um ao lado do outro."""
    cartas = sum(map(len, jogos))
    largura = cartas * VAO_DO_JOGO + len(jogos) * (LARGA - VAO_DO_JOGO) + ENTRE_JOGOS * (len(jogos) - 1)
    x, itens = MARGEM + (LARGURA_DA_MAO - largura) // 2, []
    for jogo in jogos:
        for carta in jogo:
            itens.append(NaMesa("mostra", len(itens), carta, x, MOSTRA_Y))
            x += VAO_DO_JOGO
        x += LARGA - VAO_DO_JOGO + ENTRE_JOGOS
    return itens


def parada(c: Cena, lance: Lance) -> Cena:
    """A cena sem o que está no ar."""
    if lance.tipo == "comprar":
        return replace(c, lixo=c.lixo[:-1]) if lance.origem == "lixo" else replace(c, monte=c.monte - 1)
    if lance.tipo == "mostrar":
        return replace(lance.depois, mostra=())
    return replace(lance.depois, lixo=c.lixo)


# ---------- quem está do outro lado ----------

class Colega:
    """Um Jogador do contrato. Joga pela carta que menos combina, e bate assim que pode.

    eh_jogo é a função da aula 17, do seu motor: quem sabe o que é um jogo é ela."""

    def __init__(self, rng, eh_jogo) -> None:
        self.rng, self.eh_jogo = rng, eh_jogo
        self.mao: tuple = ()            # a última que ela viu: a dela

    def escolher(self, visao, jogadas):
        self.mao = tuple(visao.mao)
        bater = [j for j in jogadas if j.tipo == "bater"]
        if bater:
            return bater[0]
        if jogadas[0].tipo == "comprar":
            return self._comprar(visao, jogadas)
        notas = self.notas(self.mao)
        pior = min(notas[self.mao.index(j.cartas[0])] for j in jogadas)
        return self.rng.choice([j for j in jogadas if notas[self.mao.index(j.cartas[0])] == pior])

    def _comprar(self, visao, jogadas):
        """Do lixo, só se ela fecha um jogo com pelo menos uma carta que estava solta."""
        if len(jogadas) == 1:
            return jogadas[0]                   # o lixo pode estar vazio
        nova = visao.mesa["lixo"][-1]
        ganho = len(self._em_jogo((*self.mao, nova))) - len(self._em_jogo(self.mao))
        return next(j for j in jogadas if j.origem == ("lixo" if ganho >= 2 else "monte"))

    def notas(self, mao) -> list[int]:
        """Quanto vale cada carta: muito, se já está num jogo; senão, quantas vizinhas ela tem."""
        prontas = self._em_jogo(mao)
        return [100 * (i in prontas) + sum(self._vizinhas(c, d) for d in mao if d is not c) for i, c in enumerate(mao)]

    def mostrar(self, jogada) -> list:
        """Bater é abaixar a mão: a dela, sem a carta que foi para o lixo."""
        mao = list(self.mao)
        mao.remove(jogada.cartas[0])
        return mao

    def _em_jogo(self, mao) -> set[int]:
        """Os lugares das cartas que já entram em algum jogo de três."""
        return {i for tres in combinations(range(len(mao)), 3) if self.eh_jogo([mao[i] for i in tres]) for i in tres}

    @staticmethod
    def _vizinhas(a, b) -> bool:
        if a.naipe is None or b.naipe is None:
            return True
        longe = abs(VALORES.index(a.valor) - VALORES.index(b.valor))
        return longe == 0 if a.naipe != b.naipe else 0 < longe <= 2


# ---------- a carta na mão da pessoa ----------

@dataclass
class Pega:
    """A carta que a pessoa segura. Ela continua na ordem: o lugar dela vai andando junto."""
    posta: Posta
    canto: tuple
    folga: tuple                # do canto ao ponteiro
    inicio: tuple
    andou: bool = False


class RoteiroMao(RoteiroRodada):
    """A sua mão, na sua ordem, com os três gestos. O que acontece com a carta tocada ou largada,
    cada jogo diz no tocar e no largar; quantas cartas estão chegando, no chegando."""
    parada = staticmethod(parada)

    def nova(self, semente: int) -> None:
        self.ordem: list[Posta] = []
        self.guardada: list[Posta] = []         # a de antes da sua última jogada, para rever
        self.pega: Pega | None = None
        self.aviso = ""
        self._legais: list | None = None
        self.desescolher()
        super().nova(semente)

    def desescolher(self) -> None:
        raise NotImplementedError

    def tocar(self, posta: Posta) -> None:
        raise NotImplementedError

    def largar(self, posta: Posta, canto: tuple) -> None:
        raise NotImplementedError

    def chegando(self) -> int:
        raise NotImplementedError

    # ---------- a sua mão ----------
    def mostrada(self) -> Cena:
        return self.parada(self.cena, self.passo) if self.passo else self.cena

    def minha(self) -> list[Posta]:
        """As cartas que estão na sua mão agora, na sua ordem."""
        self.ordem = conciliar(self.ordem, self.mostrada().mao)
        return self.ordem

    def na_mao(self) -> list[tuple[Posta, int, int]]:
        """(posta, x, y), na ordem do desenho. O lugar das que ainda voam para você já está vago."""
        minha = self.minha()
        return [(posta, x, MAO_Y) for posta, x in zip(minha, colunas(len(minha) + self.chegando()))]

    def arrumar_por(self, chave) -> None:
        self.ordem = sorted(self.minha(), key=lambda posta: chave(posta.carta))

    # ---------- os três gestos ----------
    def apertar(self, ponto) -> bool:
        """O botão desceu numa carta sua? Vale a qualquer hora, também na vez das outras."""
        for posta, x, y in reversed(self.na_mao()):
            if NaMesa("mão", 0, posta.carta, x, y).contem(ponto):
                self.pega = Pega(posta, (x, y), (ponto[0] - x, ponto[1] - y), ponto)
                return True
        return False

    def arrastar(self, ponto) -> None:
        """A carta anda pela mão, e as outras abrem lugar. O motor não é chamado."""
        p = self.pega
        if p is None:
            return
        p.canto = (ponto[0] - p.folga[0], ponto[1] - p.folga[1])
        if max(abs(ponto[0] - p.inicio[0]), abs(ponto[1] - p.inicio[1])) >= PARADO:
            p.andou = True
        minha = self.minha()
        if p.andou and p.posta in minha and p.canto[1] > MAO_Y - ALTA // 2:
            xs = colunas(len(minha))
            minha.remove(p.posta)
            minha.insert(min(range(len(xs)), key=lambda i: abs(xs[i] - p.canto[0])), p.posta)

    def soltar(self, ponto) -> None:
        self.arrastar(ponto)
        p, self.pega = self.pega, None
        if p is None:
            return
        if p.andou:
            self.largar(p.posta, p.canto)
        else:
            self.tocar(p.posta)
            self.aviso = ""

    # ---------- as jogadas ----------
    def opcoes(self) -> list:
        """O motor responde uma vez por jogada. Saber se a mão bate dá trabalho: não se pergunta a cada quadro."""
        if self.ocupada or self.erro:
            return []
        if self._legais is None:
            self._legais = super().opcoes()
        return self._legais

    def da_fase(self, tipo: str) -> bool:
        return any(j.tipo == tipo for j in self.opcoes())

    def jogar(self, jogada) -> None:
        if not self.ocupada:
            self.desescolher()
            self.aviso = ""
            self.guardada = list(self.minha())
        super().jogar(jogada)

    def rever(self) -> None:
        if not self.ocupada and self.rodada and not self.minha():
            self.ordem = list(self.guardada)    # abaixou tudo: as cartas voltam como estavam
        self.desescolher()
        super().rever()

    # ---------- por dentro ----------
    def _mostrar(self, antes, depois) -> None:
        self.ordem = [Posta(carta) for carta in depois.mao]     # no começo, na ordem em que chegaram
        super()._mostrar(antes, depois)

    def _fazer(self, jogada) -> None:
        self._legais = None
        super()._fazer(jogada)


class RoteiroCacheta(RoteiroMao):
    nomes, tempos = NOMES, TEMPOS
    vazia = Cena((), (0,) * len(NOMES), 0, ())
    cena_de, lances_de = staticmethod(cena), staticmethod(lances)

    def desescolher(self) -> None:
        self.escolhida: Posta | None = None
        self.saida: tuple | None = None         # de onde a pessoa soltou a carta

    # ---------- do motor do estudante, só quando é preciso ----------
    @staticmethod
    def eh_jogo(cartas) -> bool:
        from baralho.jogos import eh_jogo
        return eh_jogo(cartas)

    @staticmethod
    def formas(mao) -> list:
        from baralho.jogos import formas_de_bater
        return formas_de_bater(mao)

    def tipo_de_colega(self, rng):
        return Colega(rng, self.eh_jogo)

    # ---------- a carta tocada, a largada e a que chega ----------
    def tocar(self, posta: Posta) -> None:
        self.escolhida = None if self.escolhida is posta else posta

    def largar(self, posta: Posta, canto: tuple) -> None:
        if self.no_lixo(canto):
            self.descartar(posta, canto)

    def chegando(self) -> int:
        p = self.passo
        return int(bool(p and p.tipo == "comprar" and p.quem == EU))

    @staticmethod
    def no_lixo(canto) -> bool:
        return coberto(canto, NaMesa("lixo", 0, None, *LIXO)) > 0

    # ---------- as jogadas ----------
    def comprar(self, origem: str) -> None:
        jogada = next((j for j in self.opcoes() if (j.tipo, j.origem) == ("comprar", origem)), None)
        if jogada:
            self.jogar(jogada)

    def descartar(self, posta: Posta, canto=None, tipo: str = "descartar") -> None:
        jogada = next((j for j in self.opcoes() if (j.tipo, j.cartas) == (tipo, (posta.carta,))), None)
        if jogada is None:
            return
        canto = canto or next((x, y) for outra, x, y in self.na_mao() if outra is posta)
        self.jogar(jogada)
        self.saida = canto
        if posta in self.ordem:
            self.ordem.remove(posta)            # esta, e não a outra igual a ela

    def bater(self) -> None:
        """Quem diz "bati" é a pessoa. Se a mão não fecha, a mesa avisa, e nada acontece."""
        if self.escolhida is None or not self.da_fase("descartar"):
            return
        self.descartar(self.escolhida, tipo="bater")
        if not self.ocupada and not self.erro:
            self.aviso = "Sem essa carta, ainda não são três jogos"

    # ---------- o que está no ar ----------
    def trajeto(self) -> list[tuple]:
        """(carta, de onde, para onde) de tudo o que se mexe agora."""
        lance, c = self.passo, self.cena
        if lance.tipo == "comprar":
            de = LIXO if lance.origem == "lixo" else MONTE
            ate = (colunas(len(self.minha()) + 1)[-1], MAO_Y) if lance.quem == EU else LEQUE[lance.quem]
            return [(lance.carta, de, ate)]
        if lance.tipo == "mostrar":
            itens = arrumar_jogos(lance.depois.mostra)
            saem = [(x, MAO_Y) for x in colunas(len(itens))] if lance.quem == EU else [LEQUE[lance.quem]] * len(itens)
            return [(i.carta, de, (i.x, i.y)) for i, de in zip(itens, saem)]
        de = LEQUE[lance.quem] if lance.quem != EU else self.saida or (colunas(len(c.mao))[-1], MAO_Y)
        return [(lance.carta, de, LIXO)]

    # ---------- por dentro ----------
    def _fazer(self, jogada) -> None:
        super()._fazer(jogada)
        if jogada.tipo == "bater":
            quem = jogada.jogador
            mao = list(self.final.mao) if quem == EU else self.colegas[quem].mostrar(jogada)
            ultima = self.rodada[-1].depois
            fim = replace(ultima, mostra=self._jogos(mao), mao=() if quem == EU else ultima.mao,
                          outros=tuple(n * (j != quem) for j, n in enumerate(ultima.outros)))
            self.rodada.append(Lance("mostrar", quem, None, fim))

    def _jogos(self, mao) -> tuple:
        """A mão dividida nos três jogos. Se a função da aula 18 falhar, ela aparece inteira."""
        try:
            return tuple(map(tuple, self.formas(mao)[0]))
        except Exception:
            return (tuple(mao),)

    def _chegou_ao_fim(self) -> None:
        super()._chegou_ao_fim()
        if not self.erro and self.rodada and self.rodada[-1].tipo == "mostrar":
            self.cena = self.rodada[-1].depois

    def frase(self) -> str:
        texto = super().frase()
        if texto != "Sua vez":
            return texto
        return "Compre" if self.da_fase("comprar") else "Descarte"

    def _narrar(self, lance: Lance) -> str:
        verbo = {"comprar": "compra", "descartar": "descarta"}.get(lance.tipo, "bate!")
        do_lixo = " do lixo" if lance.origem == "lixo" else ""
        return f"{NOMES[lance.quem]} {verbo}{do_lixo}"

    def _resultado(self, fim) -> str:
        if not fim.vencedores:
            return "O monte acabou: empate"
        return "Você bateu" if EU in fim.vencedores else f"{NOMES[fim.vencedores[0]]} bateu"

    def _contar(self, fim) -> None:
        self.vitorias[NOMES[fim.vencedores[0]] if fim.vencedores else "empate"] += 1
