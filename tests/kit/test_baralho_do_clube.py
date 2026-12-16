"""O kit do Baralho do Clube (assets/baralho-do-clube) está completo e bate com o contrato."""
import json
import struct
from pathlib import Path

import pytest
from contrato import VALORES, Carta, Naipe

KIT = Path(__file__).resolve().parents[2] / "assets" / "baralho-do-clube"
DADOS = json.loads((KIT / "baralho.json").read_text(encoding="utf-8"))
CARTAS = DADOS["cartas"]


def tamanho_png(caminho: Path) -> tuple[int, int]:
    cabecalho = caminho.read_bytes()[:24]
    assert cabecalho[:8] == b"\x89PNG\r\n\x1a\n", f"{caminho.name} não é PNG"
    return struct.unpack(">II", cabecalho[16:24])


def test_tem_as_52_cartas_do_contrato_e_dois_coringas():
    notacoes = [c["carta"] for c in CARTAS if c["carta"] != "*"]
    esperadas = {str(Carta(v, n)) for n in Naipe for v in VALORES}
    assert len(notacoes) == 52
    assert set(notacoes) == esperadas
    assert sum(c["carta"] == "*" for c in CARTAS) == 2


def test_cada_notacao_volta_para_a_mesma_carta():
    for c in CARTAS:
        assert str(Carta.de_texto(c["carta"])) == c["carta"]


def test_um_tema_por_naipe():
    temas = {c["naipe"]: c["tema"] for c in CARTAS if c["naipe"]}
    assert temas == {"♠": "algoritmos", "♥": "orientação a objetos",
                     "♣": "estruturas de dados", "♦": "engenharia de software"}


@pytest.mark.parametrize("campo", ["conceito", "titulo", "frase", "codigo", "linguagem", "icone", "arquivo"])
def test_campos_preenchidos(campo):
    assert all(c[campo] for c in CARTAS), campo


def test_conceitos_nao_se_repetem():
    conceitos = [c["conceito"] for c in CARTAS if c["carta"] != "*"]
    assert len(set(conceitos)) == 52


def test_dificuldade_segue_o_valor():
    for c in CARTAS:
        if c["carta"] == "*":
            assert c["dificuldade"] is None
            continue
        i = VALORES.index(c["valor"])
        assert c["dificuldade"] == (1 if i <= 3 else 2 if i <= 7 else 3)


@pytest.mark.parametrize("pasta, tam", [("png", (250, 350)), ("png-2x", (500, 700))])
def test_imagens_existem_no_tamanho_certo(pasta, tam):
    for nome in [c["arquivo"] for c in CARTAS] + [DADOS["verso"]]:
        assert (KIT / "svg" / f"{nome}.svg").exists(), nome
        assert tamanho_png(KIT / pasta / f"{nome}.png") == tam, nome


def test_svg_nao_depende_de_fonte():
    for svg in (KIT / "svg").glob("*.svg"):
        assert "<text" not in svg.read_text(encoding="utf-8"), svg.name


def test_carrega_no_pygame():
    pygame = pytest.importorskip("pygame")
    import importlib.util
    spec = importlib.util.spec_from_file_location("carregar", KIT / "carregar.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    imgs = mod.carregar(largura=63)
    assert len(imgs) == 54  # 52 + coringa + verso
    assert imgs["7♥"].get_size() == (63, 88)
    assert mod.catalogo()["7♣"]["conceito"] == "Deque"
