"""Fondos de «No leas este libro» (libro `leas`, n.º 5 de Libros prohibidos).

Misma identidad que la colección (negro, rojo y blanco roto). Ambientación pública: la biblioteca municipal
de Valdecierva en la Nochevieja de 2026, un carro de expurgo, cuatro libros que hablan y fichas de biblioteca.
Ningún fondo muestra pistas del misterio: nada de carnés, horas de préstamo, iniciales ni billetes.
"""
import math
import numpy as np
from PIL import Image, ImageDraw
import coleccion as C
T = C.T
W, AH = C.W, C.AH
fnt, ctext = C.fnt, C.ctext
ROJO, CREMA = C.ROJO, C.CREMA
CARTON = (232, 222, 196)
TINTA = (40, 36, 34)
VIOLETA = (92, 62, 140)

C.LIBROS['leas'] = dict(verbo='LEAS', titulo='No leas este libro', sub='Nadie es una sola historia.')

VOCES = [('EL PRIMERO', 'Un libro que recuerda todo lo que le escriben.'),
         ('LA CÁMARA', 'Yo no recuerdo. Yo fijo.'),
         ('JULIÁN', 'Esta noche voy a mentir una vez.'),
         ('ORÁCULO', 'Yo no adivino. Calculo.')]


def _sala(seed=31):
    """Sala de biblioteca vacía, de noche: estanterías sin libros y un fluorescente al fondo."""
    img = C.ruido_papel(W, AH, (16, 15, 15), seed=seed, k=4); d = ImageDraw.Draw(img)
    for i, x in enumerate((60, 560)):
        d.rectangle((x, AH * 0.12, x + 460, AH * 0.62), outline=(46, 43, 40), width=8)
        for k in range(1, 6):
            y = AH * 0.12 + k * AH * 0.1
            d.line((x, y, x + 460, y), fill=(46, 43, 40), width=8)
    d.rectangle((W * 0.3, AH * 0.05, W * 0.7, AH * 0.06), fill=(210, 220, 214))
    return img


def carro(parpadeo=True):
    """El carro de expurgo con cuatro libros de pie, bajo un fluorescente que parpadea."""
    img = _sala(); d = ImageDraw.Draw(img)
    x0, y0 = W * 0.18, AH * 0.6
    d.rectangle((x0, y0, W * 0.82, y0 + 26), fill=(120, 118, 114))
    d.rectangle((x0, y0 + 300, W * 0.82, y0 + 326), fill=(120, 118, 114))
    for x in (x0, W * 0.82 - 16): d.rectangle((x, y0, x + 16, y0 + 420), fill=(110, 108, 104))
    for x in (x0 + 30, W * 0.82 - 70):
        d.ellipse((x, y0 + 420, x + 56, y0 + 476), fill=(30, 30, 30), outline=(90, 88, 84), width=6)
    cols = [(30, 28, 28), (34, 32, 30), (28, 27, 27), (32, 30, 29)]
    for i in range(4):
        bx = x0 + 70 + i * 150
        d.rectangle((bx, y0 - 330 + i * 6, bx + 120, y0), fill=cols[i], outline=(70, 66, 62), width=4)
        d.rectangle((bx + 10, y0 - 230 + i * 6, bx + 110, y0 - 200 + i * 6), fill=ROJO)
    d.rectangle((x0 + 10, y0 - 380, x0 + 150, y0 - 340), fill=CARTON)
    d.text((x0 + 20, y0 - 377), 'EXPURGO', font=fnt(C.BEBAS, 34), fill=TINTA)
    base = T.arr(img)
    luz = C.lamp(0.5, 0.08, 0.5, 0.5)
    def fn(u, t):
        k = 1.0
        if parpadeo and (int(t * 7) % 11 == 0): k = 0.75
        a = base * (0.55 + 0.6 * luz * k)
        return np.clip(T.arr(T.kenburns(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)), u, 1.0, 1.06, (0.5, 0.55), (0.5, 0.52))), 0, 1)
    return fn


def _tarjeta(lineas, sello=None, en_blanco=False, titulo='FICHA DE PRÉSTAMO'):
    w, h = 900, 1240
    img = C.ruido_papel(w, h, CARTON, seed=33, k=6); d = ImageDraw.Draw(img)
    d.rectangle((0, 0, w, 14), fill=ROJO)
    ctext(d, w / 2, 50, 'BIBLIOTECA MUNICIPAL', fnt(C.COURB, 44), TINTA)
    ctext(d, w / 2, 110, titulo, fnt(C.COURB, 40), TINTA)
    y = 200
    for l in lineas:
        d.text((60, y), l, font=fnt(C.COUR, 40), fill=TINTA); y += 64
    y += 20
    d.line((40, y, w - 40, y), fill=TINTA, width=3)
    for cx, lab in ((60, 'Socio'), (260, 'Prestado'), (560, 'Devuelto')):
        d.text((cx, y + 14), lab, font=fnt(C.COURB, 34), fill=TINTA)
    for k in range(1, 9):
        yy = y + 14 + k * 92
        d.line((40, yy, w - 40, yy), fill=(170, 160, 136), width=2)
    for x in (230, 530): d.line((x, y, x, y + 14 + 8 * 92), fill=(170, 160, 136), width=2)
    return img, (40, y + 14, w - 40, y + 14 + 92)


def ficha(titulo='No leas este libro', sello='31 DIC 2026', desde=1.2):
    """Ficha de préstamo de cartulina con la primera línea en blanco; al final cae un sello de fecha."""
    tarjeta, fila = _tarjeta([f'Título: {titulo}', 'Autor:  Teo Larrea'])
    mesa = C.ruido_papel(W, AH, (40, 30, 24), seed=35, k=8)
    tw, th = tarjeta.size
    def fn(u, t):
        im = mesa.copy(); tj = tarjeta.copy(); d = ImageDraw.Draw(tj)
        k = T.ease((t - desde) / 0.25)
        if sello and k > 0:
            s = 1.6 - 0.6 * k
            f = fnt(C.BEBAS, int(64 * s)); txt = sello
            x = tw * 0.52 - d.textlength(txt, font=f) / 2; y = fila[1] + 300 - 20 * s
            d.rounded_rectangle((x - 24, y - 10, x + d.textlength(txt, font=f) + 24, y + 72 * s), radius=10,
                                outline=VIOLETA, width=6)
            d.text((x, y), txt, font=f, fill=VIOLETA)
        tj = tj.rotate(-2.5, expand=True, fillcolor=(0, 0, 0))
        m = Image.new('L', (tw, th), 255).rotate(-2.5, expand=True, fillcolor=0)
        im.paste(tj, ((W - tj.width) // 2, int(AH * 0.3)), m)
        return T.arr(T.kenburns(im, u, 1.0, 1.05, (0.5, 0.55), (0.5, 0.52))) * (0.55 + 0.6 * C.lamp(0.5, 0.55, 0.7, 0.6))
    return fn


def voces(ritmo=1.0, cuales=None):
    """Las cuatro voces de la colección, una a una, con su frase."""
    base = C.ruido_papel(W, AH, (14, 13, 13), seed=37, k=4)
    lista_v = [VOCES[i] for i in cuales] if cuales else VOCES
    def fn(u, t):
        im = base.copy(); d = ImageDraw.Draw(im); n = min(len(lista_v), int(max(0, t - 0.2) / ritmo) + 1)
        y = AH * 0.34
        for i in range(n):
            nombre, frase = lista_v[i]
            d.rectangle((120, y, 128, y + 120), fill=ROJO)
            d.text((160, y - 6), nombre, font=fnt(C.ANTON, 70), fill=CREMA)
            d.text((160, y + 84), frase, font=fnt(C.PAGI, 50), fill=(210, 204, 194))
            y += 230
        return T.arr(im)
    return fn


def sello(texto='31 DIC 2026', desde=0.6):
    """Primer plano de un fechador que estampa la fecha sobre cartulina."""
    base = C.ruido_papel(W, AH, CARTON, seed=39, k=7)
    def fn(u, t):
        im = base.copy(); d = ImageDraw.Draw(im)
        k = T.ease((t - desde) / 0.2)
        if t < desde:
            off = 260 * (1 - t / desde)
            d.rectangle((W * 0.25, AH * 0.2 - off, W * 0.75, AH * 0.42 - off), fill=(60, 60, 64))
        else:
            f = fnt(C.BEBAS, 150); tw = d.textlength(texto, font=f)
            d.rounded_rectangle(((W - tw) / 2 - 40, AH * 0.47 - 20, (W + tw) / 2 + 40, AH * 0.47 + 170), radius=18,
                                outline=VIOLETA, width=10)
            ctext(d, W / 2, AH * 0.47, texto, f, VIOLETA)
        return T.arr(im) * (0.75 + 0.3 * C.lamp(0.5, 0.5, 0.8, 0.7))
    return fn


FONDOS = dict(carro=carro, ficha=ficha, voces=voces, sello=sello)
C.FONDOS.update(FONDOS)
