"""Prepara os icones enviados pelo dono do projeto (Comum, raro, super e creditos .png) para a aba Nave:
troca o fundo preto por transparente, corta as sobras e deixa quadrado. Nao muda o desenho.
uso: icones.py <pasta com os 4 arquivos> <pasta de saida>"""
import sys
from pathlib import Path
from PIL import Image, ImageChops

NOMES = dict(comum='Comum.png', raro='raro.png', super='super.png', creditos='creditos.png')


def limpa(im):
    im = im.convert('RGBA')
    if im.getchannel('A').getextrema()[0] == 255:  # sem transparencia: o fundo preto vira transparente
        r, g, b, _ = im.split()
        luz = ImageChops.lighter(ImageChops.lighter(r, g), b)
        topo = luz.getextrema()[1]
        alfa = luz.point(lambda v: max(0, min(255, round((v - 24) * 255 / (topo - 24)))))
        px, a = im.load(), alfa.load()
        for y in range(im.height):
            for x in range(im.width):
                v = max(px[x, y][:3]) or 1
                px[x, y] = tuple(min(255, round(c * topo / v)) for c in px[x, y][:3]) + (a[x, y],)
    im = im.crop(im.getchannel('A').point(lambda v: 255 if v > 40 else 0).getbbox())
    lado = max(im.size)
    out = Image.new('RGBA', (lado, lado), (0, 0, 0, 0))
    out.paste(im, ((lado - im.width) // 2, (lado - im.height) // 2))
    return out


if __name__ == '__main__':
    origem, destino = map(Path, sys.argv[1:3])
    destino.mkdir(parents=True, exist_ok=True)
    for nome, arquivo in NOMES.items():
        im = limpa(Image.open(origem / arquivo))
        im.save(destino / (nome + '.png'))
        print(nome, im.size)
