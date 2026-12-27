"""conversa.py: a mesa do Truco. Não abre janela e não conhece o Pygame.

No Truco há jogadas que não mexem em carta: pedir, aceitar e correr. O que se vê é uma fala.
E a pergunta do outro chega quando ele quer: um clique que já vinha a caminho não é a sua resposta.
"""
from __future__ import annotations

from dataclasses import dataclass, field, replace

from arrasto import LARGA
from rodada import EU, LEQUE, VAZA, RoteiroRodada, arrumar_mao, onde, sem_a_carta

NOMES = ("Você", "Bruno", "Carla", "Professor")         # você está no lugar da Ana; a dupla fica em frente
TEMPOS = {"jogar": 0.5, "falar": 1.2, "recolher": 1.0, "pontos": 1.8, "dar": 0.6}
GRITOS = {3: "Truco!", 6: "Seis!", 9: "Nove!", 12: "Doze!"}
RESPIRO = 0.4                           # segundos até um botão de falar valer

COSTAS, MINI = 62, 34                   # as cartas dos outros e as das vazas que já acabaram
MONTE, VIRA = (24, 356), (134, 356)
FEITAS = ((606, 356), (606, 416), (606, 476))           # as três vazas da mão
BALAO = ((130, 610), (99, 318), (590, 88), (725, 318))  # o meio da fala de cada um


@dataclass(frozen=True)
class Cena:
    """Tudo o que está na mesa num momento, visto da sua cadeira."""
    mao: tuple
    outros: tuple               # quantas cartas tem cada um; a sua posição fica em zero
    vaza: tuple                 # (quem, carta), na ordem em que caíram
    feitas: tuple               # as vazas que acabaram: (as quatro cartas, a dupla que levou ou None)
    monte: int
    vira: tuple
    valor: int                  # quanto a mão vale agora
    pedido: int                 # quanto pediram, ou 0
    placar: tuple
    onze: bool = False
    ferro: bool = False
    fala: tuple = field(default=(), compare=False)      # (quem, texto): a visão não diz quem gritou


@dataclass(frozen=True)
class Lance:
    tipo: str                   # "jogar", "falar", "recolher", "pontos" (o fim da mão) ou "dar"
    quem: int | None
    carta: object
    depois: Cena
    texto: str = ""
    pontos: tuple = ()


def cena(visao) -> Cena:
    e, mesa = visao.extras, visao.mesa
    postas = tuple(zip(e["jogou"], mesa["mesa"]))
    corte = len(postas) - e["na_vaza"]
    feitas = tuple((tuple(c for _, c in postas[4 * i:4 * i + 4]), e["resultados"][i]) for i in range(corte // 4))
    return Cena(tuple(visao.mao), tuple(visao.cartas_dos_outros.get(j, 0) for j in range(len(NOMES))),
                postas[corte:], feitas, len(mesa["monte"]), tuple(mesa["vira"]), e["valor"], e["pedido"],
                (visao.placar[0], visao.placar[1]), e["mao_de_onze"], e["mao_de_ferro"])


# ---------- o que se vê de uma jogada ----------

def lances(antes: Cena, jogada, depois: Cena, quem_leva) -> list[Lance]:
    """Uma carta ou uma fala, e o que vem atrás dela. A última vaza da mão não está em cena nenhuma
    do motor: quem diz quem a levou é quem_leva(vaza, vira), da aula 27."""
    quem = jogada.jogador
    if jogada.tipo == "jogar":
        carta = jogada.cartas[0]
        agora = sem_a_carta(antes, quem, carta)
        agora = replace(agora, vaza=(*agora.vaza, (quem, carta)))
        lista = [Lance("jogar", quem, carta, agora)]
        acabou = False
        if len(agora.vaza) == 4:
            levou = quem_leva(agora.vaza, agora.vira)
            feita = (tuple(c for _, c in agora.vaza), None if levou is None else levou % 2)
            agora = replace(agora, vaza=(), feitas=(*agora.feitas, feita))
            lista.append(Lance("recolher", levou, None, agora))
            acabou = len(depois.feitas) < len(agora.feitas) or depois.placar != antes.placar
    else:
        acabou = jogada.tipo == "correr"
        texto = {"trucar": GRITOS.get(depois.pedido, f"{depois.pedido}!"), "correr": "Corro",
                 "aceitar": "Jogamos" if antes.onze else "Aceito"}[jogada.tipo]
        agora = replace(antes, pedido=0) if acabou else depois
        if jogada.tipo == "trucar":
            agora = replace(agora, fala=(quem, texto))      # o grito fica no ar até a resposta
        lista = [Lance("falar", quem, None, agora, texto)]
    if acabou:
        lista.append(Lance("pontos", None, None, replace(agora, placar=depois.placar),
                           pontos=tuple(b - a for a, b in zip(antes.placar, depois.placar))))
        if depois.mao != agora.mao:         # na última mão da partida, não vem outra
            lista.append(Lance("dar", None, None, depois))
    lista[-1] = replace(lista[-1], depois=replace(depois, fala=agora.fala))
    return lista


def parada(c: Cena, lance: Lance) -> Cena:
    """A cena sem o que está no ar: nenhuma carta aparece em dois lugares."""
    if lance.tipo == "jogar":
        return sem_a_carta(c, lance.quem, lance.carta)
    if lance.tipo == "recolher":
        return replace(c, vaza=())
    return replace(lance.depois, mao=(), outros=(0,) * len(NOMES)) if lance.tipo == "dar" else c


def trajeto(c: Cena, lance: Lance) -> list[tuple]:
    """(carta, de onde, para onde, largura na saída, largura na chegada) do que se mexe agora."""
    if lance.tipo == "jogar":
        sai = LARGA if lance.quem == EU else COSTAS
        return [(lance.carta, onde(lance.quem, lance.carta, c), VAZA[lance.quem], sai, LARGA)]
    if lance.tipo == "recolher":
        lugares = lugares_da_feita(len(c.feitas))
        return [(carta, VAZA[quem], ate, LARGA, MINI) for (quem, carta), ate in zip(c.vaza, lugares)]
    if lance.tipo == "dar":
        voo = [(None, MONTE, LEQUE[j], LARGA, COSTAS) for j in range(1, len(NOMES))]
        return voo + [(i.carta, MONTE, (i.x, i.y), LARGA, LARGA) for i in arrumar_mao(lance.depois.mao)]
    return []


def lugares_da_feita(k: int) -> list[tuple]:
    x, y = FEITAS[k]
    return [(x + i * (MINI + 3), y) for i in range(4)]


# ---------- a partida ----------

class RoteiroQueEspera(RoteiroRodada):
    """Um botão de falar só vale RESPIRO segundos depois que a mesa parou."""

    def nova(self, semente: int) -> None:
        self.parou = None                   # a hora em que a mesa parou e passou a esperar você
        self.agora = 0.0
        super().nova(semente)

    def passar_o_tempo(self, agora: float) -> None:
        super().passar_o_tempo(agora)
        self.agora = agora
        if self.ocupada:
            self.parou = None
        elif self.parou is None:
            self.parou = agora

    def apressar(self) -> None:
        super().apressar()
        self.parou = None                   # a espera só começa a contar no próximo quadro

    @property
    def pronta(self) -> bool:
        """A pergunta está na tela há tempo bastante para o clique ser uma resposta a ela?"""
        return not self.ocupada and self.parou is not None and self.agora - self.parou >= RESPIRO

    def falar(self, jogada) -> None:
        if self.pronta:
            self.jogar(jogada)


class RoteiroTruco(RoteiroQueEspera):
    """Os três colegas são o JogadorDoTruco que o estudante escreveu na aula 28."""
    nomes, tempos = NOMES, TEMPOS
    vazia = Cena((), (0,) * len(NOMES), (), (), 0, (), 0, 0, (0, 0))
    cena_de = staticmethod(cena)

    def nova(self, semente: int) -> None:
        self.pontos: tuple = ()             # quanto valeu a última mão
        super().nova(semente)

    # ---------- o que é do motor do estudante ----------
    def tipo_de_colega(self, rng):
        from baralho.truco import JogadorDoTruco
        return JogadorDoTruco(self.motor.regras)

    def quem_leva(self, vaza, vira):
        from baralho.truco import quem_leva
        return quem_leva(list(vaza), self.motor.regras, vira[0] if vira else None)

    def lances_de(self, antes, jogada, depois) -> list[Lance]:
        lista = lances(antes, jogada, depois, self.quem_leva)
        self.pontos = next((lance.pontos for lance in lista if lance.tipo == "pontos"), self.pontos)
        return lista

    # ---------- o relógio ----------
    def andamento(self, agora: float) -> float:
        """Ao recolher, a vaza fica à vista metade do tempo: é quando se vê quem levou."""
        t = super().andamento(agora)
        return max(0.0, 2 * t - 1) if self.passo.tipo == "recolher" else t

    # ---------- a conversa ----------
    def falas(self) -> list[tuple]:
        """(texto do botão, jogada) do que você pode dizer agora. O botão diz também o preço."""
        c, lista = self.cena, []
        for j in self.opcoes():
            if j.tipo == "aceitar":
                lista.append((f"Jogar: vale {self.motor.regras.valor_mao_de}" if c.onze else f"Aceitar: vale {c.pedido}", j))
            elif j.tipo == "correr":
                lista.append((f"Correr: eles +{c.valor}", j))
            elif j.tipo == "trucar":
                lista.append((self.proximo_grito(), j))
        return lista

    def proximo_grito(self) -> str:
        agora = max(self.cena.valor, self.cena.pedido)
        valor = next((v for v in self.motor.regras.escada if v > agora), 0)
        return GRITOS.get(valor, f"{valor}!")

    # ---------- o que a tela pergunta ----------
    def frase(self) -> str:
        texto = super().frase()
        if texto != "Sua vez":
            return texto
        if self.cena.pedido:
            return "E agora?"
        return f"Mão de {self.cena.placar[EU]}: jogar?" if self.cena.onze and self.falas()[:1] else texto

    # ---------- por dentro ----------
    def _chegou_ao_fim(self) -> None:
        super()._chegou_ao_fim()
        if self.rodada:
            self.cena = replace(self.cena, fala=self.rodada[-1].depois.fala)

    def _narrar(self, lance: Lance) -> str:
        if lance.tipo == "falar":
            return f"{NOMES[lance.quem]}: {lance.texto}"
        if lance.tipo == "jogar":
            return f"{NOMES[lance.quem]} joga"
        if lance.tipo == "recolher":
            return "Cangou" if lance.quem is None else f"{NOMES[lance.quem]} leva a vaza"
        return "Cartas novas" if lance.tipo == "dar" else f"Fim da mão: {dizer_pontos(lance.pontos)}"

    def _resultado(self, fim) -> str:
        return "Vocês venceram" if EU in fim.vencedores else "Eles venceram"

    def _contar(self, fim) -> None:
        self.vitorias["nós" if EU in fim.vencedores else "eles"] += 1


def dizer_pontos(pontos: tuple) -> str:
    nos, eles = pontos
    if not nos and not eles:
        return "ninguém pontua"
    return f"nós +{nos}" if nos else f"eles +{eles}"
