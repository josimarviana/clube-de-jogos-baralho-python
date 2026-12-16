"""Texto em SVG como contorno (path), para a carta não depender de fonte instalada."""
import os

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

PASTA = os.environ.get("FONTES", os.path.join(os.path.dirname(__file__), "fontes"))
_cache: dict = {}


def _fonte(nome):
    if nome not in _cache:
        f = TTFont(os.path.join(PASTA, nome + ".ttf"))
        _cache[nome] = (f, f.getGlyphSet(), f.getBestCmap(), f["hmtx"], f["head"].unitsPerEm)
    return _cache[nome]


def largura(txt, nome, tam):
    f, gs, cmap, hmtx, upm = _fonte(nome)
    return sum(hmtx[cmap.get(ord(ch), ".notdef")][0] for ch in txt) * tam / upm


def caminho(txt, nome, tam, x, y, ancora="middle"):
    """d do path do texto, com a linha de base em y."""
    f, gs, cmap, hmtx, upm = _fonte(nome)
    w = largura(txt, nome, tam)
    x0 = x - w / 2 if ancora == "middle" else x - w if ancora == "end" else x
    k = tam / upm
    pen = SVGPathPen(gs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    cx = 0
    for ch in txt:
        g = cmap.get(ord(ch), ".notdef")
        tp = TransformPen(pen, (k, 0, 0, -k, x0 + cx * k, y))
        gs[g].draw(tp)
        cx += hmtx[g][0]
    return pen.getCommands()


def texto(txt, nome, tam, x, y, cor, ancora="middle", maxw=None, minimo=9):
    """<path> do texto; encolhe até caber em maxw."""
    if maxw:
        while tam > minimo and largura(txt, nome, tam) > maxw:
            tam -= 0.5
    d = caminho(txt, nome, tam, x, y, ancora)
    return f'<path d="{d}" fill="{cor}"/>', tam
