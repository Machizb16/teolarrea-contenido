"""Fondos, cierres y portadas de «Cómo sobrevivir emocionalmente a la era de la hiperconexión» (libro `hiper`).

Identidad visual de la cubierta: fondo crema, verde oscuro, terracota, letra de palo seco en negrita
e icono de un interruptor en OFF. Todo dibujado con PIL/numpy.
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
CREMA = (242, 235, 223)
VERDE = (29, 59, 58)
TERRA = (196, 104, 58)
TINTA = (24, 40, 39)
TITULO = 'Cómo sobrevivir emocionalmente a la era de la hiperconexión'
SUB = 'Claves prácticas para proteger tu mente, tu atención y tus vínculos en un mundo que nunca se desconecta'


def arch(s): return ImageFont.truetype(ARCH, s)


def mont(s, peso=700):
    f = ImageFont.truetype(MONT, s); f.set_variation_by_axes([peso]); return f


def ctext(d, cx, y, s, f, fill): d.text((cx - d.textlength(s, font=f) / 2, y), s, font=f, fill=fill)


def envolver(d, s, f, maxw):
    out = []
    for w_ in s.split():
        if out and d.textlength(out[-1] + ' ' + w_, font=f) <= maxw: out[-1] += ' ' + w_
        else: out.append(w_)
    return out


def papel(color=CREMA, seed=1, k=5, w=W, h=AH):
    return C.ruido_papel(w, h, color, seed=seed, k=k)


def plano(img, z1=1.05, luz=0.15):
    """Plano fijo con empuje suave y una viñeta ligera (sin oscurecer el crema)."""
    v = (1 - luz * (((NX - 0.5) * 2) ** 2 + ((NY - 0.5) * 2) ** 2) / 2)[..., None]
    def fn(u, t):
        return T.arr(T.kenburns(img, u, 1.0, z1, (0.5, 0.5), (0.5, 0.5))) * v
    return fn


def _interruptor(d, cx, cy, s, on, col_on=TERRA):
    """Icono de interruptor (como el de la cubierta). on=0..1 posición de la palanca."""
    w, h = 1.9 * s, s
    d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), radius=h / 2,
                        fill=col_on if on > 0.5 else (214, 204, 188), outline=VERDE, width=max(4, int(s * 0.06)))
    x = cx - w / 2 + h / 2 + (w - h) * on
    d.ellipse((x - h * 0.4, cy - h * 0.4, x + h * 0.4, cy + h * 0.4), fill=(250, 246, 238), outline=VERDE, width=max(3, int(s * 0.05)))


# ---------------------------------------------------------------- fondos
def interruptor(desde=1.0, texto='OFF'):
    """El interruptor de la cubierta, que pasa de ON a OFF."""
    base = papel(seed=3)
    def fn(u, t):
        im = base.copy(); d = ImageDraw.Draw(im)
        k = T.ease((t - desde) / 0.5)
        _interruptor(d, W / 2, AH * 0.48, 300, 1 - k)
        ctext(d, W / 2, AH * 0.58, 'ON' if k < 0.5 else texto, arch(130), TERRA if k < 0.5 else VERDE)
        return T.arr(im)
    return fn


def movil(notis=('Nuevo mensaje', '3 me gusta', 'Te han mencionado', 'Oferta solo hoy', 'Nuevo vídeo', 'Recordatorio'), ritmo=0.55):
    """Un móvil sobre fondo verde al que no paran de llegarle avisos."""
    base = papel(VERDE, seed=5, k=4); bd = ImageDraw.Draw(base)
    pw, ph = 600, 980; x0, y0 = (W - pw) / 2, AH * 0.36
    bd.rounded_rectangle((x0, y0, x0 + pw, y0 + ph), radius=70, fill=(14, 22, 22), outline=(200, 190, 176), width=10)
    bd.rounded_rectangle((x0 + 26, y0 + 60, x0 + pw - 26, y0 + ph - 60), radius=40, fill=(40, 58, 57))
    bd.text((x0 + 60, y0 + 110), '12:47', font=mont(90, 600), fill=CREMA)
    def fn(u, t):
        im = base.copy(); d = ImageDraw.Draw(im); n = min(len(notis), int(t / ritmo) + 1)
        for i in range(n):
            y = y0 + 250 + i * 110
            d.rounded_rectangle((x0 + 46, y, x0 + pw - 46, y + 92), radius=22, fill=(236, 228, 214))
            d.ellipse((x0 + 66, y + 24, x0 + 110, y + 68), fill=TERRA)
            d.text((x0 + 128, y + 28), notis[i], font=mont(34, 600), fill=TINTA)
        if n:
            d.ellipse((x0 + pw - 70, y0 - 30, x0 + pw + 30, y0 + 70), fill=TERRA)
            ctext(d, x0 + pw - 20, y0 - 18, str(n), mont(60, 800), CREMA)
        return T.arr(im)
    return fn


def respira(fases=(('INHALA', 4), ('RETÉN', 7), ('EXHALA', 8))):
    """Círculo que crece y decrece al ritmo de la respiración 4-7-8."""
    base = papel(seed=7)
    total = sum(s for _, s in fases)
    def fn(u, t):
        tt = t % total; acc = 0
        for nombre, s in fases:
            if tt < acc + s: break
            acc += s
        p = (tt - acc) / s
        r = {'INHALA': 120 + 230 * p, 'RETÉN': 350, 'EXHALA': 350 - 230 * p}[nombre]
        im = base.copy(); d = ImageDraw.Draw(im); cx, cy = W / 2, AH * 0.56
        d.ellipse((cx - r - 30, cy - r - 30, cx + r + 30, cy + r + 30), fill=(232, 214, 196))
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=TERRA)
        e = min(1.0, r / 270)   # la letra encoge con el círculo
        ctext(d, cx, cy - 90 * e, nombre, arch(int(84 * e)), CREMA)
        ctext(d, cx, cy + 10 * e, str(s - int(tt - acc)), arch(int(120 * e)), CREMA)
        return T.arr(im)
    return fn


def dato(cifra='23 min', texto='', fuente='', desde=0.3):
    """Una cifra grande en terracota con su explicación y su fuente."""
    base = papel(seed=9)
    def fn(u, t):
        im = base.copy(); d = ImageDraw.Draw(im); k = T.ease((t - desde) / 0.6)
        size = 240 if len(cifra) <= 6 else 180
        f = arch(size); ctext(d, W / 2, AH * 0.36 + (1 - k) * 40, cifra, f, TERRA)
        y = AH * 0.36 + size * 1.25
        for l in envolver(d, texto, mont(56, 700), 860):
            ctext(d, W / 2, y, l, mont(56, 700), VERDE); y += 70
        if fuente:
            y += 30
            for l in envolver(d, fuente, mont(36, 500), 860):
                ctext(d, W / 2, y, l, mont(36, 500), (120, 112, 100)); y += 46
        return T.arr(im) * k + (1 - k) * np.array(CREMA) / 255
    return fn


def lista(items, ritmo=0.7, titulo=None, check=True):
    """Lista que se va completando, con casillas que se marcan."""
    base = papel(seed=11)
    def fn(u, t):
        im = base.copy(); d = ImageDraw.Draw(im); y = AH * 0.36
        if titulo:
            ctext(d, W / 2, y, titulo, arch(72), VERDE); y += 130
        n = int(max(0, t - 0.3) / ritmo) + 1
        for i, it in enumerate(items[:n]):
            d.rounded_rectangle((110, y + 6, 170, y + 66), radius=10, outline=VERDE, width=6)
            if check and (t - 0.3 - i * ritmo) > 0.35:
                d.line((122, y + 36, 138, y + 54, 162, y + 16), fill=TERRA, width=9)
            ls = envolver(d, it, mont(50, 700), 760)
            for j, l in enumerate(ls): d.text((200, y + j * 60), l, font=mont(50, 700), fill=TINTA)
            y += max(1, len(ls)) * 60 + 44
        return T.arr(im)
    return fn


def stop():
    """La técnica STOP, letra a letra."""
    base = papel(seed=13)
    pal = [('S', 'Para'), ('T', 'Toma aire'), ('O', 'Observa'), ('P', 'Prosigue')]
    def fn(u, t):
        im = base.copy(); d = ImageDraw.Draw(im); n = min(4, int(max(0, t - 0.2) / 0.6) + 1)
        for i in range(n):
            y = AH * 0.36 + i * 230
            d.rounded_rectangle((120, y, 320, y + 200), radius=30, fill=TERRA if i == 0 else VERDE)
            ctext(d, 220, y + 12, pal[i][0], arch(150), CREMA)
            d.text((370, y + 58), pal[i][1], font=mont(76, 800), fill=TINTA)
        return T.arr(im)
    return fn


def cuello(kg='27 kg'):
    """Silueta de perfil que va inclinando la cabeza sobre el móvil."""
    base = papel(seed=15)
    def fn(u, t):
        im = base.copy(); d = ImageDraw.Draw(im)
        a = math.radians(60 * T.ease(t / 2.5))
        cx, cy = W * 0.24, AH * 0.62
        d.line((cx, cy, cx, cy + 520), fill=VERDE, width=46)
        nx, ny = cx + 120 * math.sin(a), cy - 120 * math.cos(a)
        d.line((cx, cy, nx, ny), fill=VERDE, width=40)
        hx, hy = nx + 100 * math.sin(a), ny - 100 * math.cos(a)
        d.ellipse((hx - 100, hy - 100, hx + 100, hy + 100), fill=VERDE)
        d.line((cx, cy + 120, cx + 190, cy + 60), fill=VERDE, width=34)
        d.rounded_rectangle((cx + 180, cy + 10, cx + 230, cy + 110), radius=12, fill=TERRA)
        k = T.ease((t - 2.0) / 0.5)
        if k > 0:
            ctext(d, W * 0.74, AH * 0.44, f'{int(60 * T.ease(t / 2.5))}°', arch(90), TERRA)
            ctext(d, W * 0.74, AH * 0.52, kg, arch(120), TERRA)
        return T.arr(im)
    return fn


def mesa():
    """Dos tazas y un móvil en medio de la mesa."""
    base = papel((214, 190, 160), seed=17, k=9); d = ImageDraw.Draw(base)
    for cx in (W * 0.22, W * 0.78):
        cy = AH * 0.55
        d.ellipse((cx - 120, cy - 120, cx + 120, cy + 120), fill=CREMA, outline=(160, 140, 116), width=6)
        d.ellipse((cx - 80, cy - 80, cx + 80, cy + 80), fill=(92, 60, 40))
        d.ellipse((cx + 110, cy - 30, cx + 170, cy + 30), outline=CREMA, width=18)
    d.rounded_rectangle((W / 2 - 110, AH * 0.47, W / 2 + 110, AH * 0.63), radius=26, fill=(14, 22, 22))
    d.rounded_rectangle((W / 2 - 92, AH * 0.48, W / 2 + 92, AH * 0.62), radius=16, fill=(40, 58, 57))
    base_a = T.arr(base)
    glow = C.lamp(0.5, 0.55, 0.12, 0.08) * np.array([0.15, 0.2, 0.22])
    def fn(u, t):
        return np.clip(base_a + glow * (0.5 + 0.5 * math.sin(t * 3)), 0, 1)
    return fn


def noche(hora='23:47'):
    """Dormitorio de noche: el móvil se queda fuera y el reloj marca la hora."""
    sky = np.zeros((AH, W, 3), np.float32) + np.array(VERDE) / 255 * 0.55
    img = Image.fromarray((sky * 255).astype(np.uint8)); d = ImageDraw.Draw(img)
    d.ellipse((W * 0.66, AH * 0.12, W * 0.66 + 150, AH * 0.12 + 150), fill=(242, 228, 190))
    d.ellipse((W * 0.66 + 45, AH * 0.12 - 10, W * 0.66 + 195, AH * 0.12 + 140), fill=tuple(int(c * 0.55) for c in VERDE))
    d.rectangle((0, AH * 0.68, W, AH), fill=(20, 38, 37))
    d.rounded_rectangle((W * 0.1, AH * 0.6, W * 0.9, AH * 0.74), radius=30, fill=(232, 222, 206))
    d.rounded_rectangle((W * 0.14, AH * 0.56, W * 0.42, AH * 0.62), radius=26, fill=CREMA)
    ctext(d, W / 2, AH * 0.38, hora, arch(200), TERRA)
    return plano(img, 1.06, 0.3)


def reloj2020():
    """Regla 20-20-20: tres tarjetas que aparecen una a una."""
    base = papel(seed=19)
    tarjetas = [('20', 'minutos de pantalla'), ('20', 'segundos de pausa'), ('6 m', 'mirar a lo lejos')]
    def fn(u, t):
        im = base.copy(); d = ImageDraw.Draw(im); n = min(3, int(max(0, t - 0.2) / 0.7) + 1)
        for i in range(n):
            y = AH * 0.36 + i * 250
            d.rounded_rectangle((110, y, W - 110, y + 210), radius=30, fill=VERDE if i != 1 else TERRA)
            ctext(d, 280, y + 40, tarjetas[i][0], arch(110), CREMA)
            d.text((420, y + 80), tarjetas[i][1], font=mont(44, 700), fill=CREMA)
        return T.arr(im)
    return fn


def cubierta_h():
    """La cubierta (real si está en assets/cubiertas/hiper.jpg) sobre fondo verde."""
    return C.still(_libro(), 1.0, 1.05, (0.5, 0.5), (0.5, 0.5), luz=None, amb=1.0)


FONDOS = dict(interruptor=interruptor, movil=movil, respira=respira, dato=dato, lista=lista, stop=stop, cuello=cuello,
              mesa=mesa, noche=noche, reloj2020=reloj2020)
C.FONDOS.update({k + '_h' if k in C.FONDOS else k: v for k, v in FONDOS.items()})
C.FONDOS['cubierta_h'] = cubierta_h


# ---------------------------------------------------------------- cubierta, cierres y portada
def _ruta_cub(): return os.path.join(T.A_, 'cubiertas', 'hiper.jpg')


def _cubierta_dibujada():
    w, h = 1600, 2560
    img = C.ruido_papel(w, h, CREMA, seed=21, k=4); d = ImageDraw.Draw(img)
    y = 300
    for l in ['CÓMO', 'SOBREVIVIR', 'EMOCIONALMENTE']:
        ctext(d, w / 2, y, l, arch(170 if l != 'EMOCIONALMENTE' else 140), VERDE); y += 210
    ctext(d, w / 2, y + 20, 'a la era de la', mont(90, 600), VERDE); y += 160
    ctext(d, w / 2, y, 'HIPERCONEXIÓN', arch(170), TERRA); y += 300
    _interruptor(d, w / 2, y + 180, 260, 0.0)
    ctext(d, w / 2, y + 360, 'OFF', arch(90), VERDE)
    yy = h - 560
    for l in envolver(d, SUB, mont(56, 500), 1200):
        ctext(d, w / 2, yy, l, mont(56, 500), TINTA); yy += 72
    ctext(d, w / 2, h - 220, 'TEO LARREA', arch(90), VERDE)
    return img


def _libro():
    """Cubierta (real si existe; si no, la dibujada) sobre fondo verde, para el cierre."""
    pw, ph = 1350, 2400; k = pw / W
    img = C.ruido_papel(pw, ph, VERDE, seed=23, k=4)
    cov = Image.open(_ruta_cub()).convert('RGB') if os.path.exists(_ruta_cub()) else _cubierta_dibujada()
    hh = int(1400 * k); ww = int(hh * cov.width / cov.height); cov = cov.resize((ww, hh), Image.LANCZOS)
    x0, y0 = (pw - ww) // 2, int(ph * 0.45 - hh / 2)
    sh = Image.new('L', (pw, ph), 0); ImageDraw.Draw(sh).rectangle((x0 + 20, y0 + 30, x0 + ww + 20, y0 + hh + 30), fill=180)
    img = Image.composite(Image.new('RGB', img.size, (6, 14, 14)), img, sh.filter(ImageFilter.GaussianBlur(40)))
    img.paste(cov, (x0, y0)); d = ImageDraw.Draw(img)
    ctext(d, pw / 2, y0 + hh + 70, 'Un libro de Teo Larrea', mont(54, 600), CREMA)
    return img


def escena_titulo():
    img = _libro()
    def fn(u, t):
        return T.arr(T.kenburns(img, u, 1.0, 1.06, (0.5, 0.47), (0.5, 0.46)))
    return fn


def escena_cta():
    base = C.ruido_papel(W, AH, CREMA, seed=25, k=4); d = ImageDraw.Draw(base)
    _interruptor(d, W / 2, AH * 0.24, 130, 0.0)
    ctext(d, W / 2, AH * 0.31, 'ENLACE EN LA BIO', arch(96), VERDE)
    d.rectangle((W / 2 - 160, AH * 0.385, W / 2 + 160, AH * 0.385 + 8), fill=TERRA)
    ctext(d, W / 2, AH * 0.42, 'KINDLE Y TAPA BLANDA', mont(66, 800), TINTA)
    ctext(d, W / 2, AH * 0.465, 'EN AMAZON', mont(66, 800), TINTA)
    y = AH * 0.55
    for l in envolver(d, '«' + TITULO + '»', mont(46, 600), 900):
        ctext(d, W / 2, y, l, mont(46, 600), (90, 84, 76)); y += 60
    B = T.arr(base)
    def fn(u, t):
        k = T.ease((t - 0.1) / 0.4); return B * k + (1 - k) * np.array(CREMA) / 255
    return fn


def asegurar_cierres():
    os.makedirs(C.ESC, exist_ok=True)
    a, b = os.path.join(C.ESC, 'hiper_titulo.mp4'), os.path.join(C.ESC, 'hiper_cta.mp4')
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
    d.rectangle((0, 0, W, alto), fill=VERDE)
    _interruptor(d, W / 2, 110, 60, 0.0)
    y = 190
    red = {r.strip('.,:;¿?¡!«»').upper() for r in idea.get('rojo', [])}
    for l in lines:
        hot = any(w_.strip('.,:;¿?¡!«»').upper() in red for w_ in l.split())
        ctext(d, W / 2, y, l, f, (238, 150, 110) if hot and len(l.split()) <= 3 else CREMA); y += size * 1.18
    fb = arch(64); t = 'ENLACE EN LA BIO'; w_ = d.textlength(t, font=fb); x0 = (W - w_) / 2 - 50
    d.rounded_rectangle((x0, 1640, x0 + w_ + 100, 1760), radius=60, fill=TERRA)
    d.text((x0 + 50, 1655), t, font=fb, fill=CREMA)
    ctext(d, W / 2, 1790, 'Kindle y tapa blanda en Amazon', mont(40, 600), VERDE)
    img.save(path, quality=90)
