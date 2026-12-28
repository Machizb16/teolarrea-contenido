"""Estilo realista de todos los vídeos: tomas renderizadas con Blender (assets/tomas/<libro>_a.mp4 y _b.mp4, 10 s cada una).

  toma a: el libro real sobre la mesa.   toma b: detalle de los objetos, con el libro en primer término.
Los fondos dibujados que solo decoran se sustituyen por la toma; los que llevan contenido (preguntas, datos, chats, fotos,
retos...) se ven como una tarjeta sobre la toma desenfocada. Las tomas se crean con blender/ (ver CLAUDE.md); si faltan las de
un libro, diario.py usa los fondos dibujados de siempre.
"""
import os, subprocess
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont
import coleccion as C
T = C.T
W, AH = C.W, C.AH
DIR = os.path.join(T.A_, 'tomas'); FPS = T.FPS; DUR = 10.0
CUB = {'cubierta', 'cubierta_h', 'cubierta_k', 'cubierta_t', 'cubierta_n'}
DECOR = {'walter_front', 'walter_face', 'walter_prof', 'garage_shelf', 'garage_window', 'garage_wide', 'kenn', 'ghost', 'desert',
         'lights', 'headlights', 'hangar_door', 'faro', 'tipos', 'llave_carta', 'telefono', 'sobre', 'pueblo', 'oraculo', 'noche',
         'mesa', 'carro', 'pantallas', 'carpeta', 'sobre_n', 'manta', 'cepillos'}
ESC = 0.84   # tamaño de la tarjeta
F = T.FNT
ANTON, BEBAS, COURB = C.ANTON, T.BEBAS, T.COURB
ARCH, MONT = os.path.join(F, 'ArchivoBlack-Regular.ttf'), os.path.join(F, 'Montserrat-VF.ttf')
CREMA, TINTA, ROJO = (246, 239, 228), (44, 38, 36), (190, 30, 38)
# fuente de titulares, color de acento, título para la portada
LIB = dict(nadie=(BEBAS, 1.12, ROJO, 'NADIE SE VA DEL TODO'), abras=(ANTON, .92, ROJO, 'NO ABRAS ESTE LIBRO'), mires=(ANTON, .92, ROJO, 'NO MIRES ESTE LIBRO'),
           creas=(ANTON, .92, ROJO, 'NO CREAS ESTE LIBRO'), elijas=(ANTON, .92, ROJO, 'NO ELIJAS ESTE LIBRO'), leas=(ANTON, .92, ROJO, 'NO LEAS ESTE LIBRO'),
           hiper=(ARCH, .80, (176, 92, 54), 'CÓMO SOBREVIVIR A LA HIPERCONEXIÓN'), cuenta=(ARCH, .80, (30, 52, 96), 'HAZ LA CUENTA'),
           tequiero=(ARCH, .80, ROJO, 'TE QUIERO, ENVÍAME DINERO'), nosotros=(COURB, .86, ROJO, 'EXPEDIENTE NOSOTROS'))


def ruta(libro, cam): return os.path.join(DIR, f'{libro}_{cam}.mp4')
def hay(libro): return all(os.path.exists(ruta(libro, c)) for c in 'ab')


class Toma:
    """Lee la toma en orden, a partir del segundo `ini`. fn(u, t) -> imagen float 0..1 de W x AH."""
    def __init__(s, libro, cam, ini=0.0, dur=4.0, borrosa=False):
        s.f = ruta(libro, cam); s.b = borrosa; s.vel = min(1.0, (DUR - 0.1) / max(dur, .1)); s.ini = min(ini, max(0.0, DUR - 0.1 - dur * s.vel)); s.p = None; s.n = -1; s.im = None
    def _abrir(s, n):
        if s.p: s.p.kill(); s.p.wait()
        s.p = subprocess.Popen(['ffmpeg', '-v', 'quiet', '-ss', f'{n / FPS:.4f}', '-i', s.f, '-vf', f'scale={W}:{AH}:flags=lanczos', '-r', str(FPS),
                                '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE); s.n = n - 1
    def cerrar(s):
        if s.p: s.p.kill(); s.p.wait(); s.p = None
    def __call__(s, u, t):
        n = max(0, min(int(DUR * FPS) - 2, round((s.ini + t * s.vel) * FPS)))
        if s.p is None or n < s.n or n > s.n + 45: s._abrir(n)
        while s.n < n:
            d = s.p.stdout.read(W * AH * 3)
            if len(d) < W * AH * 3: break
            s.im = np.frombuffer(d, np.uint8).reshape(AH, W, 3); s.n += 1
        a = s.im
        if s.b:
            q = cv2.GaussianBlur(cv2.resize(a, (W // 6, AH // 6), interpolation=cv2.INTER_AREA), (0, 0), 5); a = cv2.convertScaleAbs(cv2.resize(q, (W, AH), interpolation=cv2.INTER_LINEAR), alpha=0.72)
        return a.astype(np.float32) / 255


def _mascara():
    w, h = int(W * ESC), int(AH * ESC); m = Image.new('L', (W, AH), 0); x, y = (W - w) // 2, (AH - h) // 2
    ImageDraw.Draw(m).rounded_rectangle((x, y, x + w - 1, y + h - 1), 34, fill=255); m = np.asarray(m).astype(np.float32) / 255
    s = cv2.GaussianBlur(np.roll(m, 26, 0), (0, 0), 34)
    return x, y, w, h, m[..., None], (1 - .60 * s)[..., None]


_M = None
def tarjeta(fn, toma):
    global _M
    if _M is None: _M = _mascara()
    x, y, w, h, m, s = _M
    def f(u, t):
        bg = toma(u, t) * s; c = cv2.resize(np.clip(fn(u, t), 0, 1).astype(np.float32), (w, h), interpolation=cv2.INTER_AREA)
        full = np.zeros_like(bg); full[y:y + h, x:x + w] = c
        return bg * (1 - m) + full * m
    return f


SUELTAS = {'dos', 'pregunta', 'lista_n', 'polaroids'}   # de nosotros: papeles sueltos sobre la toma, sin panel detrás


def suelta(crear, toma):
    import nosotros as NS
    NS.SUELTO = True
    try: fn = crear()
    finally: NS.SUELTO = False
    def f(u, t):
        c = np.clip(fn(u, t), 0, 1).astype(np.float32); v = np.clip(c[..., 1] - np.maximum(c[..., 0], c[..., 2]), 0, 1); al = 1 - v
        so = cv2.GaussianBlur(cv2.resize(np.roll(al, 26, 0), (W // 4, AH // 4), interpolation=cv2.INTER_AREA), (0, 0), 8); so = cv2.resize(so, (W, AH))[..., None]
        c[..., 1] -= v   # quita el verde; el resto ya viene multiplicado por alfa
        return toma(u, t) * (1 - .55 * so) * (1 - al[..., None]) + c
    return f


def clave(spec): return spec if isinstance(spec, str) else next(iter(spec))
def es_decorado(spec): return clave(spec) in DECOR or spec == 'camara'


def planos(idea, libro, fondo):
    """Lista de (fn_creador, dur, texto) y posiciones del texto, con el estilo realista."""
    import random
    r = random.Random(idea['id']); shots = []; pos = []; cams = 0
    for i, p in enumerate(idea['planos']):
        d = p.get('dur', 3.7); sp = p['fondo']; tx = p.get('texto'); ini = r.uniform(0, max(0.0, DUR - .2 - d))
        if clave(sp) in CUB or es_decorado(sp):
            cam = 'a' if clave(sp) in CUB and i else ('b' if i == 0 or cams % 2 else 'a'); cams += 1
            shots.append(((lambda c=cam, s=ini, d=d: Toma(libro, c, s, d)), d, tx)); pos.append(0.70 if i == 0 else 0.17)
        elif libro == 'nosotros' and clave(sp) in SUELTAS:
            shots.append(((lambda s=ini, d=d, sp=sp: suelta(lambda: fondo(sp, d), Toma(libro, 'b', s, d, True))), d, tx)); q = p.get('pos') or .56
            pos.append(.27 if clave(sp) == 'dos' else q - (.02 if q > .8 else .045 if q < .36 else 0))
        else:
            shots.append(((lambda s=ini, d=d, sp=sp: tarjeta(fondo(sp, d), Toma(libro, 'b', s, d, True))), d, tx))
            q = p.get('pos') or .56; pos.append(.5 + (q - .5) * ESC - (.045 if q < .36 else 0))
    return shots, pos


# ---------------------------------------------------------------- cierre y portada
def fuente(libro, s):
    f, k, _, _ = LIB[libro]; return ImageFont.truetype(f, int(s * k))


def mont(s, peso=600):
    f = ImageFont.truetype(MONT, s); f.set_variation_by_axes([peso]); return f


def _ct(d, y, t, f, c): d.text(((W - d.textlength(t, font=f)) / 2, y), t, font=f, fill=c)


def _lineas_cta(libro):
    if libro == 'nosotros':
        import nosotros as NS
        return NS.frase_estado().upper(), 'Libro en tapa blanda', None, NS.ESTADO != 'pendiente'
    return 'LO TIENES EN AMAZON', 'Kindle y tapa blanda', (None if libro in ('hiper', 'nadie') else 'Gratis con Kindle Unlimited'), True


def _cta(libro):
    toma = Toma(libro, 'b', 4.0, 4.0, True); ac = LIB[libro][2]; a, b, c, enlace = _lineas_cta(libro)
    x0, y0, x1 = 90, 560, W - 90; y1 = y0 + 560 + (70 if c else 0); capa = Image.new('RGBA', (W, AH), (0, 0, 0, 0)); d = ImageDraw.Draw(capa)
    d.rounded_rectangle((x0, y0, x1, y1), 30, fill=CREMA + (255,)); s = 104
    while d.textlength(a, font=fuente(libro, s)) > x1 - x0 - 90: s -= 2
    _ct(d, y0 + 70, a, fuente(libro, s), TINTA); d.rectangle((W / 2 - 90, y0 + 222, W / 2 + 90, y0 + 230), fill=ac); _ct(d, y0 + 262, b, mont(52, 600), TINTA); y = y0 + 340
    if c: _ct(d, y, c, mont(42, 500), ac); y += 70
    if enlace:
        f = fuente(libro, 72); w = d.textlength('ENLACE EN LA BIO', font=f); d.rounded_rectangle((W / 2 - w / 2 - 48, y + 32, W / 2 + w / 2 + 48, y + 152), 20, fill=ac)
        bb = f.getbbox('ENLACE'); d.text((W / 2 - w / 2, y + 92 - (bb[1] + bb[3]) / 2), 'ENLACE EN LA BIO', font=f, fill=(255, 255, 255))
    if libro == 'nadie':
        for k, l in enumerate(('Obra de ficción inspirada en los relatos', 'y leyendas sobre el Área 51.')): _ct(d, y1 + 40 + k * 46, l, mont(34, 500), (232, 228, 222))
    arr = np.asarray(capa).astype(np.float32) / 255; al = arr[..., 3:]; so = cv2.GaussianBlur(np.roll(al[..., 0], 22, 0), (0, 0), 30)[..., None]
    def fn(u, t):
        k = T.ease((t - .30) / .35); bg = toma(u, t) * (1 - .55 * so * k); return bg * (1 - al * k) + arr[..., :3] * al * k
    return fn


def _enc(path, dur, fn):
    tmp = path + '.part.mp4'
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{T.H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    n = round(dur * FPS)
    for i in range(n): p.stdin.write(T.out_frame(fn(i / n, i / FPS), i, 1.0, T.VIG_SUAVE, T.GRANO_FINO).tobytes())
    p.stdin.close()
    if p.wait() != 0: raise SystemExit('ffmpeg falló ' + path)
    os.replace(tmp, path)


def asegurar_cierres(libro):
    import series as S
    est = 'venta'
    if libro == 'nosotros':
        import nosotros as NS; est = NS.ESTADO
    a, b = os.path.join(S.OUT, f'toma_{libro}_titulo.mp4'), os.path.join(S.OUT, f'toma_{libro}_cta_{est}.mp4')
    for f, d, g in ((a, 3.0, lambda: Toma(libro, 'a', 6.5, 3.0)), (b, 3.2, lambda: _cta(libro))):
        if not os.path.exists(f) or os.path.getmtime(f) < os.path.getmtime(ruta(libro, 'a')): _enc(f, d, g())
    return [a, b]


def portada(idea, libro, path):
    import series as S
    t = Toma(libro, 'a', 5.0, 4.0); img = Image.fromarray((np.clip(t(0, 1.0) * T.VIG_SUAVE, 0, 1) * 255).astype(np.uint8)); t.cerrar(); d = ImageDraw.Draw(img)
    f0, k, ac, tit = LIB[libro]; s = 124; lin = S.wrap(idea['gancho'], f0, int(s * k), 900)
    while len(lin) > 4 or max(d.textlength(l, font=fuente(libro, s)) for l in lin) > 900: s -= 6; lin = S.wrap(idea['gancho'], f0, int(s * k), 900)
    if len(lin) == 4: s = min(s, 104); lin = _partir(idea['gancho'], f0, int(s * k), 900)
    lin = _partir(idea['gancho'], f0, int(s * k), 900)
    f = fuente(libro, s); lh = int(s * k * (1.32 if f0 == ANTON else 1.10)); y = 170; alto = lh * len(lin)
    d.rounded_rectangle((50, y - 44, W - 50, y + alto + 44), 28, fill=CREMA); rojo = {q.strip('.,:;¿?¡!«»').upper() for q in idea.get('rojo', [])}
    for l in lin:
        x = (W - d.textlength(l, font=f)) / 2
        for w in l.split(' '): d.text((x, y), w, font=f, fill=ac if w.strip('.,:;¿?¡!«»').upper() in rojo else TINTA); x += d.textlength(w + ' ', font=f)
        y += lh
    a, _, _, enlace = _lineas_cta(libro); tx = 'ENLACE EN LA BIO' if enlace else a; fb = fuente(libro, 72); w = d.textlength(tx, font=fb); bb = fb.getbbox(tx)
    d.rounded_rectangle((W / 2 - w / 2 - 48, 1610, W / 2 + w / 2 + 48, 1730), 20, fill=ac); d.text((W / 2 - w / 2, 1670 - (bb[1] + bb[3]) / 2), tx, font=fb, fill=(255, 255, 255))
    img.save(path, quality=90)


# ---------------------------------------------------------------- rótulos: tarjetas nítidas con sombra
def _rotulo(lineas, f, lh, y, fondo, tinta, acento, rojas=(), visibles=None):
    """(rgb, alfa, sombra) como series.overlay. `visibles` limita los caracteres escritos sin que la tarjeta cambie de tamaño."""
    im = Image.new('RGBA', (W, AH), tuple(fondo) + (0,)); d = ImageDraw.Draw(im); w = max(d.textlength(l, font=f) for l in lineas); alto = lh * len(lineas)
    y0 = min(max(y - alto / 2, 130), 1560 - alto); d.rounded_rectangle((W / 2 - w / 2 - 46, y0 - 32, W / 2 + w / 2 + 46, y0 + alto + 32), 24, fill=tuple(fondo) + (255,))
    a, b = f.getmetrics(); dy = (lh - (a + b)) / 2; n = visibles if visibles is not None else 10 ** 6
    for l in lineas:
        x = (W - d.textlength(l, font=f)) / 2
        for pal in l.split(' '):
            d.text((x, y0 + dy), pal[:max(0, n)], font=f, fill=tuple(acento if pal.strip('.,:;¿?¡!«»').upper() in rojas else tinta) + (255,)); x += d.textlength(pal + ' ', font=f); n -= len(pal) + 1
        y0 += lh
    A = np.asarray(im).astype(np.float32) / 255; so = cv2.GaussianBlur(np.roll(A[..., 3], 16, 0), (0, 0), 22)[..., None]
    return A[..., :3], A[..., 3:], so * .5


def _partir(t, ruta_f, s, maxw):
    import series as S
    lin = S.wrap(t, ruta_f, s, maxw); m = maxw   # equilibra las líneas: el ancho más estrecho que no añade otra
    while m > 200:
        l2 = S.wrap(t, ruta_f, s, m - 20)
        if len(l2) != len(lin) or max(ImageFont.truetype(ruta_f, s).getlength(l) for l in l2) > maxw: break
        lin = l2; m -= 20
    return lin


def capa_gancho(spec, est):
    libro = est['tomas']; f0, k, ac, _ = LIB[libro]; s = 118; lin = _partir(spec['hook'], f0, int(s * k), 860)
    while (len(lin) > 4 or max(ImageFont.truetype(f0, int(s * k)).getlength(l) for l in lin) > 880) and s > 60: s -= 6; lin = _partir(spec['hook'], f0, int(s * k), 860)
    if len(lin) == 4 and s > 96: s = 96; lin = _partir(spec['hook'], f0, int(s * k), 860)
    f = ImageFont.truetype(f0, int(s * k)); lh = int(s * k * (1.30 if f0 == ANTON else 1.14)); y = AH * .205; g = est.get('gancho'); rojas = spec.get('red', ())
    if g == 'cinta': arg = (ac, (255, 252, 246), (255, 214, 120))
    else: arg = (CREMA, TINTA, ac)
    if g == 'palabras':
        t = ' '.join(lin); pal = t.split(' '); fr = []
        for j, q in enumerate(range(2, len(pal) + 2, 2)): fr.append((.12 * j, _rotulo(lin, f, lh, y, *arg, rojas, len(' '.join(pal[:q])))))
        return dict(frames=fr, t0=0.0, tint=None, fade=False)
    return dict(frames=[(0.0, _rotulo(lin, f, lh, y, *arg, rojas))], t0=0.0, tint=None, fade=False)


def capa_texto(line, pos, est):
    libro = est['tomas']; f0, k, ac, _ = LIB[libro]; tx = est.get('texto'); y = AH * pos
    if tx == 'maquina': fr_, s, t = COURB, 56, line
    elif tx == 'anton': fr_, s, t = f0, int(68 * k), line.upper()
    else: fr_, s, t = T.PAGI, 66, line
    lin = _partir(t, fr_, s, 840); f = ImageFont.truetype(fr_, s); lh = int(s * (1.34 if fr_ == ANTON else 1.22)); arg = (CREMA, TINTA, ac)
    if tx == 'maquina':
        n = len(line); return dict(frames=[(0.2 + q / 40, _rotulo(lin, f, lh, y, *arg, (), q)) for q in list(range(3, n, 3)) + [n + 9]], t0=.2, tint=None, fade=False)
    return dict(frames=[(.25, _rotulo(lin, f, lh, y, *arg))], t0=.25, tint=None, fade=True)
