"""PNG de cada carta (1x e 2x, fundo transparente fora dos cantos), folha de conferência e PDF para imprimir.

Uso: python3 renderizar.py <pasta-do-kit>   (depois de gerar.py)
Precisa do Playwright com Chromium.
"""
import glob
import json
import os
import sys

from playwright.sync_api import sync_playwright


def pagina_pdf(kit, cartas):
    """A4 retrato, 3 x 3 cartas de 63 x 88 mm com marcas de corte; depois do bloco de frentes, os versos espelhados."""
    svgs = {c: open(os.path.join(kit, "svg", c + ".svg")).read() for c in cartas + ["verso"]}
    css = """@page{size:A4;margin:0}body{margin:0}
.f{width:210mm;height:297mm;display:grid;grid-template-columns:repeat(3,63mm);grid-auto-rows:88mm;
justify-content:center;align-content:center;page-break-after:always;position:relative}
.f>div{position:relative;width:63mm;height:88mm}.f svg{width:63mm;height:88mm;display:block}
.m{position:absolute;background:#999}
.capa{display:flex;flex-direction:column;justify-content:center;padding:0 25mm;font:12pt sans-serif;page-break-after:always;height:297mm;box-sizing:border-box}"""
    blocos = []
    marcas = ""
    for x in (0, 1, 2, 3):
        for y in (0, 1, 2, 3):
            px, py = 10.5 + x * 63, 16.5 + y * 88
            marcas += f'<i class="m" style="left:{px - 0.1}mm;top:{py - 6}mm;width:.2mm;height:3mm"></i>'
            marcas += f'<i class="m" style="left:{px - 6}mm;top:{py - 0.1}mm;width:3mm;height:.2mm"></i>'
    for i in range(0, len(cartas), 9):
        grupo = cartas[i:i + 9]
        frente = "".join(f"<div>{svgs[c]}</div>" for c in grupo)
        blocos.append(f'<section class="f">{frente}{marcas}</section>')
        # verso: mesma grade, linhas espelhadas para frente e verso baterem na impressão em duplex (borda longa)
        n = len(grupo)
        versos = []
        for lin in range((n + 2) // 3):
            linha = [svgs["verso"] if lin * 3 + j < n else "" for j in range(3)]
            versos += linha[::-1]
        blocos.append('<section class="f">' + "".join(f"<div>{v}</div>" for v in versos) + marcas + "</section>")
    capa = ('<section class="capa"><h1 style="font-size:26pt;margin:0 0 6mm">Baralho do Clube</h1>'
            "<p>Clube de Jogos do Córrego Rico · Estruturas de Dados em Python</p>"
            "<p>54 cartas (52 + 2 coringas) em 63 × 88 mm. Imprima em A4, papel de 240 g ou mais, em tamanho real (100%, sem ajustar à página), "
            "frente e verso virando pela borda longa. Esta capa ocupa a primeira folha, com o verso em branco. Corte pelas marcas cinzas.</p>"
            "<p>♠ algoritmos · ♥ orientação a objetos · ♣ estruturas de dados · ♦ engenharia de software</p>"
            "<p>Texto e arte: Josimar Viana Silva, licença CC BY 4.0.</p></section>"
            # página em branco: a capa fica sozinha na primeira folha e cada frente cai no verso certo em duplex
            '<section class="capa"></section>')
    return f"<!DOCTYPE html><html><head><meta charset='utf-8'><style>{css}</style></head><body>{capa}{''.join(blocos)}</body></html>"


def main(kit):
    dados = json.load(open(os.path.join(kit, "baralho.json")))
    nomes = [c["arquivo"] for c in dados["cartas"]]
    for pasta in ("png", "png-2x"):
        os.makedirs(os.path.join(kit, pasta), exist_ok=True)
    with sync_playwright() as pw:
        nav = pw.chromium.launch(executable_path=os.environ.get("CHROME") or None)  # CHROME: outro Chromium, se precisar
        for escala, pasta in ((1, "png"), (2, "png-2x")):
            pg = nav.new_page(viewport={"width": 250, "height": 350}, device_scale_factor=escala)
            for svg in sorted(glob.glob(os.path.join(kit, "svg", "*.svg"))):
                nome = os.path.basename(svg)[:-4]
                pg.set_content(f"<html><body style='margin:0;background:transparent'>{open(svg).read()}</body></html>")
                pg.locator("svg").screenshot(path=os.path.join(kit, pasta, nome + ".png"), omit_background=True)
            pg.close()
        # folha de conferência: todas as cartas num quadro só
        pg = nav.new_page(viewport={"width": 1800, "height": 1000})
        html = "".join(f"<div style='width:125px'>{open(os.path.join(kit, 'svg', n + '.svg')).read().replace('width=\"250\" height=\"350\"', 'width=\"125\" height=\"175\"')}</div>" for n in nomes + ["verso"])
        pg.set_content(f"<html><body style='margin:0;padding:16px;background:#14523f;display:grid;grid-template-columns:repeat(13,125px);gap:10px'>{html}</body></html>")
        pg.screenshot(path=os.path.join(kit, "folha.png"), full_page=True)
        pg.close()
        pg = nav.new_page()
        pg.set_content(pagina_pdf(kit, nomes))
        pg.pdf(path=os.path.join(kit, "baralho-do-clube.pdf"), format="A4", print_background=True, prefer_css_page_size=True)
        nav.close()
    print("PNG, folha.png e baralho-do-clube.pdf prontos")


if __name__ == "__main__":
    main(sys.argv[1])
