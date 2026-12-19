"""Fondos, cierres y portadas de «Te quiero, envíame dinero» (libro `tequiero`, colección Crímenes de hoy · 1).

Identidad visual (docs/tequiero.md): blanco hueso (#EDE8DF), gris carbón (#2B2B2B) y un único acento rojo
(#C8102E). Motivo: un chat de móvil GENÉRICO (burbujas, «escribiendo…», ticks de leído en rojo), sin logos de
ninguna app real y sin caras. Los mensajes salen de las ideas; nunca llevan años ni fechas con año.
"""
import os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import coleccion as C
T = C.T
W, AH = C.W, C.AH
F = T.FNT
ARCH = os.path.join(F, 'ArchivoBlack-Regular.ttf')
MONT = os.path.join(F, 'Montserrat-VF.ttf')
HUESO = (237, 232, 223)
CARBON = (43, 43, 43)
ROJO = (200, 16, 46)
GRIS = (128, 124, 118)
BURBUJA_EL = (255, 255, 255)
BURBUJA_YO = (222, 216, 205)
TITULO = 'Te quiero, envíame dinero'
SUB = 'Una estafa del amor contada desde los dos lados de la pantalla.'


def arch(s): return ImageFont.truetype(ARCH, s)


def mont(s, peso=600):
    f = ImageFont.truetype(MONT, s); f.set_variation_by_axes([peso]); return f


def ctext(d, cx, y, s, f, fill): d.text((cx - d.textlength(s, font=f) / 2, y), s, font=f, fill=fill)


def envolver(d, s, f, maxw):
    out = []
    for w_ in s.split():
        if out and d.textlength(out[-1] + ' ' + w_, font=f) <= maxw: out[-1] += ' ' + w_
        else: out.append(w_)
    return out


def papel(color=HUESO, seed=1, k=4, w=W, h=AH):
    return C.ruido_papel(w, h, color, seed=seed, k=k)


def _ticks(d, x, y, col=ROJO, s=1.0):
    """Doble tick de leído."""
    for dx in (0, 14 * s):
        d.line((x + dx, y + 10 * s, x + dx + 7 * s, y + 18 * s, x + dx + 20 * s, y), fill=col, width=int(4 * s))


def _puntos(d, x, y, t, col=GRIS, r=11):
    """Los tres puntos de «escribiendo…», animados."""
    for i in range(3):
        a = 0.5 + 0.5 * math.sin(t * 7 - i * 0.9)
        c = tuple(int(cc * (0.6 + 0.4 * a)) for cc in col)
        cy = y - r * 0.5 * a
        d.ellipse((x + i * r * 3.1 - r, cy - r, x + i * r * 3.1 + r, cy + r), fill=c)


# ---------------------------------------------------------------- el móvil
PX0, PY0, PX1, PY1 = 70, int(AH * 0.31), W - 70, int(AH * 0.95)   # deja arriba sitio para el gancho   # pantalla del móvil


def _movil(nombre='Daniel', estado='en línea'):
    """Fondo con un móvil genérico: cabecera con un círculo con la inicial (sin foto) y zona de chat."""
    base = papel(CARBON, seed=81, k=6)
    m = Image.new('RGB', (PX1 - PX0, PY1 - PY0), HUESO); md = ImageDraw.Draw(m)
    md.rectangle((0, 0, m.width, 170), fill=(250, 248, 244))
    md.line((0, 170, m.width, 170), fill=(214, 208, 198), width=3)
    md.ellipse((40, 40, 130, 130), fill=(208, 200, 188))
    ctext(md, 85, 58, (nombre or '?')[0].upper(), arch(46), CARBON)
    md.text((160, 44), nombre, font=mont(46, 700), fill=CARBON)
    if estado: md.text((160, 102), estado, font=mont(32, 500), fill=GRIS)
    md.rounded_rectangle((30, m.height - 120, m.width - 30, m.height - 30), radius=45, fill=(250, 248, 244), outline=(214, 208, 198), width=3)
    md.text((70, m.height - 96), 'Escribe un mensaje', font=mont(34, 500), fill=(170, 164, 156))
    mask = Image.new('L', m.size, 0); ImageDraw.Draw(mask).rounded_rectangle((0, 0, m.width, m.height), radius=60, fill=255)
    sh = Image.new('L', (W, AH), 0); ImageDraw.Draw(sh).rounded_rectangle((PX0 + 10, PY0 + 24, PX1 + 10, PY1 + 24), radius=60, fill=200)
    base = Image.composite(Image.new('RGB', (W, AH), (10, 10, 10)), base, sh.filter(ImageFilter.GaussianBlur(28)))
    ImageDraw.Draw(base).rounded_rectangle((PX0 - 18, PY0 - 18, PX1 + 18, PY1 + 18), radius=76, fill=(20, 20, 20))
    base.paste(m, (PX0, PY0), mask)
    return base


def _burbuja(d, lado, texto, y, f, hora=None, leido=False):
    """Dibuja una burbuja y devuelve su alto. lado: 'el' (entrante, izquierda) o 'yo' (saliente, derecha)."""
    maxw = int((PX1 - PX0) * 0.68)
    lines = envolver(d, texto, f, maxw)
    lh = int(f.size * 1.28)
    tw = max(d.textlength(l, font=f) for l in lines) if lines else 0
    bw, bh = int(tw + 64), int(len(lines) * lh + 76)
    bw = max(bw, 210)
    x0 = PX0 + 34 if lado == 'el' else PX1 - 34 - bw
    d.rounded_rectangle((x0, y, x0 + bw, y + bh), radius=34, fill=BURBUJA_EL if lado == 'el' else BURBUJA_YO)
    yy = y + 24
    for l in lines: d.text((x0 + 32, yy), l, font=f, fill=CARBON); yy += lh
    if hora:
        fh = mont(26, 500); hx = x0 + bw - 32 - d.textlength(hora, font=fh) - (44 if lado == 'yo' else 0)
        d.text((hx, y + bh - 42), hora, font=fh, fill=GRIS)
    if lado == 'yo': _ticks(d, x0 + bw - 70, y + bh - 40, ROJO if leido else GRIS, 1.0)
    return bh


def chat(mensajes=(('el', 'Hola, Marisa, ¿llegaste bien?'),), nombre='Daniel', estado='en línea', ritmo=1.3, desde=0.0,
         escribiendo=True, final_escribiendo=False):
    """Conversación que va apareciendo. mensajes: [[lado, texto], ...] o [[lado, texto, hora], ...].
    Antes de cada mensaje entrante salen los tres puntos de «escribiendo…»; los salientes se marcan como leídos
    (ticks rojos) al llegar la respuesta. Nunca pongas años en los mensajes."""
    base = _movil(nombre, estado); f = mont(48, 500)
    def fn(u, t):
        im = base.copy(); d = ImageDraw.Draw(im)
        y = PY0 + 210; visibles = []
        for i, m in enumerate(mensajes):
            t0 = desde + i * ritmo + (0.45 if (escribiendo and m[0] == 'el' and i > 0) else 0)   # el primero ya está al empezar
            if t >= t0: visibles.append(i)
        # Si no caben, se desplaza: se dibujan solo los últimos que quepan.
        alturas = {}
        for i in visibles:
            m = mensajes[i]; lines = envolver(d, m[1], f, int((PX1 - PX0) * 0.68))
            alturas[i] = len(lines) * int(f.size * 1.28) + 76 + 26
        tope = PY1 - 140 - (100 if escribiendo else 0)
        while visibles and y + sum(alturas[i] for i in visibles) > tope: visibles.pop(0)
        for i in visibles:
            m = mensajes[i]; hora = m[2] if len(m) > 2 else None
            leido = any(mensajes[j][0] == 'el' for j in range(i + 1, len(mensajes)) if j in visibles) or i < len(mensajes) - 1
            y += _burbuja(d, m[0], m[1], y, f, hora, leido and m[0] == 'yo') + 26
        # puntos de «escribiendo…» antes del siguiente entrante (o al final, si se pide)
        sig = len(visibles) and visibles[-1] + 1 or 0
        nxt = next((j for j in range(sig, len(mensajes))), None)
        t_nxt = desde + nxt * ritmo if nxt is not None else None
        if escribiendo and ((nxt is not None and nxt > 0 and mensajes[nxt][0] == 'el' and t_nxt <= t < t_nxt + 0.45)
                            or (final_escribiendo and nxt is None and t > desde + len(mensajes) * ritmo)):
            d.rounded_rectangle((PX0 + 34, y, PX0 + 34 + 190, y + 90), radius=40, fill=BURBUJA_EL)
            _puntos(d, PX0 + 34 + 60, y + 48, t, r=13)
            if estado is not None:
                d.rectangle((PX0 + 160, PY0 + 100, PX1 - 40, PY0 + 140), fill=(250, 248, 244))
                d.text((PX0 + 160, PY0 + 102), 'escribiendo…', font=mont(32, 500), fill=ROJO)
        return T.arr(im)
    return fn


def escribiendo(nombre='Daniel'):
    """Solo el móvil con «escribiendo…» y los tres puntos grandes: la espera."""
    base = _movil(nombre, '')
    def fn(u, t):
        im = base.copy(); d = ImageDraw.Draw(im)
        d.text((PX0 + 160, PY0 + 102), 'escribiendo…', font=mont(32, 500), fill=ROJO)
        cy = (PY0 + PY1) // 2
        d.rounded_rectangle((W / 2 - 190, cy - 90, W / 2 + 190, cy + 90), radius=80, fill=BURBUJA_EL)
        _puntos(d, W / 2 - 68, cy + 8, t, col=CARBON, r=22)
        return T.arr(im)
    return fn


def alarma(numero=1, titulo='Nunca hay una cita en persona', texto=''):
    """Tarjeta «Señal de alarma» en blanco hueso con el número en rojo."""
    base = papel(seed=83)
    def fn(u, t):
        im = base.copy(); d = ImageDraw.Draw(im); k = T.ease((t - 0.2) / 0.5)
        y = AH * 0.3 + (1 - k) * 30
        ctext(d, W / 2, y, 'SEÑAL DE ALARMA', mont(54, 800), ROJO)
        ctext(d, W / 2, y + 80, f'Nº {numero}', arch(200), ROJO)
        d.line((W / 2 - 140, y + 330, W / 2 + 140, y + 330), fill=CARBON, width=6)
        yy = y + 380
        for l in envolver(d, titulo, arch(72), 900): ctext(d, W / 2, yy, l, arch(72), CARBON); yy += 92
        yy += 30
        for l in envolver(d, texto, mont(46, 500), 880): ctext(d, W / 2, yy, l, mont(46, 500), CARBON); yy += 62
        return T.arr(im) * k + (1 - k) * np.array(HUESO) / 255
    return fn


def dato(cifra='300.000', texto='', fuente='', desde=0.3):
    """Una cifra real grande en carbón, subrayada en rojo, con su fuente."""
    base = papel(seed=85)
    def fn(u, t):
        im = base.copy(); d = ImageDraw.Draw(im); k = T.ease((t - desde) / 0.6)
        size = 200 if len(cifra) <= 8 else 150
        ctext(d, W / 2, AH * 0.34 + (1 - k) * 40, cifra, arch(size), CARBON)
        y = AH * 0.34 + size * 1.25
        ww = d.textlength(cifra, font=arch(size)) * T.ease((t - desde - 0.4) / 0.5)
        d.line((W / 2 - ww / 2, y - 20, W / 2 + ww / 2, y - 20), fill=ROJO, width=14)
        y += 30
        for l in envolver(d, texto, mont(52, 700), 880): ctext(d, W / 2, y, l, mont(52, 700), CARBON); y += 66
        if fuente:
            y += 24
            for l in envolver(d, 'Fuente: ' + fuente, mont(36, 500), 860): ctext(d, W / 2, y, l, mont(36, 500), GRIS); y += 48
        return T.arr(im) * k + (1 - k) * np.array(HUESO) / 255
    return fn


def lista_t(items=('Dejar de pagar', 'Llamar al banco'), titulo=None, ritmo=0.7):
    """Lista sobria con una marca roja por punto."""
    base = papel(seed=87)
    def fn(u, t):
        im = base.copy(); d = ImageDraw.Draw(im); y = AH * 0.3
        if titulo:
            for l in envolver(d, titulo, arch(70), 900): ctext(d, W / 2, y, l, arch(70), CARBON); y += 88
            y += 50
        n = int(max(0, t - 0.3) / ritmo) + 1
        for it in items[:n]:
            d.rectangle((110, y + 18, 136, y + 44), fill=ROJO)
            lines = envolver(d, it, mont(54, 600), 780)
            for l in lines: d.text((180, y), l, font=mont(54, 600), fill=CARBON); y += 68
            y += 46
        return T.arr(im)
    return fn


def ayuda():
    """Tarjeta del 017 del INCIBE (datos de docs/tequiero.md, tal cual)."""
    base = papel(seed=89); d = ImageDraw.Draw(base)
    ctext(d, W / 2, AH * 0.27, '¿DUDAS? PIDE AYUDA', mont(52, 800), ROJO)
    ctext(d, W / 2, AH * 0.32, '017', arch(300), CARBON)
    ctext(d, W / 2, AH * 0.52, 'Línea de ayuda en ciberseguridad', mont(46, 700), CARBON)
    ctext(d, W / 2, AH * 0.555, 'del INCIBE', mont(46, 700), CARBON)
    ctext(d, W / 2, AH * 0.62, 'Gratuita y confidencial', mont(44, 500), CARBON)
    ctext(d, W / 2, AH * 0.65, 'De 8:00 a 23:00, todos los días', mont(44, 500), CARBON)
    ctext(d, W / 2, AH * 0.70, 'WhatsApp 900 116 117 · Telegram @INCIBE017', mont(36, 500), GRIS)
    B = T.arr(base)
    def fn(u, t):
        k = T.ease((t - 0.1) / 0.4); return B * k + (1 - k) * np.array(HUESO) / 255
    return fn


def pantallas():
    """Una sala a oscuras con filas de pantallas encendidas, vista desde atrás: no se lee nada en ellas."""
    base = papel((14, 14, 16), seed=91, k=5); d = ImageDraw.Draw(base)
    rng = np.random.default_rng(7)
    for fila, (y, s) in enumerate([(AH * 0.62, 1.0), (AH * 0.48, 0.7), (AH * 0.38, 0.5)]):
        n = int(5 / s)
        for i in range(n):
            w_, h_ = 300 * s, 190 * s; x = (W - n * (w_ + 30 * s)) / 2 + i * (w_ + 30 * s)
            g = int(150 + rng.integers(0, 60))
            d.rectangle((x, y, x + w_, y + h_), fill=(g // 3, g // 2, g))
            for k in range(4): d.line((x + 20 * s, y + (40 + k * 34) * s, x + w_ * (0.4 + 0.5 * rng.random()), y + (40 + k * 34) * s),
                                      fill=(g // 2, int(g * 0.7), 255), width=int(8 * s))
            d.rectangle((x + w_ / 2 - 8 * s, y + h_, x + w_ / 2 + 8 * s, y + h_ + 40 * s), fill=(30, 30, 34))
            # cabezas y hombros en silueta (sin caras)
            cx = x + w_ / 2
            d.ellipse((cx - 50 * s, y + h_ + 60 * s, cx + 50 * s, y + h_ + 170 * s), fill=(6, 6, 8))
            d.rounded_rectangle((cx - 120 * s, y + h_ + 150 * s, cx + 120 * s, y + h_ + 360 * s), radius=int(70 * s), fill=(6, 6, 8))
    glow = base.filter(ImageFilter.GaussianBlur(30))
    img = Image.blend(base, glow, 0.35)
    def fn(u, t):
        a = T.arr(T.kenburns(img, u, 1.0, 1.08, (0.5, 0.5), (0.5, 0.47)))
        return a * (0.92 + 0.08 * math.sin(t * 9) * (math.sin(t * 2.3) > 0.6))
    return fn


def cubierta_t():
    """La cubierta (real si está en assets/cubiertas/tequiero.jpg; si no, la dibujada) sobre fondo carbón."""
    return C.still(_libro(), 1.0, 1.05, (0.5, 0.5), (0.5, 0.5), luz=None, amb=1.0)


FONDOS = dict(chat=chat, escribiendo=escribiendo, alarma=alarma, dato_t=dato, lista_t=lista_t, ayuda=ayuda,
              pantallas=pantallas, cubierta_t=cubierta_t)
C.FONDOS.update(FONDOS)


# ---------------------------------------------------------------- cubierta, cierres y portada
def _ruta_cub(): return os.path.join(T.A_, 'cubiertas', 'tequiero.jpg')


def _cubierta_dibujada():
    w, h = 1600, 2560
    img = C.ruido_papel(w, h, HUESO, seed=93, k=4); d = ImageDraw.Draw(img)
    ctext(d, w / 2, 200, 'CRÍMENES DE HOY · 1', mont(56, 700), GRIS)
    # burbujas
    d.rounded_rectangle((220, 520, 1180, 760), radius=70, fill=(255, 255, 255))
    d.text((290, 590), 'Te quiero.', font=mont(96, 600), fill=CARBON)
    d.rounded_rectangle((420, 840, 1380, 1250), radius=70, fill=BURBUJA_YO)
    d.text((490, 910), 'Envíame', font=mont(96, 600), fill=CARBON)
    d.text((490, 1040), 'dinero.', font=mont(96, 600), fill=ROJO)
    _ticks(d, 1210, 1180, ROJO, 2.2)
    for i in range(3): d.ellipse((330 + i * 80 - 24, 1400 - 24, 330 + i * 80 + 24, 1400 + 24), fill=GRIS)
    yy = 1700
    for l in envolver(d, SUB, mont(60, 500), 1200): ctext(d, w / 2, yy, l, mont(60, 500), CARBON); yy += 80
    ctext(d, w / 2, h - 260, 'TEO LARREA', arch(100), CARBON)
    return img


def _libro():
    pw, ph = 1350, 2400; k = pw / W
    img = C.ruido_papel(pw, ph, CARBON, seed=95, k=4)
    cov = Image.open(_ruta_cub()).convert('RGB') if os.path.exists(_ruta_cub()) else _cubierta_dibujada()
    hh = int(1400 * k); ww = int(hh * cov.width / cov.height); cov = cov.resize((ww, hh), Image.LANCZOS)
    x0, y0 = (pw - ww) // 2, int(ph * 0.45 - hh / 2)
    sh = Image.new('L', (pw, ph), 0); ImageDraw.Draw(sh).rectangle((x0 + 20, y0 + 30, x0 + ww + 20, y0 + hh + 30), fill=200)
    img = Image.composite(Image.new('RGB', img.size, (8, 8, 8)), img, sh.filter(ImageFilter.GaussianBlur(40)))
    img.paste(cov, (x0, y0))
    return img


def escena_titulo():
    img = _libro()
    def fn(u, t): return T.arr(T.kenburns(img, u, 1.0, 1.06, (0.5, 0.47), (0.5, 0.46)))
    return fn


def escena_cta():
    base = C.ruido_papel(W, AH, HUESO, seed=97, k=4); d = ImageDraw.Draw(base)
    ctext(d, W / 2, AH * 0.19, 'TE QUIERO,', arch(84), CARBON)
    ctext(d, W / 2, AH * 0.245, 'ENVÍAME DINERO', arch(84), ROJO)
    ctext(d, W / 2, AH * 0.34, 'ENLACE EN LA BIO', arch(96), CARBON)
    d.rectangle((W / 2 - 160, AH * 0.415, W / 2 + 160, AH * 0.415 + 10), fill=ROJO)
    ctext(d, W / 2, AH * 0.45, 'KINDLE Y TAPA BLANDA', mont(66, 800), CARBON)
    ctext(d, W / 2, AH * 0.495, 'EN AMAZON', mont(66, 800), CARBON)
    ctext(d, W / 2, AH * 0.57, 'También en Kindle Unlimited', mont(48, 500), GRIS)
    B = T.arr(base)
    def fn(u, t):
        k = T.ease((t - 0.1) / 0.4); return B * k + (1 - k) * np.array(HUESO) / 255
    return fn


def asegurar_cierres():
    os.makedirs(C.ESC, exist_ok=True)
    a, b = os.path.join(C.ESC, 'tequiero_titulo.mp4'), os.path.join(C.ESC, 'tequiero_cta.mp4')
    if not os.path.exists(a): C._enc(a, 5.0, escena_titulo())
    if not os.path.exists(b): C._enc(b, 4.0, escena_cta())
    return [os.path.join(C.ESC, 'a20.mp4'), a, b]


def portada(idea, path):
    fn = C.fondo(idea['portada'])
    a = np.clip(fn(0.7, 4.0), 0, 1)
    img = Image.fromarray((a * 255).astype(np.uint8)); d = ImageDraw.Draw(img)
    size = 92; f = arch(size); lines = envolver(d, idea['gancho'], f, 960)
    while len(lines) > 3 and size > 60:
        size -= 6; f = arch(size); lines = envolver(d, idea['gancho'], f, 960)
    alto = 190 + len(lines) * size * 1.18 + 40
    d.rectangle((0, 0, W, alto), fill=CARBON)
    ctext(d, W / 2, 76, 'TE QUIERO, ENVÍAME DINERO', mont(46, 800), ROJO)
    y = 180
    red = {r.strip('.,:;¿?¡!«»').upper() for r in idea.get('rojo', [])}
    for l in lines:
        hot = any(w_.strip('.,:;¿?¡!«»').upper() in red for w_ in l.split())
        ctext(d, W / 2, y, l, f, ROJO if hot and len(l.split()) <= 3 else HUESO); y += size * 1.18
    fb = arch(64); t = 'ENLACE EN LA BIO'; w_ = d.textlength(t, font=fb); x0 = (W - w_) / 2 - 50
    d.rounded_rectangle((x0, 1640, x0 + w_ + 100, 1760), radius=60, fill=ROJO)
    d.text((x0 + 50, 1655), t, font=fb, fill=HUESO)
    img.save(path, quality=90)
