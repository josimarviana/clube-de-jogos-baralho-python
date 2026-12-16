"""Carrega o Baralho do Clube no Pygame.

    from carregar import carregar, catalogo
    imagens = carregar(largura=120)        # {"7♥": Surface, ..., "*": Surface, "verso": Surface}
    tela.blit(imagens[str(carta)], (x, y))  # str(Carta) do contrato: "7♥", "10♠", "*"
    catalogo()["7♣"]["conceito"]            # "Deque"

O kit é só a "pele" das cartas: o motor e o contrato não mudam.
As imagens vêm de png-2x/ e são reduzidas com smoothscale para a largura pedida (a altura segue a proporção 63 x 88 mm).
"""
from __future__ import annotations

import json
from pathlib import Path

PASTA = Path(__file__).resolve().parent


def catalogo(pasta: Path | str = PASTA) -> dict[str, dict]:
    """As cartas do baralho.json, pela notação do contrato ("7♥"). O coringa é "*" (o primeiro dos dois)."""
    dados = json.loads((Path(pasta) / "baralho.json").read_text(encoding="utf-8"))
    cartas: dict[str, dict] = {}
    for c in dados["cartas"]:
        cartas.setdefault(c["carta"], c)
    return cartas


def carregar(largura: int | None = None, pasta: Path | str = PASTA, coringa: int = 1):
    """Surfaces do Pygame para as 52 cartas, o coringa ("*") e o verso ("verso").

    Chame depois de pygame.display.set_mode (convert_alpha precisa da tela).
    coringa: 1 (vermelho) ou 2 (preto).
    """
    import pygame

    pasta = Path(pasta)
    dados = json.loads((pasta / "baralho.json").read_text(encoding="utf-8"))
    arquivos = {c["carta"]: c["arquivo"] for c in dados["cartas"] if c["carta"] != "*"}
    arquivos["*"] = f"coringa-{coringa}"
    arquivos["verso"] = dados["verso"]
    imagens = {}
    for chave, nome in arquivos.items():
        img = pygame.image.load(str(pasta / "png-2x" / f"{nome}.png"))
        if pygame.display.get_surface() is not None:
            img = img.convert_alpha()
        if largura:
            altura = round(largura * 88 / 63)
            img = pygame.transform.smoothscale(img, (largura, altura))
        imagens[chave] = img
    return imagens


if __name__ == "__main__":  # python3 carregar.py: abre uma mesa com as 54 cartas
    import pygame

    pygame.init()
    tela = pygame.display.set_mode((13 * 92 + 20, 5 * 128 + 20))
    pygame.display.set_caption("Baralho do Clube")
    imgs = carregar(largura=86)
    ordem = [k for k in imgs if k not in ("*", "verso")] + ["*", "verso"]
    tela.fill((15, 90, 68))
    for i, k in enumerate(ordem):
        tela.blit(imgs[k], (10 + (i % 13) * 92, 10 + (i // 13) * 128))
    pygame.display.flip()
    while all(e.type != pygame.QUIT for e in [pygame.event.wait()]):
        pass
    pygame.quit()
