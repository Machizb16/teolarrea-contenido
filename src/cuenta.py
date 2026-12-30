"""Fondos, cierres y portadas de «Haz la cuenta» (libro `cuenta`).

Identidad visual: papel crema, azul tinta y mostaza, con cálculos escritos a mano sobre una servilleta
y el resultado rodeado con un círculo. Todo dibujado con PIL/numpy. Las cifras salen de las ideas
(ver docs/cuenta.md), nunca de aquí.
"""
import os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import coleccion as C
T = C.T
W, AH = C.W, C.AH
NX, NY = C.NX, C.NY
F = T.FNT
ARCH = os.path.join(F, 'ArchivoBlack-Regular.ttf')
MONT = os.path.join(F, 'Montserrat-VF.ttf')
HAND = T.HAND
CREMA = (244, 237, 222)
AZUL = (30, 52, 96)
MOSTAZA = (212, 158, 40)
TINTA = (34, 44, 70)
MADERA = (150, 112, 78)
TITULO = 'Haz la cuenta'
SUB = 'El método práctico para resolver los problemas de tu vida con números sencillos'


def arch(s): return ImageFont.truetype(ARCH, s)


def mont(s, peso=700):
    f = ImageFont.truetype(MONT, s); f.set_variation_by_axes([peso]); return f


def mano(s): return ImageFont.truetype(HAND, s)


def _partes(s, f):
    """La letra a mano no tiene «€»: ese signo se dibuja con Montserrat del mismo tamaño."""
    fe = mont(int(f.size * 0.8), 500)
    out = []
    for i, p in enumerate(s.split('€')):
        if i: out.append(('€', fe))
        if p: out.append((p, f))
    return out


def mlen(d, s, f): return sum(d.textlength(p, font=ff) for p, ff in _partes(s, f))


def mtext(d, xy, s, f, fill):
    """Texto a mano con «€» de respaldo. Devuelve la caja que ocupa."""
    x, y = xy; x0 = x; base = y + f.getmetrics()[0]
    for p, ff in _partes(s, f):
        d.text((x, base), p, font=ff, fill=fill, anchor='ls'); x += d.textlength(p, font=ff)
    return (x0, y, x, y + f.size)


def cmtext(d, cx, y, s, f, fill): mtext(d, (cx - mlen(d, s, f) / 2, y), s, f, fill)


def ctext(d, cx, y, s, f, fill): d.text((cx - d.textlength(s, font=f) / 2, y), s, font=f, fill=fill)


def envolver(d, s, f, maxw):
    out = []
    for w_ in s.replace(' €', '\u00a0€').split(' '):
        if out and d.textlength(out[-1] + ' ' + w_, font=f) <= maxw: out[-1] += ' ' + w_
        else: out.append(w_)
    return out


def partir_mano(d, s, f, maxw):
    """Como envolver, pero con el ancho real de la letra manuscrita y sin separar una cifra de su «€»."""
    out = []
    for w_ in s.replace(' €', '\u00a0€').split(' '):
        w_ = w_.replace('\u00a0', ' ')
        if out and mlen(d, out[-1] + ' ' + w_, f) <= maxw: out[-1] += ' ' + w_
        else: out.append(w_)
    return out


def papel(color=CREMA, seed=1, k=5, w=W, h=AH):
    return C.ruido_papel(w, h, color, seed=seed, k=k)


def _circulo(d, box, col=AZUL, ancho=7, vueltas=1.15, p=1.0):
    """Círculo a mano alzada (algo irregular) alrededor de box, dibujado hasta la fracción p."""
    x0, y0, x1, y1 = box; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; rx, ry = (x1 - x0) / 2 + 40, (y1 - y0) / 2 + 30
    pts = []; n = 90
    for i in range(int(n * vueltas * p) + 1):
        a = -2.2 + 2 * math.pi * i / n
        r = 1 + 0.04 * math.sin(3 * a) + 0.03 * (i / n)
        pts.append((cx + rx * r * math.cos(a), cy + ry * r * math.sin(a)))
    if len(pts) > 1: d.line(pts, fill=col, width=ancho, joint='curve')


# ---------------------------------------------------------------- fondos
def servilleta(lineas=('1,80 € × 220 días', '= 396 € al año'), circulo=-1, ritmo=0.8, desde=0.3):
    """Servilleta de bar sobre la mesa: las cuentas se escriben a mano y el resultado se rodea con un círculo."""
    mesa = papel(MADERA, seed=41, k=12)
    sw = 860; sv = papel((250, 248, 242), seed=43, k=4, w=sw, h=sw); sd = ImageDraw.Draw(sv)
    for k in range(18, sw, 36): sd.line((0, k, sw, k), fill=(238, 234, 226), width=2)
    sd.line((sw / 2, 0, sw / 2, sw), fill=(226, 222, 212), width=3); sd.line((0, sw / 2, sw, sw / 2), fill=(226, 222, 212), width=3)
    sv = sv.rotate(3, expand=True, fillcolor=(0, 0, 0)); m = Image.new('L', (sw, sw), 255).rotate(3, expand=True, fillcolor=0)
    x0, y0 = (W - sv.width) // 2, int(AH * 0.3)
    sh = Image.new('L', (W, AH), 0); ImageDraw.Draw(sh).rectangle((x0 + 20, y0 + 30, x0 + sv.width + 20, y0 + sv.height + 30), fill=150)
    mesa = Image.composite(Image.new('RGB', (W, AH), (30, 20, 12)), mesa, sh.filter(ImageFilter.GaussianBlur(30)))
    mesa.paste(sv, (x0, y0), m)
    f = mano(78); ci = circulo % len(lineas) if lineas else 0
    def fn(u, t):
        im = mesa.copy(); d = ImageDraw.Draw(im); y = y0 + 120
        for i, l in enumerate(lineas):
            t0 = desde + i * ritmo
            if t < t0: break
            n = max(1, int(len(l) * T.ease((t - t0) / (ritmo * 0.8))))
            tx = x0 + 110
            mtext(d, (tx, y), l[:n], f, TINTA)
            if i == ci and t > t0 + ritmo * 0.8:
                bb = (tx, y + 40, tx + mlen(d, l, f), y + 40 + f.size)   # la letra manuscrita cae por debajo de y
                _circulo(d, bb, p=T.ease((t - t0 - ritmo * 0.8) / 0.6))
            y += 130
        return T.arr(im) * (0.8 + 0.25 * C.lamp(0.5, 0.45, 0.8, 0.7))
    return fn


def calculadora(operacion='1.600 ÷ 195', resultado='8,20', unidad='€/hora', desde=0.4):
    """La calculadora del móvil: se teclea la operación y aparece el resultado."""
    base = papel(AZUL, seed=45, k=4); bd = ImageDraw.Draw(base)
    pw, ph = 640, 1060; x0, y0 = (W - pw) / 2, AH * 0.3
    bd.rounded_rectangle((x0, y0, x0 + pw, y0 + ph), radius=70, fill=(16, 18, 22), outline=(200, 190, 170), width=10)
    for r in range(4):
        for c in range(4):
            bx, by = x0 + 50 + c * 140, y0 + 470 + r * 140
            bd.ellipse((bx, by, bx + 116, by + 116), fill=MOSTAZA if c == 3 else (60, 62, 68))
    def fn(u, t):
        im = base.copy(); d = ImageDraw.Draw(im)
        n = max(0, min(len(operacion), int((t - desde) * 9)))
        op = operacion[:n]; fo = mont(64, 600)
        d.text((x0 + pw - 60 - d.textlength(op, font=fo), y0 + 140), op, font=fo, fill=(200, 200, 204))
        if n >= len(operacion) and t > desde + len(operacion) / 9 + 0.4:
            fr = mont(150, 700); d.text((x0 + pw - 60 - d.textlength(resultado, font=fr), y0 + 230), resultado, font=fr, fill=(250, 250, 250))
            ctext(d, W / 2, y0 + ph + 40, unidad, arch(64), MOSTAZA)
        return T.arr(im)
    return fn


def cifra(cifra='396 €', texto='', nota='', desde=0.3):
    """Una cifra grande en azul tinta, subrayada en mostaza, con su explicación."""
    base = papel(seed=47)
    def fn(u, t):
        im = base.copy(); d = ImageDraw.Draw(im); k = T.ease((t - desde) / 0.6)
        size = 220 if len(cifra) <= 7 else 160
        ctext(d, W / 2, AH * 0.34 + (1 - k) * 40, cifra, arch(size), AZUL)
        y = AH * 0.34 + size * 1.2
        ww = d.textlength(cifra, font=arch(size)) * T.ease((t - desde - 0.4) / 0.5)
        d.line((W / 2 - ww / 2, y - 20, W / 2 + ww / 2, y - 24), fill=MOSTAZA, width=16)
        y += 30
        for l in envolver(d, texto, mont(54, 700), 860):
            ctext(d, W / 2, y, l, mont(54, 700), TINTA); y += 68
        if nota:
            y += 26
            for l in envolver(d, nota, mano(52), 860):
                cmtext(d, W / 2, y, l, mano(52), (110, 100, 90)); y += 62
        return T.arr(im) * k + (1 - k) * np.array(CREMA) / 255
    return fn


def comparar(a=('Abrigo de 60 €', '1 € por uso'), b=('Abrigo de 240 €', '0,80 € por uso'), gana='b', desde=0.3):
    """Dos opciones en tarjetas, una al lado de la otra; la que sale mejor se rodea con un círculo."""
    base = papel(seed=49)
    def fn(u, t):
        im = base.copy(); d = ImageDraw.Draw(im)
        for i, (op, lab) in enumerate((a, b)):
            k = T.ease((t - desde - i * 0.5) / 0.4)
            if k <= 0: continue
            x = 90 + i * 470; y = AH * 0.36 + (1 - k) * 40
            d.rounded_rectangle((x, y, x + 430, y + 520), radius=30, fill=(255, 252, 244), outline=AZUL, width=6)
            ctext(d, x + 215, y + 40, 'A' if i == 0 else 'B', arch(90), MOSTAZA)
            yy = y + 170
            for l in envolver(d, op, mont(44, 700), 370): ctext(d, x + 215, yy, l, mont(44, 700), TINTA); yy += 56
            yy += 30
            for l in envolver(d, lab, mano(58), 380): cmtext(d, x + 215, yy, l, mano(58), AZUL); yy += 66
        if gana in ('a', 'b') and t > desde + 1.4:
            i = 0 if gana == 'a' else 1; x = 90 + i * 470; y = AH * 0.36
            _circulo(d, (x + 30, y + 30, x + 400, y + 490), col=MOSTAZA, ancho=10, p=T.ease((t - desde - 1.4) / 0.6))
        return T.arr(im)
    return fn


def lista_k(items=('¿Es cara?', '¿Es difícil de deshacer?', '¿Se repite?'), titulo=None, ritmo=0.7):
    """Lista escrita a mano en una libreta, con una marca en mostaza por línea."""
    base = papel((250, 247, 238), seed=51, k=4); bd = ImageDraw.Draw(base)
    for y in range(int(AH * 0.3), AH, 90): bd.line((60, y, W - 60, y), fill=(200, 212, 230), width=3)
    bd.line((150, 0, 150, AH), fill=(222, 150, 140), width=4)
    def fn(u, t):
        im = base.copy(); d = ImageDraw.Draw(im); y = AH * 0.3 - 70
        if titulo: d.text((180, y - 40), titulo, font=arch(64), fill=AZUL); y += 90
        n = int(max(0, t - 0.3) / ritmo) + 1
        for i, it in enumerate(items[:n]):
            if (t - 0.3 - i * ritmo) > 0.4: d.line((90, y + 40, 112, y + 64, 140, y + 14), fill=MOSTAZA, width=10)
            for l in partir_mano(d, it, mano(70), W - 260): mtext(d, (180, y), l, mano(70), TINTA); y += 90
            y += 90
        return T.arr(im)
    return fn


def tique(items=(('Café', '1,80'),), total=None, nota=None):
    """El reverso de un tique de compra con una cuenta a mano encima."""
    mesa = papel(MADERA, seed=53, k=12)
    tw, th = 640, 1200
    tq = papel((252, 252, 248), seed=55, k=3, w=tw, h=th); d = ImageDraw.Draw(tq)
    ctext(d, tw / 2, 60, 'TIQUE', ImageFont.truetype(C.COURB, 48), (60, 60, 60))
    y = 170
    for nom, p in items:
        d.text((50, y), nom, font=ImageFont.truetype(C.COUR, 42), fill=(60, 60, 60))
        d.text((tw - 50 - d.textlength(p, font=ImageFont.truetype(C.COUR, 42)), y), p, font=ImageFont.truetype(C.COUR, 42), fill=(60, 60, 60)); y += 64
    if total:
        d.line((40, y + 10, tw - 40, y + 10), fill=(60, 60, 60), width=3)
        d.text((50, y + 30), 'TOTAL', font=ImageFont.truetype(C.COURB, 44), fill=(60, 60, 60))
        d.text((tw - 50 - d.textlength(total, font=ImageFont.truetype(C.COURB, 44)), y + 30), total, font=ImageFont.truetype(C.COURB, 44), fill=(60, 60, 60))
    tq = tq.rotate(-4, expand=True, fillcolor=(0, 0, 0)); m = Image.new('L', (tw, th), 255).rotate(-4, expand=True, fillcolor=0)
    mesa.paste(tq, ((W - tq.width) // 2, int(AH * 0.26)), m)
    def fn(u, t):
        im = mesa.copy(); dd = ImageDraw.Draw(im)
        if nota and t > 0.8:
            n = max(1, int(len(nota) * T.ease((t - 0.8) / 1.0)))
            mtext(dd, (W * 0.2, AH * 0.82), nota[:n], mano(80), AZUL)
        return T.arr(T.kenburns(im, u, 1.0, 1.05, (0.5, 0.5), (0.5, 0.48))) * (0.8 + 0.25 * C.lamp(0.5, 0.45, 0.8, 0.7))
    return fn


def cubierta_k():
    """La cubierta (real si está en assets/cubiertas/cuenta.jpg; si no, la dibujada) sobre fondo azul tinta."""
    return C.still(_libro(), 1.0, 1.05, (0.5, 0.5), (0.5, 0.5), luz=None, amb=1.0)


FONDOS = dict(servilleta=servilleta, calculadora=calculadora, cifra=cifra, comparar=comparar, lista_k=lista_k, tique=tique,
              cubierta_k=cubierta_k)
C.FONDOS.update(FONDOS)


# ---------------------------------------------------------------- cubierta, cierres y portada
def _ruta_cub(): return os.path.join(T.A_, 'cubiertas', 'cuenta.jpg')


def _cubierta_dibujada():
    w, h = 1600, 2560
    img = C.ruido_papel(w, h, CREMA, seed=57, k=4); d = ImageDraw.Draw(img)
    ctext(d, w / 2, 330, 'HAZ LA', arch(250), AZUL)
    ctext(d, w / 2, 620, 'CUENTA', arch(330), AZUL)
    d.line((300, 1010, 1300, 1000), fill=MOSTAZA, width=26)
    sv = 900; x0, y0 = (w - sv) / 2, 1150
    d.rectangle((x0, y0, x0 + sv, y0 + sv * 0.62), fill=(252, 250, 244), outline=(214, 206, 190), width=4)
    mtext(d, (x0 + 80, y0 + 70), '1,80 × 220', mano(110), TINTA)
    bb = mtext(d, (x0 + 80, y0 + 250), '= 396 €', mano(130), TINTA); _circulo(d, bb, AZUL, 12)
    yy = h - 620
    for l in envolver(d, SUB, mont(58, 500), 1240):
        ctext(d, w / 2, yy, l, mont(58, 500), TINTA); yy += 76
    ctext(d, w / 2, h - 230, 'TEO LARREA', arch(90), AZUL)
    return img


def _libro():
    pw, ph = 1350, 2400; k = pw / W
    img = C.ruido_papel(pw, ph, AZUL, seed=59, k=4)
    cov = Image.open(_ruta_cub()).convert('RGB') if os.path.exists(_ruta_cub()) else _cubierta_dibujada()
    hh = int(1400 * k); ww = int(hh * cov.width / cov.height); cov = cov.resize((ww, hh), Image.LANCZOS)
    x0, y0 = (pw - ww) // 2, int(ph * 0.45 - hh / 2)
    sh = Image.new('L', (pw, ph), 0); ImageDraw.Draw(sh).rectangle((x0 + 20, y0 + 30, x0 + ww + 20, y0 + hh + 30), fill=180)
    img = Image.composite(Image.new('RGB', img.size, (8, 14, 28)), img, sh.filter(ImageFilter.GaussianBlur(40)))
    img.paste(cov, (x0, y0)); d = ImageDraw.Draw(img)
    return img


def escena_titulo():
    img = _libro()
    def fn(u, t): return T.arr(T.kenburns(img, u, 1.0, 1.06, (0.5, 0.47), (0.5, 0.46)))
    return fn


def escena_cta():
    base = C.ruido_papel(W, AH, CREMA, seed=61, k=4); d = ImageDraw.Draw(base)
    ctext(d, W / 2, AH * 0.2, 'HAZ LA CUENTA', arch(84), AZUL)
    ctext(d, W / 2, AH * 0.31, 'ENLACE EN LA BIO', arch(96), AZUL)
    d.rectangle((W / 2 - 160, AH * 0.385, W / 2 + 160, AH * 0.385 + 10), fill=MOSTAZA)
    ctext(d, W / 2, AH * 0.42, 'KINDLE Y TAPA BLANDA', mont(66, 800), TINTA)
    ctext(d, W / 2, AH * 0.465, 'EN AMAZON', mont(66, 800), TINTA)
    cmtext(d, W / 2, AH * 0.54, 'También en Kindle Unlimited', mano(64), AZUL)
    B = T.arr(base)
    def fn(u, t):
        k = T.ease((t - 0.1) / 0.4); return B * k + (1 - k) * np.array(CREMA) / 255
    return fn


def asegurar_cierres():
    os.makedirs(C.ESC, exist_ok=True)
    a, b = os.path.join(C.ESC, 'cuenta_titulo.mp4'), os.path.join(C.ESC, 'cuenta_cta.mp4')
    if not os.path.exists(a): C._enc(a, 5.0, escena_titulo())
    if not os.path.exists(b): C._enc(b, 4.0, escena_cta())
    return [os.path.join(C.ESC, 'a20.mp4'), a, b]


def portada(idea, path):
    fn = C.fondo(idea['portada'])
    a = np.clip(fn(0.7, 2.6), 0, 1)
    img = Image.fromarray((a * 255).astype(np.uint8)); d = ImageDraw.Draw(img)
    size = 96; f = arch(size); lines = envolver(d, idea['gancho'], f, 960)
    while len(lines) > 3 and size > 60:
        size -= 6; f = arch(size); lines = envolver(d, idea['gancho'], f, 960)
    alto = 200 + len(lines) * size * 1.18 + 40
    d.rectangle((0, 0, W, alto), fill=AZUL)
    ctext(d, W / 2, 80, 'HAZ LA CUENTA', mont(52, 800), MOSTAZA)
    y = 190
    red = {r.strip('.,:;¿?¡!«»').upper() for r in idea.get('rojo', [])}
    for l in lines:
        hot = any(w_.strip('.,:;¿?¡!«»').upper() in red for w_ in l.split())
        ctext(d, W / 2, y, l, f, MOSTAZA if hot and len(l.split()) <= 3 else CREMA); y += size * 1.18
    fb = arch(64); t = 'ENLACE EN LA BIO'; w_ = d.textlength(t, font=fb); x0 = (W - w_) / 2 - 50
    d.rounded_rectangle((x0, 1640, x0 + w_ + 100, 1760), radius=60, fill=MOSTAZA)
    d.text((x0 + 50, 1655), t, font=fb, fill=AZUL)
    ctext(d, W / 2, 1790, 'Kindle y tapa blanda en Amazon', mont(40, 600), AZUL)
    img.save(path, quality=90)
