"""A janela de verdade, com cliques de mentira. Precisa do Pygame e do motor pronto: aula 06 (21), aula 10 (Paciência), aula 13 (Burro), aula 18 (Cacheta), aula 21 (Escopa), aula 25 (Buraco), aula 28 (Truco) e aula 32 (Pôquer)."""
import importlib
import os
import random
import sys
from pathlib import Path

import pytest

GUI = Path(__file__).resolve().parents[2] / "gui"


def test_cem_partidas_so_com_cliques():
    pytest.importorskip("pygame")
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    sys.path.insert(0, str(GUI))
    from revisao import faltas
    if faltas():
        pytest.skip("o motor do 21 ainda não está pronto")
    jogar_partidas(100)


def jogar_partidas(quantas):
    janela = importlib.import_module("janela")
    from baralho.vinte_e_um import VinteEUm
    j = janela.Janela(lambda semente: VinteEUm(semente=semente), 1)
    rng, agora, fins, limite = random.Random(7), 0.0, 0, quantas * 200
    while fins < quantas:
        limite -= 1
        assert limite, "as partidas não acabam"
        agora += rng.choice([0.016, 0.3, 0.5])
        j.quadro(agora)
        assert j.roteiro.erro == ""
        if j.roteiro.ocupada and rng.random() < 0.8:
            continue
        botoes = [b for b in j.botoes if b[1] != "Outro jogo"]
        if botoes:
            j.clicar(rng.choice(botoes)[0].center)
        else:
            j.clicar((5, 5))
        fins = sum(j.roteiro.vitorias.values())
    return j


def test_paciencia_so_com_o_mouse():
    pytest.importorskip("pygame")
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    sys.path.insert(0, str(GUI))
    from revisao import faltas
    if faltas(jogo="Paciência"):
        pytest.skip("o motor da Paciência ainda não está pronto")
    arrastar_partidas(20, 120)
    assert vencer(VENCIDA).roteiro.frase() == "Você venceu"


VENCIDA = 95        # uma partida que escolher() vence em 102 jogadas, comprando uma carta por vez


def escolher(motor):
    """Uma pessoa sem pressa: fundação, coluna que abre carta, descarte na coluna, e só então a compra."""
    mesa = motor.visao(0).mesa

    def nota(j):
        if j.tipo != "mover":
            return 1 if j.tipo == "comprar" else -1
        if j.destino.startswith("fundacao-"):
            return 4
        if j.origem.startswith("coluna-"):
            lugar = mesa[j.origem].index(j.cartas[0])
            return 3 if lugar and mesa[j.origem][lugar - 1] is None else -1
        return 2 if j.origem == "descarte" else -1
    return max(motor.jogadas_legais(), key=nota)


def vencer(semente):
    """Joga a partida inteira com o mouse: um clique ou um arrasto por jogada."""
    janela = importlib.import_module("janela")
    from arrasto import arrumar
    from mesa_paciencia import JanelaPaciencia
    j = JanelaPaciencia(janela.criar_paciencia("uma-a-uma"), semente)
    r, agora = j.roteiro, 0.0
    for _ in range(600):
        while r.ocupada or r.voo:
            agora += 0.05
            j.quadro(agora)
        if r.motor.situacao().terminou:
            break
        jogada, itens = escolher(r.motor), arrumar(r.cartas)
        if jogada.tipo == "comprar":
            j.clicar((itens[0].x + 5, itens[0].y + 5))
            continue
        de = next((i.x + 8, i.y + 8) for i in itens if i.carta == jogada.cartas[0])
        ate = [(i.x + 8, i.y + 8) for i in itens if i.monte == jogada.destino][-1]
        j.clicar(de)
        j.soltar(de if jogada.destino.startswith("fundacao-") else ate)
        assert r.motor.historico[-1] == jogada
    assert r.placar == {0: 52} and r.vitorias["você"] == 1
    return j


def arrastar_partidas(quantas, jogadas):
    """Sorteia gestos: arrasta uma jogada legal, solta em qualquer lugar, clica, compra, desfaz.
    No fim de cada gesto, a mesa mostrada tem de ser a do motor."""
    janela = importlib.import_module("janela")
    from arrasto import arrumar
    from mesa_paciencia import JanelaPaciencia
    from roteiro import montes
    j = JanelaPaciencia(janela.criar_paciencia("padrao"), 1)
    rng, agora, feitas = random.Random(7), 0.0, 0
    for semente in range(quantas):
        j.roteiro.nova(semente)
        r = j.roteiro
        for _ in range(jogadas):
            certas = montes(r.final)                # como a mesa vai ficar: o clique pode vir antes
            itens = {(i.monte, i.lugar): (i.x + 8, i.y + 8) for i in arrumar(certas)}
            movimentos = [m for m in r.opcoes() if m.tipo == "mover"]
            antes, gesto = len(r.motor.historico), rng.random()
            if movimentos and gesto < 0.6:
                m = rng.choice(movimentos)
                de = next((i.x + 8, i.y + 8) for i in arrumar(certas) if i.carta == m.cartas[0])
                ate = [p for (monte, _), p in itens.items() if monte == m.destino][-1]
                j.clicar(de)
                assert m.destino in r.destinos()
                j.arrastar(((de[0] + ate[0]) // 2, (de[1] + ate[1]) // 2))
                agora += 0.016
                j.quadro(agora)
                assert len(r.motor.historico) == antes
                j.soltar(ate)
                assert r.motor.historico[-1] == m and len(r.motor.historico) == antes + 1
                feitas += 1
            elif gesto < 0.7:
                j.clicar((rng.randrange(1120), rng.randrange(640)))     # sem acertar "Outro jogo"
                j.arrastar((rng.randrange(1120), rng.randrange(700)))
                j.soltar((rng.randrange(1120), rng.randrange(700)))
            elif gesto < 0.75:
                r.desfazer()
            else:
                j.clicar(itens["monte", -1])
            r = j.roteiro
            for _ in range(rng.choice([0, 1, 8])):
                agora += 0.13
                j.quadro(agora)
            assert r.erro == ""
            if not r.ocupada:
                visao = r.motor.visao(0)
                assert {m: tuple(cs) for m, cs in r.cartas.items() if m != "mão"} == visao.mesa
    assert feitas > quantas * 10


def test_a_troca_de_jogo_usa_a_mesma_janela():
    pygame = pytest.importorskip("pygame")
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    sys.path.insert(0, str(GUI))
    janela = importlib.import_module("janela")
    from mesa_paciencia import JanelaPaciencia
    vinte_e_um = janela.Janela(janela.criar_21("padrao"), 1)
    vinte_e_um.quadro(100.0)
    vinte_e_um.roteiro.apressar()
    vinte_e_um.quadro(100.1)
    vinte_e_um.clicar(botao(vinte_e_um, "Outro jogo"))
    vinte_e_um.clicar(botao(vinte_e_um, "Voltar"))
    vinte_e_um.clicar(botao(vinte_e_um, "Outro jogo"))
    pygame.event.clear()
    pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=botao(vinte_e_um, "Paciência")))
    assert vinte_e_um.rodar() is True and vinte_e_um.outro == "Paciência"
    paciencia = JanelaPaciencia(janela.criar_paciencia("padrao"), 1)
    assert paciencia.tela is vinte_e_um.tela
    paciencia.quadro(200.0)
    paciencia.clicar(botao(paciencia, "Outro jogo"))
    assert [texto for _, texto, _ in paciencia.botoes] == ["21", "Burro", "Escopa", "Cacheta", "Buraco", "Truco", "Pôquer", "Voltar"]


def botao(janela, texto):
    return next(ret.center for ret, t, _ in janela.botoes if t == texto)


def test_burro_so_com_cliques():
    pytest.importorskip("pygame")
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    sys.path.insert(0, str(GUI))
    from revisao import faltas
    if faltas(jogo="Burro"):
        pytest.skip("o motor do Burro ainda não está pronto")
    for regra in ("padrao", "compra-uma"):
        jogar_burro(regra, 25)


def jogar_burro(regra, quantas):
    """Partidas inteiras com três colegas. Em toda cena, as cartas somam 52, e nada secreto aparece."""
    janela = importlib.import_module("janela")
    from arrasto import LARGA
    from mesa_burro import JanelaBurro
    from rodada import MONTE, cena
    j = JanelaBurro(janela.criar_burro(regra), 1)
    rng, agora = random.Random(7), 0.0
    for semente in range(quantas):
        j.roteiro.nova(semente)
        r = j.roteiro
        for _ in range(2000):
            agora += rng.choice([0.05, 0.4, 0.8])
            j.quadro(agora)
            assert r.erro == ""
            if r.ocupada:
                if rng.random() < 0.1:
                    feitas = len(r.motor.historico)
                    segue = r.so_comprando
                    j.clicar((5, 5))
                    assert not r.ocupada and len(r.motor.historico) == feitas or segue
                continue
            assert r.cena == cena(r.motor.visao(0))
            if r.motor.situacao().terminou:
                break
            opcoes = r.opcoes()
            assert opcoes and r.motor.vez() == 0
            cartas = [i for i in j._minha_mao() if i.carta in [o.cartas[0] for o in opcoes if o.cartas]]
            feitas = len(r.motor.historico)
            if cartas:
                item = rng.choice(cartas)
                j.clicar((item.x + 5, item.y + 5))
                assert r.motor.historico[feitas].cartas == (item.carta,)
            elif opcoes[0].tipo == "comprar":
                j.clicar((MONTE[0] + LARGA // 2, MONTE[1] + 50))
                assert r.motor.historico[feitas].tipo == "comprar"
            else:
                j.clicar(botao(j, "Passar"))
                assert r.motor.historico[feitas].tipo == "passar"
            for lance in r.rodada:
                c = lance.depois
                assert len(c.mao) + sum(c.outros) + len(c.vaza) + c.monte + c.fora == 52
                assert lance.tipo != "comprar" or (lance.carta is None) == (lance.quem != 0)
        else:
            raise AssertionError("a partida não acaba")
    assert r.vitorias["partidas"] == quantas


def test_escopa_so_com_cliques():
    pytest.importorskip("pygame")
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    sys.path.insert(0, str(GUI))
    from revisao import faltas
    if faltas(jogo="Escopa"):
        pytest.skip("o motor da Escopa ainda não está pronto")
    for regra in ("padrao", "a-21"):
        jogar_escopa(regra, 12)


def jogar_escopa(regra, quantas):
    """Partidas inteiras contra a Carla. Em toda cena, as cartas somam 40; escolher não chega ao motor."""
    janela = importlib.import_module("janela")
    from captura import cena
    from mesa_escopa import JanelaEscopa
    j = JanelaEscopa(janela.criar_escopa(regra), 1)
    rng, agora, vistos = random.Random(7), 0.0, set()
    for semente in range(quantas):
        j.roteiro.nova(semente)
        r = j.roteiro
        for _ in range(8000):
            agora += rng.choice([0.4, 0.8, 1.7])
            j.quadro(agora)
            assert r.erro == ""
            if r.ocupada:
                if rng.random() < 0.3:
                    feitas = len(r.motor.historico)
                    j.clicar((400, 300))
                    assert not r.ocupada and len(r.motor.historico) == feitas
                continue
            assert r.cena == cena(r.motor.visao(0))
            if r.motor.situacao().terminou:
                break
            assert r.motor.vez() == 0 and not r.escolhidas
            jogada, feitas = rng.choice(r.opcoes()), len(r.motor.historico)
            ordem = rng.sample(jogada.cartas, len(jogada.cartas))       # tanto faz por qual carta começar
            for i, carta in enumerate(ordem if len(ordem) > 1 else ordem * 2):
                assert len(r.motor.historico) == feitas and len(r.escolhidas) == i
                clicar_carta(j, carta, por_botao=len(ordem) == 1 and i == 1 and semente % 2)
            assert set(r.motor.historico[feitas].cartas) == set(jogada.cartas)
            assert r.motor.historico[feitas].cartas[0] == jogada.cartas[0]
            for lance in r.rodada:
                c = lance.depois
                vistos.add((lance.tipo, lance.escopa))
                assert len(c.mao) + sum(c.outros) + len(c.mesa) + c.monte + sum(c.pilhas) == 40
        else:
            raise AssertionError("a partida não acaba")
    assert r.vitorias["partidas"] == quantas == r.vitorias["você"] + r.vitorias["carla"]
    assert vistos == {("jogar", False), ("levar", False), ("levar", True), ("fechar", False), ("dar", False)}


def clicar_carta(j, carta, por_botao=False):
    if por_botao:
        return j.clicar(botao(j, "Deixar na mesa"))
    item = next(i for i in j._cartas() if i.carta == carta)
    j.clicar((item.x + 5, item.y + 60))


def test_cacheta_so_com_o_mouse():
    pytest.importorskip("pygame")
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    sys.path.insert(0, str(GUI))
    from revisao import faltas
    if faltas(jogo="Cacheta"):
        pytest.skip("o motor da Cacheta ainda não está pronto")
    for regra, total in (("padrao", 104), ("dez-cartas", 104), ("com-coringas", 106)):
        jogar_cacheta(regra, total, 8)


def jogar_cacheta(regra, total, quantas):
    """Partidas inteiras contra a Ana e a Carla. A mão muda de ordem o tempo todo, também na vez delas,
    e tem sempre as cartas que o motor diz. Quem joga por você é uma quarta colega."""
    janela = importlib.import_module("janela")
    from arrumacao import LIXO, MONTE, Colega, cena, por_naipe
    from mesa_cacheta import JanelaCacheta
    j = JanelaCacheta(janela.criar_cacheta(regra), 1)
    rng, agora, fins, mudou = random.Random(7), 0.0, set(), 0
    eu = Colega(rng, j.roteiro.eh_jogo)
    for semente in range(quantas):
        j.roteiro.nova(semente)
        r = j.roteiro
        for _ in range(8000):
            agora += rng.choice([0.2, 0.45, 0.9])
            j.quadro(agora)
            assert r.erro == ""
            assert sorted(map(por_naipe, r.mostrada().mao)) == sorted(por_naipe(p.carta) for p in r.minha())
            if r.minha() and rng.random() < 0.3:        # muda uma carta de lugar
                ordem, feitas = list(r.minha()), len(r.motor.historico)
                (de, x, y), (ate, x2, y2) = rng.choice(r.na_mao()), rng.choice(r.na_mao())
                j.clicar((x + 5, y + 60))
                assert r.pega.posta is de
                j.arrastar((x2 + 8, y2 + 50))
                j.soltar((x2 + 5, y2 + 60))
                assert set(r.minha()) == set(ordem) and len(r.motor.historico) == feitas
                assert abs(r.minha().index(de) - ordem.index(ate)) <= r.ocupada      # a compra no ar aperta as outras
                mudou += r.ocupada and de is not ate
            if r.ocupada:
                if rng.random() < 0.2:
                    j.clicar((5, 5))
                    assert not r.ocupada
                continue
            if r.motor.situacao().terminou:
                break
            assert r.cena == cena(r.motor.visao(0)) and r.motor.vez() == 0
            r.escolhida = None
            jogada, feitas = eu.escolher(r.motor.visao(0), r.opcoes()), len(r.motor.historico)
            if jogada.tipo == "comprar":
                canto = MONTE if jogada.origem == "monte" else LIXO
                j.clicar((canto[0] + 50, canto[1] + 50))
            else:
                posta, x, y = next(i for i in reversed(r.na_mao()) if i[0].carta == jogada.cartas[0])
                j.clicar((x + 5, y + 60))
                if jogada.tipo == "descartar" and semente % 2:
                    j.arrastar((400, 400))
                    j.soltar((LIXO[0] + 50, LIXO[1] + 60))
                else:
                    j.soltar((x + 5, y + 60))
                    assert r.escolhida is posta
                    j.clicar(botao(j, jogada.tipo.capitalize()))
                assert posta not in r.ordem
            assert r.motor.historico[feitas] == jogada
            for lance in r.rodada:
                c = lance.depois
                assert len(c.mao) + sum(c.outros) + c.monte + len(c.lixo) + sum(map(len, c.mostra)) == total
                if lance.tipo == "comprar" and lance.quem:
                    assert (lance.carta is None) == (lance.origem == "monte")
        else:
            raise AssertionError("a partida não acaba")
        fins.add(r.motor.situacao().vencedores)
        if r.motor.situacao().vencedores:
            assert len(r.cena.mostra) == 3 and all(r.eh_jogo(list(jogo)) for jogo in r.cena.mostra)
    assert r.vitorias["partidas"] == quantas and len(fins) > 1 and mudou > 5


def test_buraco_so_com_o_mouse():
    pytest.importorskip("pygame")
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    sys.path.insert(0, str(GUI))
    from revisao import faltas
    if faltas(jogo="Buraco"):
        pytest.skip("o motor do Buraco ainda não está pronto")
    for regra in ("padrao", "aberto"):
        jogar_buraco(regra, 2)


def juntar(motor, jogada):
    """Se dá, um jogo maior que os da lista: a jogada com mais uma carta da mão."""
    from dataclasses import replace
    resto = list(motor.visao(0).mao)
    for carta in jogada.cartas:
        resto.remove(carta)
    maiores = [replace(jogada, cartas=(*jogada.cartas, x)) for x in resto if x.valor not in ("2", "*")]
    return next((m for m in maiores if motor.eh_legal(m)), jogada)


def jogar_buraco(regra, quantas):
    """Partidas inteiras até 3.000, ao lado da Carla. Em cada parada, as 108 cartas estão na mesa."""
    janela = importlib.import_module("janela")
    from arrumacao import por_naipe
    from mesa_buraco import JanelaBuraco
    from tentativa import LIXO, MONTE, Colega, arrumar_jogos, cena
    j = JanelaBuraco(janela.criar_buraco(regra), 1)
    rng, agora, vistos, fora_da_lista = random.Random(7), 0.0, set(), 0
    eu = Colega(rng)

    def tocar(ponto):
        j.clicar(ponto)
        j.soltar(ponto)

    for semente in range(quantas):
        j.roteiro.nova(semente)
        r = j.roteiro
        for _ in range(20_000):
            agora += rng.choice([0.3, 0.7, 1.5])
            j.quadro(agora)
            assert r.erro == ""
            assert sorted(map(por_naipe, r.mostrada().mao)) == sorted(por_naipe(p.carta) for p in r.minha())
            if r.ocupada:
                if rng.random() < 0.3:
                    j.clicar((400, 530))
                    assert not r.ocupada
                continue
            c = r.cena
            certa = cena(r.motor.visao(0))
            assert c == certa
            if r.motor.situacao().terminou:
                break
            assert r.motor.vez() == 0
            if rng.random() < 0.2:
                r.arrumar_por(por_naipe)
            legais = r.motor.jogadas_legais()
            jogada, feitas = eu.escolher(r.motor.visao(0), legais), len(r.motor.historico)
            if jogada.tipo in ("baixar", "comprar") and jogada.cartas:
                jogada = juntar(r.motor, jogada)
                fora_da_lista += jogada not in legais
            saem, na_mao = [], list(r.na_mao())
            for carta in jogada.cartas:
                saem.append(next(i for i in reversed(na_mao) if i[0].carta == carta))
                na_mao.remove(saem[-1])
            largar = len(saem) == 1 and rng.random() < 0.5
            alvo = (LIXO[0] + 20, LIXO[1] + 30)
            if jogada.destino.startswith("jogo-"):
                item = [i for i in arrumar_jogos(c.jogos[0], 0) if f"jogo-0-{i.jogo}" == jogada.destino][-1]
                alvo = (item.x + 30, item.y + 40)
            elif jogada.origem == "monte":
                alvo = (MONTE[0] + 20, MONTE[1] + 30)
            if largar:
                _, x, y = saem[0]
                j.clicar((x + 5, y + 60))
                j.arrastar((400, 400))
                j.soltar((alvo[0] - 45, alvo[1] - 10))
            else:
                for _, x, y in saem:
                    tocar((x + 5, y + 60))
                assert [p.carta for p in r.escolhidas] == list(jogada.cartas)
                tocar(botao(j, "Abaixar um jogo") if jogada.tipo == "baixar" else alvo)
            feita = r.motor.historico[feitas]
            assert (feita.tipo, feita.origem, feita.destino) == (jogada.tipo, jogada.origem, jogada.destino), r.aviso
            assert sorted(map(str, feita.cartas)) == sorted(map(str, jogada.cartas))
            for lance in r.rodada:
                c = lance.depois
                vistos.add(lance.tipo)
                na_mesa = sum(len(jogo) for dupla in c.jogos for jogo in dupla)
                assert len(c.mao) + sum(c.outros) + c.monte + len(c.lixo) + 11 * c.mortos + na_mesa == 108
        else:
            raise AssertionError("a partida não acaba")
    assert r.vitorias["partidas"] == quantas == r.vitorias["nós"] + r.vitorias["eles"]
    assert vistos >= {"comprar", "baixar", "acrescentar", "descartar", "bater", "morto", "fechar", "dar"} and fora_da_lista


def test_truco_so_com_o_mouse():
    pytest.importorskip("pygame")
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    sys.path.insert(0, str(GUI))
    from revisao import faltas
    if faltas(jogo="Truco"):
        pytest.skip("o motor do Truco ainda não está pronto")
    vistos = set()
    for regra in ("padrao", "mao-vale-2", "paulista"):
        vistos |= jogar_truco(regra, 6)
    assert vistos >= {"jogar", "recolher", "pontos", "dar", "Aceito", "Corro", "Jogamos", "Truco!", "Seis!", "Nove!", "Doze!"}


def jogar_truco(regra, quantas):
    """Partidas inteiras até 12, ao lado da Carla. Em cada parada, as 40 cartas estão na mesa.
    Um clique num botão de falar, antes do respiro, não vale."""
    janela = importlib.import_module("janela")
    from conversa import RESPIRO, cena
    from mesa_truco import JanelaTruco
    j = JanelaTruco(janela.criar_truco(regra), 1)
    rng, agora, vistos, cedo = random.Random(7), 0.0, set(), 0
    for semente in range(quantas):
        j.roteiro.nova(semente)
        r = j.roteiro
        for _ in range(20_000):
            agora += rng.choice([0.1, 0.4, 1.5])
            j.quadro(agora)
            assert r.erro == ""
            if r.ocupada:
                if rng.random() < 0.3:
                    j.clicar((5, 5))
                    assert not r.ocupada
                continue
            assert r.cena == cena(r.motor.visao(0))
            if r.motor.situacao().terminou:
                break
            assert r.motor.vez() == 0
            feitas = len(r.motor.historico)
            jogada = rng.choice(r.motor.jogadas_legais())
            if jogada.tipo == "jogar":
                item = next(i for i in j._minha_mao() if i.carta == jogada.cartas[0])
                j.clicar((item.x + 5, item.y + 60))
            else:
                k = [f[1] for f in r.falas()].index(jogada)
                if not r.pronta:
                    cedo += 1
                    j.clicar(j.botoes[k][0].center)
                    j.teclar(str(k + 1))
                    assert len(r.motor.historico) == feitas and not r.ocupada
                    agora += RESPIRO + 0.01
                    j.quadro(agora)
                j.clicar(j.botoes[k][0].center)
            assert r.motor.historico[feitas] == jogada
            j.quadro(agora)
            for lance in r.rodada:
                c = lance.depois
                vistos.add(lance.texto or lance.tipo)
                assert len(c.mao) + sum(c.outros) + len(c.vaza) + 4 * len(c.feitas) + c.monte + len(c.vira) == 40
        else:
            raise AssertionError("a partida não acaba")
    assert r.vitorias["partidas"] == quantas == r.vitorias["nós"] + r.vitorias["eles"] and cedo
    return vistos


def test_poquer_so_com_o_mouse():
    pytest.importorskip("pygame")
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    sys.path.insert(0, str(GUI))
    from revisao import faltas
    if faltas(jogo="Pôquer"):
        pytest.skip("o motor do Pôquer ainda não está pronto")
    vistos = jogar_poquer("padrao", 6) | jogar_poquer("limite-fixo", 2)
    assert vistos >= {"falar", "juntar", "abrir", "mostrar", "ganhar", "dar", "Corro", "Passo", "Pago", "Tudo!"}


def jogar_poquer(regra, quantas):
    """Partidas até você ficar sem fichas ou com todas. Em cada lance, as 4.000 fichas estão na mesa, e nenhuma
    carta aparece duas vezes. A aposta sai da régua, puxada com o mouse."""
    janela = importlib.import_module("janela")
    from aposta import REGUA, REGUA_Y
    from conversa import RESPIRO
    from mesa_poquer import JanelaPoquer
    j = JanelaPoquer(janela.criar_poquer(regra), 1)
    rng, agora, vistos, puxou = random.Random(7), 0.0, set(), 0
    for semente in range(quantas):
        j.roteiro.nova(semente)
        r = j.roteiro
        for _ in range(20_000):
            agora += rng.choice([0.4, 1.5, 2.5])
            j.quadro(agora)
            assert r.erro == ""
            if r.ocupada:
                if rng.random() < 0.3:
                    j.clicar((5, 5))
                    assert not r.ocupada
                continue
            if r.situacao().terminou:
                assert r.falas() == [] and 0 in (r.cena.fichas[0], 4000 - r.cena.fichas[0])
                break
            v, c = r.motor.visao(0), r.cena
            assert r.motor.vez() == 0
            assert (c.mao, c.mesa, c.apostado, c.ativos) == (v.mao, v.mesa["mesa"], v.extras["apostado"], v.extras["ativos"])
            assert c.fichas == tuple(v.placar.values()) and c.pote + sum(c.apostado) == v.extras["pote"]
            feitas = len(r.motor.historico)
            k = rng.choices(range(len(r.falas())), [6, 2, 2][:len(r.falas())])[0]
            if r.falas()[k][1].tipo == "apostar" and r.limites()[0] < r.limites()[1] and rng.random() < 0.5:
                j.clicar((REGUA[0], REGUA_Y))
                j.arrastar((rng.randrange(*REGUA), REGUA_Y + 60))       # a mão treme: só o x conta
                j.soltar((REGUA[1], REGUA_Y))
                antes = r.valor
                j.arrastar((REGUA[1], REGUA_Y))                         # botão solto: a régua não anda
                assert r.valor == antes and r.limites()[0] <= antes <= r.limites()[1]
                puxou += 1
            jogada = r.falas()[k][1]
            if not r.pronta:
                j.clicar(j.botoes[k][0].center)
                assert len(r.motor.historico) == feitas
                agora += RESPIRO + 0.01
                j.quadro(agora)
            j.clicar(j.botoes[k][0].center)
            assert r.motor.historico[feitas] == jogada
            j.quadro(agora)
            for lance in r.rodada:
                c = lance.depois
                vistos |= {lance.tipo, lance.texto}
                assert sum(c.fichas) + sum(c.investido) == 4000
                cartas = [*c.mesa, *c.mao, *(carta for quem, mao in c.abertas.items() if quem for carta in mao)]
                assert len(cartas) == len(set(cartas))
        else:
            raise AssertionError("a partida não acaba")
    assert r.vitorias["partidas"] == quantas and (puxou or regra == "limite-fixo")
    return vistos
