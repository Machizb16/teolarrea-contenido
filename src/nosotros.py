"""Fondos, cierres y portadas de «Expediente Nosotros» (libro-juego para parejas, `nosotros`).

Estilo de la ficha (docs/nosotros.md): colores cálidos (crema, rosa empolvado, papel kraft y rojo), nunca fondos negros;
hilo rojo, fotos instantáneas, notas manuscritas, papel y clips; máquina de escribir para titulares y letra manuscrita
para los detalles. Poco texto y letra grande. Solo existe en tapa blanda (nunca Kindle ni eBook).

La cubierta real va en assets/cubiertas/nosotros.jpg. Mientras no exista, el cierre usa una tarjeta de título,
nunca una cubierta inventada.
"""
import os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import coleccion as C
T = C.T
W, AH = C.W, C.AH
NX, NY = C.NX, C.NY
F = T.FNT
COURB = T.COURB
COUR = T.COUR
HAND = os.path.join(F, 'dkg.ttf')

# ---- Estado del libro: cámbialo a 'venta' cuando salga en Amazon (ver docs/nosotros.md, apartado 1)
ESTADO = 'venta'

CREMA = (246, 239, 228)
ROSA = (232, 200, 194)
KRAFT = (198, 162, 120)
ROJO = (186, 32, 44)
TINTA = (58, 46, 42)
LAPIZ = (92, 78, 72)
TITULO = 'Expediente Nosotros'
SUB = 'La investigación definitiva de vuestra historia. Libro-juego para parejas'
HT = '#preguntasparaparejas #ideasparaparejas #planesenpareja'


def frase_estado():
    return 'Muy pronto en Amazon' if ESTADO == 'pendiente' else 'Lo tienes en Amazon'


def cta_libro():
    return '📖 «Expediente Nosotros», libro-juego para parejas: se escribe, se pega, se dibuja y se firma entre dos.'


def cta_fin():
    if ESTADO == 'pendiente':
        return 'Muy pronto en Amazon, en tapa blanda.'
    return 'Lo tienes en Amazon, en tapa blanda. 🔗 Enlace en la bio.'


def tw(s): return ImageFont.truetype(COURB, s)
def tw_r(s): return ImageFont.truetype(COUR, s)
def mano(s): return ImageFont.truetype(HAND, s)


def ctext(d, cx, y, s, f, fill): d.text((cx - d.textlength(s, font=f) / 2, y), s, font=f, fill=fill)


def envolver(d, s, f, maxw):
    out = []
    for w_ in s.split():
        if out and d.textlength(out[-1] + ' ' + w_, font=f) <= maxw: out[-1] += ' ' + w_
        else: out.append(w_)
    return out


SUELTO = False   # True: el papel de fondo sale verde puro para poner las tarjetas sueltas sobre la toma (ver pro.Tarjeta)


def papel(color=CREMA, seed=1, k=5, w=W, h=AH):
    if SUELTO: return Image.new('RGB', (w, h), (0, 255, 0))
    return C.ruido_papel(w, h, color, seed=seed, k=k)


def _clip(d, x, y, s=1.0):
    """Clip metálico dibujado."""
    d.rounded_rectangle((x, y, x + 46 * s, y + 150 * s), radius=23 * s, outline=(150, 150, 156), width=int(7 * s))
    d.rounded_rectangle((x + 12 * s, y + 18 * s, x + 34 * s, y + 120 * s), radius=11 * s, outline=(170, 170, 176), width=int(6 * s))


def _hilo(d, pts, ancho=5):
    """Hilo rojo que une puntos, con una curva suave."""
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = 30; prev = None
        for i in range(n + 1):
            u = i / n; x = x0 + (x1 - x0) * u; y = y0 + (y1 - y0) * u + math.sin(u * math.pi) * 40
            if prev: d.line((prev, (x, y)), fill=ROJO, width=ancho)
            prev = (x, y)
    for x, y in pts:
        d.ellipse((x - 14, y - 14, x + 14, y + 14), fill=ROJO)


def _polaroid(img, cx, cy, ang, escena, pie, seed=0):
    """Foto instantánea con un dibujo sencillo dentro y un pie manuscrito."""
    w, h = 430, 510
    p = Image.new('RGB', (w, h), (252, 250, 246)); d = ImageDraw.Draw(p)
    x0, y0, x1, y1 = 28, 28, w - 28, h - 140
    rng = np.random.default_rng(seed)
    if escena == 'atardecer':
        for k in range(y1 - y0):
            c = (int(240 - k * 0.2), int(170 + k * 0.15), int(140 + k * 0.25)); d.line((x0, y0 + k, x1, y0 + k), fill=c)
        d.ellipse((w / 2 - 60, y1 - 150, w / 2 + 60, y1 - 30), fill=(250, 220, 170))
        d.rectangle((x0, y1 - 80, x1, y1), fill=(120, 150, 170))
    elif escena == 'tazas':
        d.rectangle((x0, y0, x1, y1), fill=(222, 196, 160)); d.rectangle((x0, y1 - 90, x1, y1), fill=(196, 160, 120))
        for cx_, top, col in ((w * 0.32, y1 - 230, (250, 246, 238)), (w * 0.64, y1 - 200, ROSA)):
            d.rounded_rectangle((cx_ - 55, top, cx_ + 55, y1 - 70), radius=14, fill=col)
            d.arc((cx_ + 30, top + 30, cx_ + 95, top + 100), -90, 90, fill=col, width=14)
            for k in range(3): d.arc((cx_ - 30 + k * 22, top - 70, cx_ - 10 + k * 22, top - 10), 200, 340, fill=(250, 250, 250), width=4)
    elif escena == 'cielo':
        d.rectangle((x0, y0, x1, y1), fill=(60, 70, 110))
        for _ in range(40):
            x, y = rng.uniform(x0, x1), rng.uniform(y0, y1); d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=(250, 240, 210))
    else:  # 'manos': dos siluetas de manos que casi se tocan, muy simples
        d.rectangle((x0, y0, x1, y1), fill=(236, 210, 200))
        d.rounded_rectangle((x0 + 20, (y0 + y1) / 2 - 30, w / 2 - 10, (y0 + y1) / 2 + 30), radius=30, fill=(210, 160, 140))
        d.rounded_rectangle((w / 2 + 10, (y0 + y1) / 2 - 30, x1 - 20, (y0 + y1) / 2 + 30), radius=30, fill=(190, 140, 120))
    f = mano(40); lines = envolver(d, pie, f, w - 60); y = y1 + (4 if len(lines) > 1 else 24)
    for l in lines[:2]: ctext(d, w / 2, y, l, f, LAPIZ); y += 46
    p = p.rotate(ang, expand=True, resample=Image.BICUBIC, fillcolor=(0, 0, 0))
    m = Image.new('L', (w, h), 255).rotate(ang, expand=True, fillcolor=0)
    sh = Image.new('L', img.size, 0); sh.paste(m, (int(cx - p.width / 2) + 14, int(cy - p.height / 2) + 20))
    img = Image.composite(Image.new('RGB', img.size, (120, 96, 80)), img, sh.filter(ImageFilter.GaussianBlur(16)).point(lambda v: v * 0.5))
    img.paste(p, (int(cx - p.width / 2), int(cy - p.height / 2)), m)
    return img


def _tecleo(base, dibujar, t, desde=0.3, cps=22):
    """Ayuda para fondos que se escriben letra a letra: dibujar(d, n_caracteres)."""
    im = base.copy(); d = ImageDraw.Draw(im); dibujar(d, int(max(0, t - desde) * cps)); return T.arr(im)


# ---------------------------------------------------------------- fondos
def carpeta(etiqueta='EXPEDIENTE N.º 1'):
    """Una vieja carpeta de archivo de papel kraft, con clip e hilo rojo."""
    pw, ph = 1350, 2400
    img = papel(CREMA, seed=31, k=6, w=pw, h=ph); d = ImageDraw.Draw(img)
    d.rounded_rectangle((180, 700, pw - 180, 760), radius=20, fill=(180, 144, 104))
    d.rectangle((150, 740, pw - 150, 2050), fill=KRAFT)
    for y in range(760, 2050, 9): d.line((150, y, pw - 150, y), fill=(190, 154, 112), width=1)
    d.rectangle((330, 1000, pw - 330, 1200), fill=(244, 238, 226), outline=(150, 120, 90), width=4)
    ctext(d, pw / 2, 1060, etiqueta, tw(76), TINTA)
    ctext(d, pw / 2, 1330, 'para abrir entre dos', mano(92), LAPIZ)
    _hilo(d, [(260, 1650), (pw / 2, 1560), (pw - 260, 1650)])
    _clip(d, pw - 300, 640, 1.2)
    return C.still(img, 1.0, 1.06, (0.5, 0.55), (0.5, 0.53), luz=None, amb=1.0)


def pregunta(texto='¿Qué fue lo primero que te gustó de mí?', numero=None):
    """Una tarjeta con una pregunta que se escribe a máquina, sujeta con un clip."""
    base = papel(ROSA, seed=33, k=5); d0 = ImageDraw.Draw(base)
    x0, y0, x1, y1 = 90, AH * 0.36, W - 90, AH * 0.78
    d0.rectangle((x0 + 14, y0 + 18, x1 + 14, y1 + 18), fill=(200, 160, 154))
    d0.rectangle((x0, y0, x1, y1), fill=(252, 249, 243))
    for y in range(int(y0 + 170), int(y1), 72): d0.line((x0 + 40, y, x1 - 40, y), fill=(222, 210, 200), width=2)
    d0.line((x0 + 110, y0, x0 + 110, y1), fill=(232, 170, 170), width=3)
    if numero: d0.text((x0 + 140, y0 + 40), f'Pregunta n.º {numero}', font=tw_r(40), fill=LAPIZ)
    _clip(d0, x1 - 140, y0 - 60)
    f = tw(70); lines = envolver(d0, texto, f, x1 - x0 - 200); total = len(texto)
    def dib(d, n):
        y = y0 + 190; left = n
        for l in lines:
            d.text((x0 + 140, y), l[:max(0, min(len(l), left))], font=f, fill=TINTA); left -= len(l) + 1; y += 96
    def fn(u, t): return _tecleo(base, dib, t)
    return fn


def nota(lineas=('Me gustabas entonces.', 'Me gustas más hoy.'), firma=None):
    """Nota manuscrita en papel crema que se va escribiendo."""
    base = papel(CREMA, seed=35, k=6); d0 = ImageDraw.Draw(base)
    _hilo(d0, [(140, AH * 0.33), (W - 140, AH * 0.31)], 4)
    f = mano(110); total = sum(len(l) for l in lineas)
    def dib(d, n):
        y = AH * 0.42; left = n
        for l in lineas:
            for sub in envolver(d, l, f, W - 180):
                s = sub[:max(0, min(len(sub), left))]; left -= len(sub)
                ctext(d, W / 2, y, s, f, TINTA); y += 125
            y += 30
        if firma and left > 0: d.text((W * 0.56, y + 20), firma, font=mano(84), fill=ROJO)
    def fn(u, t): return _tecleo(base, dib, t, 0.3, 18)
    return fn


def polaroids(pies=('Aquí ya me gustabas.', 'Y aquí, más.'), escenas=('atardecer', 'tazas')):
    """Dos fotos instantáneas unidas por un hilo rojo."""
    img = papel(KRAFT, seed=37, k=8)
    img = _polaroid(img, W * 0.33, AH * 0.48, 6, escenas[0], pies[0], 1)
    img = _polaroid(img, W * 0.67, AH * 0.70, -5, escenas[1 % len(escenas)], pies[1 % len(pies)], 2)
    d = ImageDraw.Draw(img); _hilo(d, [(W * 0.33, AH * 0.34), (W * 0.67, AH * 0.56)], 5)
    return C.still(img, 1.0, 1.05, (0.5, 0.55), (0.5, 0.55), luz=None, amb=1.0)


def dos(a='Tus manos.', b='Que me hacías reír.', ta='TÚ', tb='YO'):
    """Dos tarjetas: cada uno contesta por separado, con su letra."""
    base = papel(CREMA, seed=39, k=5); d0 = ImageDraw.Draw(base)
    cards = [(70, AH * 0.38, W / 2 - 25, AH * 0.74, ta, a, 3), (W / 2 + 25, AH * 0.40, W - 70, AH * 0.76, tb, b, -3)]
    for x0, y0, x1, y1, tit, _, _ in cards:
        d0.rectangle((x0, y0, x1, y1), fill=(252, 249, 243), outline=(210, 196, 186), width=3)
        ctext(d0, (x0 + x1) / 2, y0 + 40, tit, tw(80), ROJO)
        d0.line((x0 + 40, y0 + 150, x1 - 40, y0 + 150), fill=(222, 210, 200), width=3)
    def dib(d, n):
        left = n
        for x0, y0, x1, y1, _, txt, _ in cards:
            f = mano(84); y = y0 + 190
            for l in envolver(d, txt, f, x1 - x0 - 60):
                ctext(d, (x0 + x1) / 2, y, l[:max(0, min(len(l), left))], f, TINTA); left -= len(l); y += 96
    def fn(u, t): return _tecleo(base, dib, t, 0.4, 16)
    return fn


def lista_n(items=('Dos cepillos de dientes', 'Una manta para dos'), titulo=None, ritmo=0.8):
    """Lista escrita a máquina en papel kraft, con marcas rojas a mano."""
    base = papel(KRAFT, seed=41, k=8); d0 = ImageDraw.Draw(base)
    d0.rectangle((70, AH * 0.34, W - 70, AH * 0.93), fill=(250, 246, 238))
    _clip(d0, 120, AH * 0.34 - 60)
    def fn(u, t):
        im = base.copy(); d = ImageDraw.Draw(im); y = AH * 0.38
        if titulo:
            ctext(d, W / 2, y, titulo, tw(68), TINTA); y += 120
        n = int(max(0, t - 0.3) / ritmo) + 1
        for i, it in enumerate(items[:n]):
            ls = envolver(d, it, tw(52), W - 330)
            d.rectangle((130, y + 8, 180, y + 58), outline=TINTA, width=5)
            if (t - 0.3 - i * ritmo) > 0.3:
                d.line((136, y + 36, 152, y + 56, 192, y - 2), fill=ROJO, width=9)
            for j, l in enumerate(ls): d.text((220, y + j * 64), l, font=tw(52), fill=TINTA)
            y += max(1, len(ls)) * 64 + 40
        return T.arr(im)
    return fn


def sobre_n(para='Para ti'):
    """Una carta de las que siempre se dejan para otro día: sobre rosa con «Para ti» y un sello de lacre."""
    pw, ph = 1350, 2400
    img = papel(CREMA, seed=43, k=6, w=pw, h=ph); d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = 200, 1000, pw - 200, 1640
    d.rectangle((x0 + 16, y0 + 20, x1 + 16, y1 + 20), fill=(214, 196, 186))
    d.rectangle((x0, y0, x1, y1), fill=ROSA)
    d.polygon([(x0, y0), (pw / 2, y0 + 330), (x1, y0)], fill=(222, 184, 178), outline=(200, 160, 154))
    d.ellipse((pw / 2 - 70, y0 + 260, pw / 2 + 70, y0 + 400), fill=ROJO)
    ctext(d, pw / 2, y0 + 440, para, mano(120), TINTA)
    _hilo(d, [(x0 - 40, y1 - 40), (x1 + 40, y1 - 80)], 5)
    return C.still(img, 1.0, 1.07, (0.5, 0.55), (0.5, 0.53), luz=None, amb=1.0)


def manta():
    """Un sofá con una manta, dos tazas y un plato de algo rico de picar."""
    pw, ph = 1350, 2400
    img = papel((238, 222, 206), seed=45, k=6, w=pw, h=ph); d = ImageDraw.Draw(img)
    d.rectangle((0, 1700, pw, ph), fill=(206, 176, 140))
    d.rounded_rectangle((90, 900, pw - 90, 1720), radius=90, fill=(170, 120, 110))
    d.rounded_rectangle((150, 1180, pw - 150, 1700), radius=60, fill=(186, 136, 126))
    for k in range(9):
        y = 1260 + k * 46; d.line((160, y, pw - 160, y + 30), fill=(214, 178, 170), width=12)
    d.polygon([(240, 1210), (pw - 260, 1150), (pw - 200, 1700), (190, 1700)], fill=(232, 200, 194))
    for k in range(0, pw, 70): d.line((k, 1150, k - 60, 1700), fill=ROJO, width=4)
    for cx, col in ((pw * 0.22, (250, 246, 238)), (pw * 0.40, ROSA)):
        d.rounded_rectangle((cx - 60, 1880, cx + 60, 2040), radius=16, fill=col)
        d.arc((cx + 35, 1910, cx + 105, 1990), -90, 90, fill=col, width=16)
    d.ellipse((pw * 0.58, 1990, pw * 0.86, 2070), fill=(250, 246, 238))
    for k in range(6): d.ellipse((pw * 0.62 + k * 36, 2005, pw * 0.62 + k * 36 + 30, 2035), fill=(200, 140, 70))
    return C.still(img, 1.0, 1.06, (0.5, 0.6), (0.5, 0.62), luz=None, amb=1.0)


def cepillos():
    """Dos cepillos de dientes en el mismo vaso."""
    pw, ph = 1350, 2400
    img = papel((232, 236, 236), seed=47, k=4, w=pw, h=ph); d = ImageDraw.Draw(img)
    for y in range(0, ph, 150): d.line((0, y, pw, y), fill=(214, 220, 222), width=4)
    for x in range(0, pw, 150): d.line((x, 0, x, ph), fill=(214, 220, 222), width=4)
    d.rectangle((0, 1700, pw, ph), fill=(240, 236, 230))
    cx = pw / 2
    for ang, col in ((-12, ROJO), (10, (90, 140, 170))):
        a = math.radians(ang); x1, y1 = cx + 520 * math.sin(a), 1600 - 520 * math.cos(a)
        d.line((cx, 1600, x1, y1), fill=col, width=40)
        d.rounded_rectangle((x1 - 34, y1 - 90, x1 + 34, y1 + 10), radius=14, fill=(250, 250, 250), outline=col, width=6)
    d.polygon([(cx - 170, 1450), (cx + 170, 1450), (cx + 140, 1760), (cx - 140, 1760)], fill=(220, 232, 236), outline=(180, 196, 202))
    return C.still(img, 1.0, 1.05, (0.5, 0.6), (0.5, 0.6), luz=None, amb=1.0)


def cubierta_n():
    """La cubierta real (si está en assets/cubiertas/nosotros.jpg) o la tarjeta de título."""
    return C.still(_libro(), 1.0, 1.05, (0.5, 0.5), (0.5, 0.5), luz=None, amb=1.0)


FONDOS = dict(carpeta=carpeta, pregunta=pregunta, nota=nota, polaroids=polaroids, dos=dos, lista_n=lista_n,
              sobre_n=sobre_n, manta=manta, cepillos=cepillos, cubierta_n=cubierta_n)
C.FONDOS.update(FONDOS)


# ---------------------------------------------------------------- cierres y portada
def _ruta_cub(): return os.path.join(T.A_, 'cubiertas', 'nosotros.jpg')


def _tarjeta_titulo():
    """Tarjeta de título (NO es una cubierta): la etiqueta de una carpeta de archivo con el título."""
    w, h = 1600, 2000
    img = C.ruido_papel(w, h, KRAFT, seed=49, k=8); d = ImageDraw.Draw(img)
    d.rectangle((160, 560, w - 160, 1260), fill=(250, 246, 238), outline=(150, 120, 90), width=6)
    ctext(d, w / 2, 660, 'EXPEDIENTE', tw(150), TINTA)
    ctext(d, w / 2, 840, 'NOSOTROS', tw(150), ROJO)
    y = 1060
    for l in envolver(d, 'Libro-juego para parejas', mano(90), w - 420):
        ctext(d, w / 2, y, l, mano(90), LAPIZ); y += 100
    _hilo(d, [(220, 1480), (w / 2, 1400), (w - 220, 1480)], 7)
    _clip(d, w - 330, 470, 1.4)
    return img


def _libro():
    pw, ph = 1350, 2400; k = pw / W
    img = C.ruido_papel(pw, ph, CREMA, seed=51, k=5)
    real = os.path.exists(_ruta_cub())
    cov = Image.open(_ruta_cub()).convert('RGB') if real else _tarjeta_titulo()
    hh = int((1400 if real else 1150) * k); ww = int(hh * cov.width / cov.height)
    if ww > pw - 120: ww = pw - 120; hh = int(ww * cov.height / cov.width)
    cov = cov.resize((ww, hh), Image.LANCZOS)
    x0, y0 = (pw - ww) // 2, int(ph * 0.45 - hh / 2)
    sh = Image.new('L', (pw, ph), 0); ImageDraw.Draw(sh).rectangle((x0 + 18, y0 + 26, x0 + ww + 18, y0 + hh + 26), fill=140)
    img = Image.composite(Image.new('RGB', img.size, (150, 120, 100)), img, sh.filter(ImageFilter.GaussianBlur(36)))
    img.paste(cov, (x0, y0)); d = ImageDraw.Draw(img)
    y = y0 + hh + 60
    for l in envolver(d, 'Se escribe, se pega, se dibuja y se firma entre dos.', mano(64), pw - 200):
        ctext(d, pw / 2, y, l, mano(64), TINTA); y += 76
    return img


def escena_titulo():
    img = _libro()
    def fn(u, t): return T.arr(T.kenburns(img, u, 1.0, 1.06, (0.5, 0.47), (0.5, 0.46)))
    return fn


def escena_cta():
    base = C.ruido_papel(W, AH, ROSA, seed=53, k=5); d = ImageDraw.Draw(base)
    ctext(d, W / 2, AH * 0.22, 'EXPEDIENTE', tw(96), TINTA)
    ctext(d, W / 2, AH * 0.275, 'NOSOTROS', tw(96), ROJO)
    _hilo(d, [(W * 0.2, AH * 0.37), (W * 0.8, AH * 0.36)], 5)
    ctext(d, W / 2, AH * 0.42, frase_estado().upper(), tw(78), TINTA)
    ctext(d, W / 2, AH * 0.48, 'Libro en tapa blanda', mano(80), LAPIZ)
    if ESTADO != 'pendiente':
        ctext(d, W / 2, AH * 0.56, 'ENLACE EN LA BIO', tw(70), ROJO)
    B = T.arr(base)
    def fn(u, t):
        k = T.ease((t - 0.1) / 0.4); return B * k + (1 - k) * np.array(ROSA) / 255
    return fn


def _enc(path, dur, fn):
    """Como coleccion._enc, pero con viñeta ligera y fundidos a crema en vez de a negro."""
    import subprocess
    n = round(dur * T.FPS); tmp = path + '.part.mp4'; fondo_ = np.array(CREMA, np.float32) / 255
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{T.H}',
                          '-r', str(T.FPS), '-i', '-', '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast',
                          '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    for i in range(n):
        t = i / T.FPS; u = i / max(1, n - 1); k = T.fades(t, dur, 0.35, 0.35)
        p.stdin.write(T.out_frame(fn(u, t) * k + fondo_ * (1 - k), i, 1.0, T.VIG_SUAVE).tobytes())
    p.stdin.close()
    if p.wait() != 0: raise SystemExit('ffmpeg falló ' + path)
    os.replace(tmp, path)


def asegurar_cierres():
    os.makedirs(C.ESC, exist_ok=True)
    a = os.path.join(C.ESC, f'nosotros_titulo_{"real" if os.path.exists(_ruta_cub()) else "tarjeta"}.mp4')
    b = os.path.join(C.ESC, f'nosotros_cta_{ESTADO}.mp4')
    if not os.path.exists(a): _enc(a, 5.0, escena_titulo())
    if not os.path.exists(b): _enc(b, 4.0, escena_cta())
    return [os.path.join(C.ESC, 'a20.mp4'), a, b]


def portada(idea, path):
    fn = C.fondo(idea['portada'])
    a = np.clip(fn(0.7, 6.0), 0, 1)
    img = Image.fromarray((a * 255).astype(np.uint8)); d = ImageDraw.Draw(img)
    size = 84; f = tw(size); lines = envolver(d, idea['gancho'], f, 960)
    while len(lines) > 3 and size > 56:
        size -= 6; f = tw(size); lines = envolver(d, idea['gancho'], f, 960)
    alto = 170 + len(lines) * size * 1.2 + 40
    d.rectangle((0, 0, W, alto), fill=CREMA)
    d.line((0, alto, W, alto), fill=ROJO, width=6)
    ctext(d, W / 2, 60, 'EXPEDIENTE NOSOTROS', tw(44), ROJO)
    y = 160
    red = {r.strip('.,:;¿?¡!«»').upper() for r in idea.get('rojo', [])}
    for l in lines:
        hot = any(w_.strip('.,:;¿?¡!«»').upper() in red for w_ in l.split())
        ctext(d, W / 2, y, l, f, ROJO if hot and len(l.split()) <= 3 else TINTA); y += size * 1.2
    t = frase_estado().upper() if ESTADO == 'pendiente' else 'ENLACE EN LA BIO'
    fb = tw(58); w_ = d.textlength(t, font=fb); x0 = (W - w_) / 2 - 50
    d.rounded_rectangle((x0, 1660, x0 + w_ + 100, 1770), radius=16, fill=ROJO)
    d.text((x0 + 50, 1682), t, font=fb, fill=CREMA)
    img.save(path, quality=90)
