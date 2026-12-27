"""aposta.py: a mesa do Pôquer. Não abre janela e não conhece o Pygame.

Aqui a jogada leva um número, e o número sai de uma régua. E, quando a mão acaba, o motor já deu
as cartas da seguinte: as mãos abertas e o pote pago só existem no que a mesa conta.
"""
from __future__ import annotations

from dataclasses import dataclass, field, replace

from conversa import RoteiroQueEspera
from rodada import EU

NOMES = ("Você", "Bruno", "Carla", "Professor")         # cada um por si
TEMPOS = {"falar": 0.9, "juntar": 0.4, "abrir": 0.7, "mostrar": 1.2, "ganhar": 2.4, "relampago": 1.6, "dar": 0.6}
ABERTAS = (0, 3, 4, 5)                  # quantas cartas há na mesa em cada fase

REGUA, REGUA_Y = (250, 580), 508        # as pontas da régua
DEZENA = 10                             # a régua anda de dez em dez


# ---------- a régua ----------

def valor_em(x: float, minimo: int, tudo: int) -> int:
    """O número que está embaixo do mouse. As duas pontas são exatas, mesmo quando não são redondas."""
    esquerda, direita = REGUA
    parte = (x - esquerda) / (direita - esquerda)
    if parte >= 1:
        return tudo
    redondo = round((minimo + parte * (tudo - minimo)) / DEZENA) * DEZENA
    return min(tudo, max(minimo, redondo))


def lugar_de(valor: int, minimo: int, tudo: int) -> int:
    """O contrário: onde fica o número na régua."""
    esquerda, direita = REGUA
    return esquerda + round((direita - esquerda) * (valor - minimo) / max(1, tudo - minimo))


# ---------- o que está na mesa ----------

@dataclass(frozen=True)
class Cena:
    """Tudo o que está na mesa num momento, visto da sua cadeira."""
    mao: tuple
    ativos: tuple               # quem ainda disputa a mão
    mesa: tuple
    fichas: tuple
    apostado: tuple             # nesta rodada, na frente de cada um
    investido: tuple            # na mão inteira
    botao: int = 0
    maior: int = 0              # a aposta a igualar; pode passar do que há na mesa, se faltou ficha para o blind
    abertas: dict = field(default_factory=dict)     # as mãos mostradas no fim: quem -> as duas cartas
    cinco: tuple = ()           # as cartas que ganharam

    @property
    def pote(self) -> int:
        """O que já está no meio, sem as apostas desta rodada."""
        return sum(self.investido) - sum(self.apostado)


@dataclass(frozen=True)
class Lance:
    tipo: str                   # "falar", "juntar", "abrir", "mostrar", "ganhar", "relampago" ou "dar"
    quem: int | None
    depois: Cena
    texto: str = ""
    ganhos: tuple = ()


@dataclass(frozen=True)
class Fim:
    """O que a mesa precisa saber de uma mão que acabou, e que visão nenhuma mostra."""
    mesa: tuple                 # as cinco cartas, se a mão foi até o fim
    maos: dict                  # as cartas de quem não correu
    ganhos: tuple               # quanto cada um tirou do pote
    nome: str = ""              # "dois pares"...
    cinco: tuple = ()
    segue: bool = True          # vem outra mão para você?


def cena(visao, antes: Cena | None = None) -> Cena:
    """antes é a cena anterior da mesma mão: a visão só conta o que se apostou nesta rodada."""
    e = visao.extras
    n = len(visao.placar)
    investido = tuple(e["apostado"])
    if antes is not None:
        investido = antes.investido
    return Cena(tuple(visao.mao), tuple(e["ativos"]), tuple(visao.mesa["mesa"]), tuple(visao.placar[j] for j in range(n)),
                tuple(e["apostado"]), investido, e["botao"], e["maior"])


def agir(c: Cena, jogada) -> Cena:
    """A mesa logo depois de uma jogada, antes de o motor abrir carta ou pagar o pote."""
    quem = jogada.jogador
    if jogada.tipo == "correr":
        return replace(c, ativos=_com(c.ativos, quem, False))
    alvo = {"passar": c.apostado[quem], "pagar": c.maior, "apostar": jogada.valor}[jogada.tipo]
    maior = jogada.valor if jogada.tipo == "apostar" else c.maior
    poe = min(alvo - c.apostado[quem], c.fichas[quem])
    return replace(c, maior=maior, fichas=_com(c.fichas, quem, c.fichas[quem] - poe),
                   apostado=_com(c.apostado, quem, c.apostado[quem] + poe),
                   investido=_com(c.investido, quem, c.investido[quem] + poe))


def _com(lugares: tuple, quem: int, valor) -> tuple:
    return tuple(valor if j == quem else v for j, v in enumerate(lugares))


def disputam(c: Cena) -> list[int]:
    return [j for j, a in enumerate(c.ativos) if a]


def acabou(c: Cena, depois: Cena, terminou: bool) -> bool:
    """A mão acabou com esta jogada? c é a mesa logo depois dela; depois, a que o motor já mostra."""
    podem = [j for j in disputam(c) if c.fichas[j] > 0]
    ninguem_aposta = len(podem) <= 1 and all(c.apostado[j] >= c.maior for j in podem)
    return terminou or len(disputam(c)) == 1 or ninguem_aposta or len(depois.mesa) < len(c.mesa)


# ---------- o que se vê de uma jogada ----------

def dizer(antes: Cena, jogada) -> str:
    quem = jogada.jogador
    if jogada.tipo in ("correr", "passar"):
        return {"correr": "Corro", "passar": "Passo"}[jogada.tipo]
    falta = (antes.maior if jogada.tipo == "pagar" else jogada.valor) - antes.apostado[quem]
    if falta >= antes.fichas[quem]:
        return "Tudo!"
    if jogada.tipo == "pagar":
        return "Pago"
    return f"Aposto {jogada.valor}" if not antes.maior else f"Aumento: {jogada.valor}"


def lances(antes: Cena, jogada, depois: Cena, fim: Fim | None) -> list[Lance]:
    """Uma fala, e o que vem atrás dela. fim é None se a mão continua."""
    agora = agir(antes, jogada)
    lista = [Lance("falar", jogada.jogador, agora, dizer(antes, jogada))]
    if fim is None and depois.mesa == agora.mesa:
        return lista
    if any(agora.apostado):
        agora = replace(agora, apostado=(0,) * len(agora.apostado), maior=0)
        lista.append(Lance("juntar", None, agora))
    if fim is None:
        return [*lista, Lance("abrir", None, depois)]
    if fim.maos:
        agora = replace(agora, abertas=fim.maos)
        lista.append(Lance("mostrar", None, agora))
        for quantas in ABERTAS:
            if len(agora.mesa) < quantas:
                agora = replace(agora, mesa=fim.mesa[:quantas])
                lista.append(Lance("abrir", None, agora))
    zeros = (0,) * len(agora.fichas)
    agora = replace(agora, fichas=tuple(f + g for f, g in zip(agora.fichas, fim.ganhos)), investido=zeros, cinco=fim.cinco)
    lista.append(Lance("ganhar", None, agora, dizer_ganhos(fim), fim.ganhos))
    if fim.segue:
        if agora.fichas != tuple(f + a for f, a in zip(depois.fichas, depois.apostado)):
            lista.append(Lance("relampago", None, agora))       # uma mão em que ninguém tinha o que decidir
        lista.append(Lance("dar", None, depois))
    return lista


def dizer_ganhos(fim: Fim) -> str:
    ganhou = [(NOMES[j], g) for j, g in enumerate(fim.ganhos) if g]
    texto = " · ".join(f"{nome} +{g}" for nome, g in ganhou)
    return f"{texto}, com {fim.nome}" if fim.nome else texto


# ---------- quem está do outro lado ----------

class Apostador:
    """Um Jogador do contrato. Compara a chance dele, da aula 31, com o preço de pagar."""
    AMOSTRAS = 60

    def __init__(self, rng) -> None:
        self.rng = rng

    def escolher(self, visao, jogadas):
        from baralho.poquer import chance_de_vencer
        e, tipos = visao.extras, {}
        for j in jogadas:
            tipos.setdefault(j.tipo, []).append(j)
        rivais = sum(e["ativos"]) - 1
        chance = chance_de_vencer(list(visao.mao), list(visao.mesa["mesa"]), rivais, self.rng, self.AMOSTRAS)
        custo = min(e["maior"] - e["apostado"][visao.jogador], visao.placar[visao.jogador])
        if chance < custo / (e["pote"] + custo):
            return tipos["correr"][0]
        boa = chance > 1 / (rivais + 1) + 0.15
        if "apostar" in tipos and self.rng.random() < (0.5 if boa else 0.04):       # às vezes, um blefe
            return tipos["apostar"][-1 if chance > 0.9 else 0]
        return (tipos.get("passar") or tipos["pagar"])[0]


# ---------- a partida ----------

class RoteiroPoquer(RoteiroQueEspera):
    nomes, tempos, tipo_de_colega = NOMES, TEMPOS, Apostador
    vazia = Cena((), (False,) * 4, (), (0,) * 4, (0,) * 4, (0,) * 4)
    cena_de = staticmethod(cena)

    def nova(self, semente: int) -> None:
        self.ultima = ""                    # quem levou o último pote
        self.valor = 0                      # o número que está na régua
        super().nova(semente)

    # ---------- o que é do motor do estudante ----------
    def _fazer(self, jogada) -> None:
        antes = self.rodada[-1].depois if self.rodada else self.cena
        mesa, maos = self.motor.mesa, [tuple(m) for m in self.motor.maos]
        self.motor.jogar(jogada)
        self.final = self.motor.visao(EU)
        meio, depois = agir(antes, jogada), cena(self.final)
        fim = None
        if acabou(meio, depois, self.motor.situacao().terminou):
            fim = self._fim_da_mao(meio, tuple(mesa), maos, depois)
            self.ultima = dizer_ganhos(fim)
        else:
            depois = cena(self.final, meio)
        self.rodada += lances(antes, jogada, depois, fim)

    def _fim_da_mao(self, c: Cena, mesa: tuple, maos: list, depois: Cena) -> Fim:
        """Quem leva, com as funções das aulas 31 e 32. mesa é a lista do motor, que ele acabou de encher."""
        segue = self._segue()
        from baralho.poquer import CATEGORIAS, dividir_pote, melhor_mao, potes
        ficaram, n = disputam(c), len(c.fichas)
        ganhos = [0] * n
        if len(ficaram) == 1:
            ganhos[ficaram[0]] = sum(c.investido)
            return Fim(c.mesa, {}, tuple(ganhos), segue=segue)
        if len(mesa) < 5:                   # o motor trocou de lista: não se sabe que cartas saíram
            voltou = depois.apostado if segue else (0,) * n
            return Fim(c.mesa, {}, tuple(max(0, d + v - f) for d, v, f in zip(depois.fichas, voltou, c.fichas)), segue=segue)
        notas = {j: melhor_mao([*maos[j], *mesa]) for j in ficaram}
        for pote, quem in potes(list(c.investido), ficaram):
            topo = max(notas[j][0] for j in quem if j in notas) if quem[0] in notas else None
            levam = [j for j in quem if topo is None or notas[j][0] == topo]
            levam.sort(key=lambda j: (j - c.botao - 1) % n)     # a ficha que sobra vai para o primeiro depois do botão
            for j, parte in zip(levam, dividir_pote(pote, len(levam))):
                ganhos[j] += parte
        nota, cinco = max((notas[j] for j in ficaram), key=lambda par: par[0])
        return Fim(mesa, {j: maos[j] for j in ficaram}, tuple(ganhos), CATEGORIAS[nota[0]], tuple(cinco), segue)

    # ---------- você pode sair antes dos outros ----------
    def _fora(self) -> bool:
        v = self.final
        return v is not None and not v.placar[EU] and not v.extras["ativos"][EU]

    def _segue(self) -> bool:
        return not self._fora() and not self.motor.situacao().terminou

    def situacao(self):
        fim = self.motor.situacao()
        return replace(fim, terminou=True) if self._fora() else fim

    def opcoes(self) -> list:
        return [] if self._fora() else super().opcoes()     # sem você, o motor já espera a jogada de outra pessoa

    # ---------- a aposta ----------
    def limites(self) -> tuple[int, int] | None:
        """O mínimo e o máximo que o motor aceita agora."""
        valores = [j.valor for j in self.opcoes() if j.tipo == "apostar"]
        return (min(valores), max(valores)) if valores else None

    def puxar(self, x: float) -> None:
        if self.limites():
            self.valor = valor_em(x, *self.limites())

    def falas(self) -> list[tuple]:
        """(texto do botão, jogada). O botão diz o preço, e a aposta é a da régua."""
        c, lista, limites = self.cena, [], self.limites()
        for j in self.opcoes():
            if j.tipo == "passar":
                lista.append(("Passar", j))
            elif j.tipo == "pagar":
                custo = c.maior - c.apostado[EU]
                lista.append((f"Pagar {custo}" if custo < c.fichas[EU] else f"Pagar com tudo: {c.fichas[EU]}", j))
            elif j.tipo == "apostar" and j.valor == limites[0]:
                valor = min(limites[1], max(limites[0], self.valor))
                texto = f"Apostar {valor}" if not c.maior else f"Aumentar para {valor}"
                if valor == c.apostado[EU] + c.fichas[EU]:
                    texto = f"Apostar tudo: {valor}"
                lista.append((texto, replace(j, valor=valor)))
        correr = [("Correr", j) for j in self.opcoes() if j.tipo == "correr" and c.maior > c.apostado[EU]]
        return lista + correr               # passar é de graça: quem pode passar não precisa correr

    def jogar(self, jogada) -> None:
        self.valor = 0                      # na próxima vez, a régua começa do mínimo
        super().jogar(jogada)

    # ---------- por dentro ----------
    def _chegou_ao_fim(self) -> None:
        super()._chegou_ao_fim()
        if self.rodada:
            self.cena = self.rodada[-1].depois

    def _narrar(self, lance: Lance) -> str:
        if lance.tipo == "falar":
            return f"{NOMES[lance.quem]}: {lance.texto}"
        if lance.tipo == "abrir":
            return {3: "Flop", 4: "Turn", 5: "River"}[len(lance.depois.mesa)]
        return {"juntar": "Apostas no pote", "mostrar": "Mostrem as cartas", "ganhar": lance.texto,
                "relampago": "Mais uma mão, sem apostas", "dar": "Cartas novas"}[lance.tipo]

    def _resultado(self, fim) -> str:
        return "Você levou tudo" if EU in fim.vencedores else "Acabaram as fichas"

    def _contar(self, fim) -> None:
        self.vitorias["você"] += EU in fim.vencedores
