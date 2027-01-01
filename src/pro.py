"""Montaje de los vídeos con tomas realistas: rótulos animados, tarjetas en 3D, transiciones con desenfoque, corrección de color,
cierre con el libro y efectos de sonido sincronizados.

producir(idea, libro, est, num, fondo, destino) escribe el .mp4 completo. `est` elige las variantes (ver series.ESTILOS):
  gancho: banda (letras sueltas con la palabra clave resaltada) | cinta (franjas de color por línea) | palabras (una a una)
  texto:  pagi (cursiva) | anton (mayúsculas en franjas) | maquina (máquina de escribir)
  trans:  fundido (encadenado desenfocado) | corte (barrido) | zoom (empuje)
Todo el texto queda dentro de la zona que TikTok y YouTube no tapan con sus botones (ARRIBA..ABAJO).
"""
import os, subprocess, random
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont
from scipy.io import wavfile
import tomas as TM
import musica as Mu
import personajes as PJ
import voces as VZ
import retos as RT
T = TM.T
W, H, FPS = T.W, T.H, T.FPS
ARRIBA, ABAJO = 170, 1560
TINTA, CREMA, BLANCO = TM.TINTA, TM.CREMA, (255, 253, 248)
MOSTAZA, TERRA = (232, 172, 48), (200, 96, 52)
# color del resalte y de la letra que va encima; por defecto, el acento del libro con letra blanca
RESALTE = dict(cuenta=(MOSTAZA, TINTA), hiper=(TERRA, BLANCO))
CLAROS = {'nosotros'}   # colores cálidos, nunca fondos negros
SIN_ENTRADA = {'foto', 'camara', 'numeros'}   # dos planos seguidos de esto se comparan entre sí: sin movimiento entre ellos
# ventana fija (x0, y0, x1, y1, radio) de los fondos que ya son un objeto con su propio marco; el resto se recorta solo
VENTANA = dict(chat=(52, 577, 1028, 1842, 76), escribiendo=(52, 577, 1028, 1842, 76), dossier=(0, 0, W, 1780, 34), pagina=(0, 760, W, 1640, 34),
               sketch=(0, 620, W, 1690, 34), paseo=(0, 560, W, 1500, 34), imagen=(0, 150, W, 1690, 34))
DUR_CTA = 3.6


def norm(w): return w.strip('.,:;¿?¡!«»').upper()
def resalte(libro): return RESALTE.get(libro, (TM.LIB[libro][2], BLANCO))
def suave(x): x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)
def sale(x): return 1 - (1 - min(1.0, max(0.0, x))) ** 3
def muelle(t, f=9.0, a=8.0):
    """0 -> 1 con un rebote pequeño."""
    return 0.0 if t <= 0 else 1 - np.exp(-a * t) * np.cos(f * t)


# ---------------------------------------------------------------- color y ambiente
class Color:
    """Corrección de color de las tomas: más luz si hacen falta, contraste, saturación y altas luces cálidas."""
    def __init__(s, im, sat=1.2, con=.16):
        g = float(np.clip(235 / max(1.0, np.percentile(im, 97)), 1.0, 1.35)); x = np.clip(np.arange(256) / 255 * g, 0, None)
        x = np.where(x > .8, .8 + .2 * np.tanh((x - .8) / .2), x)   # las luces no se queman
        c = x + con * (x * x * (3 - 2 * x) - x)
        s.lut = np.stack([np.clip(c * k + d * (1 - x), 0, 1) for k, d in ((1.025, 0.0), (1.0, .002), (.965, .008))], -1)
        s.lut = (s.lut * 255).astype(np.uint8)[None]
        L = np.array([.299, .587, .114]); s.sat = (np.eye(3) * sat + (1 - sat) * L[None]).astype(np.float32)
    def __call__(s, im): return cv2.LUT(cv2.transform(im, s.sat), s.lut)


class Motas:
    """Motas de luz desenfocadas que flotan despacio, con el tono del libro."""
    def __init__(s, semilla, col, n=22):
        r = np.random.default_rng(semilla); s.p = r.random((n, 2)); s.v = r.uniform(.006, .022, n); s.r = r.uniform(2, 11, n); s.f = r.random(n) * 6
        s.a = r.uniform(.04, .14, n); s.c = np.array(col, np.float32) / 255 * .5 + np.array([1, .9, .75], np.float32) * .5
    def __call__(s, im, t):
        q = np.zeros((H // 4, W // 4), np.float32)
        for (x, y), v, r, f, a in zip(s.p, s.v, s.r, s.f, s.a):
            cv2.circle(q, (int((x + .02 * np.sin(t * .5 + f)) * q.shape[1] * 16), int(((y - v * t) % 1) * q.shape[0] * 16)), int(r * 16), float(a * (.7 + .3 * np.sin(t * 1.7 + f))), -1, cv2.LINE_AA, 4)
        q = cv2.resize(cv2.GaussianBlur(q, (0, 0), 1.6), (W, H)); im += q[..., None] * s.c


def fondo_tarjetas(im, claro, col):
    """La toma muy desenfocada, para que la tarjeta y el texto manden."""
    q = cv2.GaussianBlur(cv2.resize(im, (W // 8, H // 8), interpolation=cv2.INTER_AREA), (0, 0), 6).astype(np.float32) / 255
    y, x = np.mgrid[0:H // 8, 0:W // 8].astype(np.float32); luz = np.exp(-(((x / (W / 8) - .2) / .6) ** 2 + ((y / (H / 8) - .12) / .4) ** 2))[..., None]
    if claro: q = q * .30 + np.array(CREMA, np.float32) / 255 * .70
    else: q = q * (.40 + .22 * luz) + np.array(col, np.float32) / 255 * .10 * luz
    return cv2.resize(q, (W, H), interpolation=cv2.INTER_CUBIC)


# ---------------------------------------------------------------- piezas que se pegan
def pega(im, rgb, al, x, y, k=1.0):
    """Mezcla rgb (premultiplicado) y alfa sobre im, con la esquina en x, y."""
    x, y = int(round(x)), int(round(y)); h, w = al.shape[:2]; x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0 or k <= 0: return
    a = al[y0 - y:y1 - y, x0 - x:x1 - x, None]; z = im[y0:y1, x0:x1]; z *= 1 - a * k
    if rgb is not None: z += rgb[y0 - y:y1 - y, x0 - x:x1 - x] * k


class Pieza:
    """Una palabra o una franja: imagen con alfa y su sombra. centro = posición final."""
    def __init__(s, pil, centro, sombra=.0, margen=40):
        a = np.asarray(pil).astype(np.float32) / 255; s.al = a[..., 3]; s.rgb = a[..., :3] * a[..., 3:]; s.c = centro; s.h, s.w = s.al.shape; s.so = None; s.m = margen
        if sombra: s.so = np.clip(cv2.GaussianBlur(np.pad(s.al, margen), (0, 0), 13) * 1.5, 0, 1) * sombra
    def _esc(s, a, e): return a if abs(e - 1) < .004 else cv2.resize(a, None, fx=e, fy=e, interpolation=cv2.INTER_LINEAR)
    def sombra(s, im, dy=0, e=1.0, k=1.0):
        if s.so is not None: a = s._esc(s.so, e); pega(im, None, a, s.c[0] - a.shape[1] / 2, s.c[1] - a.shape[0] / 2 + dy + 8, k)
    def pinta(s, im, dy=0, e=1.0, k=1.0, corte=1.0):
        al, rgb = s._esc(s.al, e), s._esc(s.rgb, e); x = s.c[0] - al.shape[1] / 2; n = max(1, int(al.shape[1] * corte)); pega(im, rgb[:, :n], al[:, :n], x, s.c[1] - al.shape[0] / 2 + dy, k)


def _letra(t, f, col):
    a, d = f.getmetrics(); w = int(f.getlength(t)) + 24; p = Image.new('RGBA', (w, a + d + 24), tuple(col) + (0,)); ImageDraw.Draw(p).text((12, 12), t, font=f, fill=tuple(col) + (255,)); return p


def _caja(w, h, col, r=14):
    p = Image.new('RGBA', (int(w) * 2, int(h) * 2), tuple(col) + (0,)); ImageDraw.Draw(p).rounded_rectangle((0, 0, int(w) * 2 - 1, int(h) * 2 - 1), r * 2, fill=tuple(col) + (255,)); return p.resize((int(w), int(h)), Image.LANCZOS)


class Rotulo:
    """Texto animado por palabras o por líneas. y = borde superior del bloque; .alto se conoce al crearlo."""
    def __init__(s, texto, ruta, tam, modo, libro, rojas=(), t0=0.0, maxw=930, caja=None, tinta=BLANCO, maxl=4, paso=.06, visible=False):
        s.modo, s.t0, s.paso, s.caja, s.libro, s.ruta, s.tinta, s.visible = modo, t0, paso, caja, libro, ruta, tinta, visible   # visible: se lee entero desde el primer fotograma
        lin = TM._partir(texto, ruta, tam, maxw)
        while (len(lin) > maxl or max(ImageFont.truetype(ruta, tam).getlength(l) for l in lin) > maxw) and tam > 40: tam -= 4; lin = TM._partir(texto, ruta, tam, maxw)
        s.lin, s.f, s.tam = lin, ImageFont.truetype(ruta, tam), tam; s.rojas = {norm(r) for r in rojas}
        bb = s.f.getbbox('HÉgp' if texto != texto.upper() else 'H'); s.cap = s.f.getbbox('H'); s.alt = s.cap[3] - s.cap[1]
        s.lh = int(s.alt * ((1.72 if texto == texto.upper() else 2.1) if caja else (1.42 if texto == texto.upper() else 1.86))); s.alto = s.lh * (len(lin) - 1) + s.alt + (44 if caja else 0); s.n = len(texto); s.cps = 38
    def _saltos(s, l):
        """Huecos extra de la línea: a cada lado de lo resaltado, salvo en los extremos."""
        v = [norm(w) in s.rojas for w in l.split(' ')]; return sum(a != b for a, b in zip(v, v[1:]))
    def coloca(s, y):
        """Crea las piezas con el bloque a partir de y."""
        f = s.f; asc = f.getmetrics()[0]; col_r, tin_r = resalte(s.libro); s.sub = []; s.pz = []; j = 0; y += 22 if s.caja else 0
        for i, l in enumerate(s.lin):
            cy = y + i * s.lh + s.alt / 2; w = f.getlength(l); x = (W - w) / 2; aire = 0 if s.caja else 16; x -= aire * s._saltos(l) / 2
            if s.caja: s.sub.append((Pieza(_caja(w + 64, s.lh + 2, s.caja[0], 12), (W / 2, cy), .35), i, None))
            pal = l.split(' '); k = 0
            while k < len(pal):
                rojo = norm(pal[k]) in s.rojas; m = k + 1
                while rojo and m < len(pal) and norm(pal[m]) in s.rojas: m += 1
                tr = ' '.join(pal[k:m]) if rojo else pal[k]; wt = f.getlength(tr); x += aire if rojo and k else 0; cx = x + wt / 2
                if rojo and not s.caja: s.sub.append((Pieza(_caja(wt + 36, s.alt * 1.36, col_r, 12), (cx, cy), .30), j, 'r')); c = tin_r
                elif s.caja: c = s.caja[2] if rojo else s.caja[1]
                else: c = s.tinta
                p = _letra(tr, f, c); dy = 12 + (s.cap[1] + s.cap[3]) / 2 - p.height / 2   # centra por la altura de las mayúsculas
                s.pz.append((Pieza(p, (cx, cy - dy), 0 if s.caja or rojo or s.tinta == TINTA else .75), i if s.caja else j, len(tr) + 1)); x += f.getlength(tr + ' ') + (aire if rojo else 0); j += 1; k = m
        return s
    def _bote(s, t):
        """Las palabras ya visibles dan un golpe de tamaño, una tras otra."""
        return 1 + (.09 if s.modo == 'palabras' else .04) * np.sin(np.pi * t / .26) if s.visible and 0 < t < .26 else 1.0
    def fin(s): return s.t0 + .25 + s.paso * sum(len(l.split()) for l in s.lin)
    def __call__(s, im, t):
        t -= s.t0
        if t < 0: return
        if s.modo == 'maquina':
            for p, i, _ in s.sub: k = sale(t / .22); p.sombra(im, 0, 1, k); p.pinta(im, 0, 1, k)
            n = int((t - .12) * s.cps); ult = None
            for p, i, l in s.pz:
                if n > 0: q = min(1.0, n / l); p.sombra(im, 0, 1, float(q >= 1)); p.pinta(im, 0, 1, 1, q); ult = (p.c[0] - p.w / 2 + 12 + (p.w - 24) * q, p.c[1])
                n -= l
            if ult and (n < 0 or int(t * 2.6) % 2 == 0):   # cursor
                c = _caja(6, s.alt * 1.25, resalte(s.libro)[0], 2); q = Pieza(c, (ult[0] + 10, ult[1])); q.pinta(im)
            return
        if s.caja:   # franjas que entran barriendo, línea a línea
            for p, i, _ in s.sub:
                k = 1.0 if s.visible else sale((t + .06 - i * .09) / .28); p.sombra(im, 0, 1, suave(k)); p.pinta(im, 0, 1, 1, k) if k > 0 else None
            for p, i, _ in s.pz: k = 1.0 if s.visible else sale((t - .06 - i * .09) / .28); p.pinta(im, (1 - k) * 26, s._bote(t - i * .10), k)
            return
        for p, j, _ in s.sub:   # resalte: se pinta como un rotulador justo después de su palabra
            k = 1.0 if s.visible else sale((t - j * s.paso - .02) / .26)
            if k > 0: e = s._bote(t - j * s.paso); p.sombra(im, 0, e, k); p.pinta(im, 0, e, 1, k)
        for paso in ('sombra', 'pinta'):
            for p, j, _ in s.pz:
                tt = t - j * s.paso; k = sale(tt / .16)
                if s.visible: getattr(p, paso)(im, 0, s._bote(tt), 1); continue
                if k <= 0: continue
                if s.modo == 'palabras': getattr(p, paso)(im, 0, .72 + .28 * muelle(tt, 13, 13), k)
                else: getattr(p, paso)(im, (1 - muelle(tt, 9, 11)) * 60, 1, k)


# ---------------------------------------------------------------- tarjetas en 3D
def homografia(centro, a, esc, rx=0.0, ry=0.0, rz=0.0, dx=0.0, dy=0.0, dz=0.0, foco=2600.0):
    """Lleva `centro` (en la imagen de origen) al punto `a` del vídeo, con giros en grados."""
    rx, ry, rz = np.radians((rx, ry, rz)); cx, sx, cy, sy, cz, sz = np.cos(rx), np.sin(rx), np.cos(ry), np.sin(ry), np.cos(rz), np.sin(rz)
    R = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]) @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    P = np.array([[foco, 0, a[0]], [0, foco, a[1]], [0, 0, 1.0]])
    M = np.stack([R[:, 0] * esc, R[:, 1] * esc, R @ np.array([0, 0, dz * esc]) + np.array([dx, dy, foco])], 1)
    return P @ M @ np.array([[1, 0, -centro[0]], [0, 1, -centro[1]], [0, 0, 1.0]])


def caja_contenido(fn, dur, umbral=.075):
    """Zona de la imagen que tiene contenido (texto, dibujos) a lo largo del plano, para recortar el papel vacío."""
    m = np.zeros((480, 270), np.uint8)
    for u in (.12, .5, .95):
        g = cv2.GaussianBlur(cv2.resize(np.clip(fn(u, u * dur), 0, 1).astype(np.float32), (270, 480), interpolation=cv2.INTER_AREA), (0, 0), 1.0)
        m |= (np.abs(g - cv2.GaussianBlur(g, (0, 0), 7)).max(-1) > umbral).astype(np.uint8)
    n, _, st, _ = cv2.connectedComponentsWithStats(cv2.dilate(m, np.ones((5, 5), np.uint8))); st = [q for q in st[1:] if q[4] > 60]
    if not st: return 0, 0, W, H
    x0, y0 = min(q[0] for q in st) * 4, min(q[1] for q in st) * 4; x1, y1 = max(q[0] + q[2] for q in st) * 4, max(q[1] + q[3] for q in st) * 4
    mx = min(W / 2, max(W / 2 - x0, x1 - W / 2, 330) + 62); y0, y1 = max(0, y0 - 74), min(H, y1 + 74)
    if y1 - y0 < 520: c = (y0 + y1) / 2; y0, y1 = max(0, c - 260), min(H, c + 260)
    return int(W / 2 - mx), int(y0), int(W / 2 + mx), int(y1)


class Tarjeta:
    def __init__(s, spec, libro, dur, fondo, r):
        k = TM.clave(spec); s.suelta = libro == 'nosotros' and k in TM.SUELTAS
        if s.suelta:
            import nosotros as NS
            NS.SUELTO = True
            try: s.fn = fondo(spec, dur)
            finally: NS.SUELTO = False
            al = s._alfa(s.fn(.95, .95 * dur))[1]; ys, xs = np.where(cv2.resize(al, (270, 480), interpolation=cv2.INTER_AREA) > .5)
            s.v = (max(0, xs.min() * 4 - 6), max(0, ys.min() * 4 - 6), min(W, xs.max() * 4 + 10), min(H, ys.max() * 4 + 10))
        else:
            s.fn = fondo(spec, dur); v = VENTANA.get(k) or caja_contenido(s.fn, dur, .22 if k == 'lista_k' else .075) + (34,); s.v = v[:4]
            m = Image.new('L', (W * 2, H * 2), 0); ImageDraw.Draw(m).rounded_rectangle([q * 2 for q in (v[0], v[1], v[2] - 1, v[3] - 1)], v[4] * 2, fill=255); s.m = np.asarray(m.resize((W, H), Image.LANCZOS)).astype(np.float32) / 255
            s.so = s._sombra(s.m)
        s.adel = 0 if k in SIN_ENTRADA else .35   # el contenido empieza a salir mientras la tarjeta entra
        s.lado = r.choice((-1, 1)); s.fase = r.uniform(0, 6)
    def _alfa(s, c):
        c = np.clip(c, 0, 1).astype(np.float32); v = np.clip(c[..., 1] - np.maximum(c[..., 0], c[..., 2]), 0, 1); c[..., 1] -= v; return c, 1 - v
    def _sombra(s, m): return cv2.GaussianBlur(cv2.resize(m, (W // 8, H // 8), interpolation=cv2.INTER_AREA), (0, 0), 5)
    def coloca(s, y0, y1):
        x0, a, x1, b = s.v; s.e = min(980 / (x1 - x0), (y1 - y0) / (b - a), 1.35); s.c = ((x0 + x1) / 2, (a + b) / 2); s.y = (y0 + y1) / 2
    def __call__(s, im, u, t, entra):
        c = s.fn(u, t + s.adel)
        if s.suelta: c, m = s._alfa(c); so = s._sombra(m)
        else: c = np.clip(c, 0, 1).astype(np.float32); m, so = s.m, s.so
        k = muelle(t + .06, 7.5, 7.0) if entra else 1.0; q = 1 - k; d = s.lado; w = t * 1.1 + s.fase
        M = homografia(s.c, (W / 2, s.y), s.e * (1 + .022 * u) * (1 - .10 * q), 1.3 * np.sin(w) + 14 * q, d * (2.6 * np.cos(w * .8) + 26 * q), .35 * np.sin(w * .7) * d - 5 * d * q, 0, 620 * q)
        S = np.diag([1 / 8, 1 / 8, 1.0]); Ms = S @ np.array([[1, 0, 0], [0, 1, 34], [0, 0, 1.0]]) @ M @ np.linalg.inv(S)
        so = cv2.resize(cv2.warpPerspective(so, Ms, (W // 8, H // 8)), (W, H)); im *= 1 - .62 * so[..., None]
        al = cv2.warpPerspective(m, M, (W, H), flags=cv2.INTER_LINEAR)[..., None]; c = cv2.warpPerspective(c, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        im *= 1 - al; im += c if s.suelta else c * al


class Libro3D:
    """La cubierta real como un libro con canto, que gira al entrar y con un brillo que la recorre."""
    def __init__(s, libro, alto=870):
        c = Image.open(os.path.join(T.A_, 'cubiertas', libro + '.jpg')).convert('RGB'); s.h = alto; s.w = round(alto * c.width / c.height); s.g = 74
        s.c = np.asarray(c.resize((s.w, s.h), Image.LANCZOS)).astype(np.float32) / 255
        r = np.random.default_rng(3); pg = np.repeat(r.uniform(.72, .95, (1, s.g, 1)), s.h, 0) * np.array([1, .97, .90]); s.p = pg.astype(np.float32)
        s.xx = np.arange(s.w)[None, :, None] / s.w + np.arange(s.h)[:, None, None] / s.h * .35
    def __call__(s, im, t, y):
        k = muelle(t, 6.5, 6.0); q = 1 - k; ry = 22 + 3 * np.sin(t * 1.3) + 62 * q; rx = 4 + 1.0 * np.sin(t); e = (1 + .02 * t) * (1 - .15 * q); a = (W / 2, y); cen = (s.w / 2, s.h / 2)
        M = homografia(cen, a, e, rx, ry, 1.5 - 5 * q, 0, 260 * q)
        # canto de las páginas: el rectángulo entre el borde derecho de la cubierta y el de la contracubierta
        B = homografia(cen, a, e, rx, ry, 1.5 - 5 * q, 0, 260 * q, s.g)
        def pr(Mx, x, yy): z = Mx @ np.array([x, yy, 1.0]); return z[:2] / z[2]
        lado = np.float32([pr(M, s.w, 0), pr(B, s.w, 5), pr(B, s.w, s.h - 5), pr(M, s.w, s.h)]); fr = np.float32([pr(M, 0, 0), pr(M, s.w, 0), pr(M, s.w, s.h), pr(M, 0, s.h)])
        so = np.zeros((H // 8, W // 8), np.float32); cv2.fillConvexPoly(so, ((np.concatenate([fr, lado]) + (26, 46)) / 8).astype(np.int32)[cv2.convexHull(np.concatenate([fr, lado]).astype(np.float32), returnPoints=False)[:, 0]], 1.0)
        im *= 1 - .6 * suave(t / .3) * cv2.resize(cv2.GaussianBlur(so, (0, 0), 5), (W, H))[..., None]
        Mp = cv2.getPerspectiveTransform(np.float32([(0, 0), (s.g, 0), (s.g, s.h), (0, s.h)]), lado)
        brillo = np.exp(-((s.xx - (-.2 + (t - .55) * 1.5)) / .10) ** 2).astype(np.float32); cub = np.clip(s.c + .13 * brillo, 0, 1)
        for tex, Mx in ((s.p * .86, Mp), (cub, M)):
            al = cv2.warpPerspective(np.pad(np.ones((tex.shape[0] - 2, tex.shape[1] - 2), np.float32), 1), Mx, (W, H))[..., None]; c = cv2.warpPerspective(tex.astype(np.float32), Mx, (W, H), borderMode=cv2.BORDER_REPLICATE); im *= 1 - al; im += c * al


# ---------------------------------------------------------------- planos
class Plano:
    """Un plano de la idea: toma nítida o tarjeta sobre la toma desenfocada, con sus rótulos."""
    def __init__(s, i, p, idea, libro, est, fondo, r, estado):
        sp = p['fondo']; d = s.dur = p.get('dur', 3.7); k = s.clave = TM.clave(sp); s.claro = libro in CLAROS; s.libro = libro; s.rot = []; s.tarj = None; tx = p.get('texto')
        s.toma_nitida = k in TM.CUB or TM.es_decorado(sp); ini = r.uniform(0, max(0.0, TM.DUR - .2 - d))
        s.quieto = i > 0 and estado.get('clave') == k and k in SIN_ENTRADA
        if s.toma_nitida: cam = 'a' if k in TM.CUB and i else ('b' if i == 0 or estado['cams'] % 2 else 'a'); estado['cams'] += 1
        else: cam = 'a'
        estado['clave'] = k; s.toma = TM.Toma(libro, cam, ini, d); tinta = BLANCO
        col = resalte(libro)[0]
        if not s.toma_nitida and s.claro: tinta = TINTA
        cg = est['gancho']; ct = est['texto']; caja = (CREMA, TINTA, TM.ROJO) if s.claro and s.toma_nitida else None
        hook = txt = None
        if i == 0:
            f0, kf, _, _ = TM.LIB[libro]; tam = int(132 * kf)
            cj = (TM.LIB[libro][2], BLANCO, (255, 214, 120)) if cg == 'cinta' else caja
            hook = Rotulo(idea['gancho'], f0, tam if not cj else int(tam * .92), cg, libro, idea.get('rojo', []), 0.0, 920 if not cj else 880, cj, tinta, visible=True)
        if tx:
            t0 = .30 if i else max(1.0, hook.fin() + .3)
            if ct == 'maquina': txt = Rotulo(tx, T.COURB, 58, 'maquina', libro, (), t0, 860, (CREMA, TINTA, TM.ROJO))
            elif ct == 'anton': f0, kf, _, _ = TM.LIB[libro]; txt = Rotulo(tx.upper(), f0, int(74 * kf), 'franja', libro, (), t0, 860, (CREMA, TINTA, TM.ROJO))
            else: txt = Rotulo(tx, T.PAGI, 78, 'banda', libro, (), t0, 900, caja, tinta, paso=.045)
            txt.cps = max(38, txt.n / max(.6, d - t0 - 1.8))   # los textos largos se escriben más deprisa para que dé tiempo a leerlos
        s.scrim = None
        if s.toma_nitida:
            if hook: hook.coloca(230); s.rot.append(hook)
            if txt: txt.coloca(1330 - txt.alto / 2 if hook else 220); s.rot.append(txt)
            if s.rot and not s.claro:
                y = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]; s.scrim = 1 - .62 * np.exp(-((y - .15) / .19) ** 2) - (.45 * np.exp(-((y - .69) / .10) ** 2) if hook and txt else 0)
        else:
            s.tarj = Tarjeta(sp, libro, d, fondo, r); y0, y1 = ARRIBA, ABAJO; hueco = 84; abajo = txt is not None and (hook is not None or (p.get('pos') or .56) >= .5)
            arr = [q for q in (hook, None if abajo else txt) if q]; aba = [txt] if abajo else []
            y0 += sum(q.alto + hueco for q in arr); y1 -= sum(q.alto + hueco for q in aba); s.tarj.coloca(y0, y1)
            alto = (s.tarj.v[3] - s.tarj.v[1]) * s.tarj.e; sobra = max(0, (y1 - y0 - alto) / 2); s.tarj.y = (y0 + y1) / 2   # el bloque entero, centrado
            y = ARRIBA + sobra
            for q in arr: q.coloca(y); s.rot.append(q); y += q.alto + hueco
            y += alto + hueco
            for q in aba: q.coloca(y); s.rot.append(q)
        s.motas = Motas(i + len(idea['slug']), col); s.color = None
    def __call__(s, u, t):
        b = s.toma.crudo(t)
        if s.color is None: s.color = Color(b)
        if s.toma_nitida:
            z = 1 + .05 * u; b = s.color(b); b = cv2.warpAffine(b, np.float32([[z, 0, (1 - z) * W / 2], [0, z, (1 - z) * H / 2]]), (W, H), flags=cv2.INTER_LINEAR); im = b.astype(np.float32) / 255
            if s.scrim is not None: im *= s.scrim
        else: im = fondo_tarjetas(s.color(b), s.claro, resalte(s.libro)[0])
        s.motas(im, t)
        if s.tarj: s.tarj(im, u, t, not s.quieto)
        for q in s.rot: q(im, t)
        return im
    def cerrar(s): s.toma.cerrar()


class Escena:
    """Un plano con personajes: la toma de stop motion, el gancho o el texto, y el diálogo en bocadillos."""
    def __init__(s, i, p, idea, libro, est, estado):
        q = p['fondo']['situacion']; s.esc, cam, dice = q['escena'], q.get('cam', 'a'), q.get('dice', []); d = s.dur = p.get('dur', 4.0); s.clave = 'situacion'; s.quieto = False; s.tarj = None; s.rot = []; s.libro = libro
        estado['clave'] = 'situacion'; s.toma = PJ.Clip(s.esc, cam); s.color = None; f0, kf, ac, _ = TM.LIB[libro]; claro = s.esc in PJ.CLARAS; s.scrim = None; y0 = ARRIBA
        if i == 0:
            cj = (CREMA, TINTA, TM.ROJO) if libro in CLAROS else (ac, BLANCO, (255, 214, 120)) if claro or est['gancho'] == 'cinta' else None
            for tam in (128, 116, 104, 92, 80):   # el gancho deja sitio al primer bocadillo
                h = Rotulo(idea['gancho'], f0, int(tam * kf * (.92 if cj else 1)), 'cinta' if cj else est['gancho'], libro, idea.get('rojo', []), 0.0, 900 if not cj else 870, cj, visible=True)
                try: s.dial = PJ.bocadillos(s.esc, cam, dice, d - .5, max(.9, h.fin() + .25), ac, ARRIBA + h.alto + 40); break
                except ValueError:
                    if tam == 80: raise
            h.coloca(ARRIBA); s.rot.append(h)
        else: s.dial = PJ.bocadillos(s.esc, cam, dice, d - .3, .35, ac, y0)
        if p.get('texto'):
            t0 = .30 if i else max(1.0, s.rot[0].fin() + .3); cj = (CREMA, TINTA, TM.ROJO); ct = est['texto']
            if ct == 'maquina': tx = Rotulo(p['texto'], T.COURB, 54, 'maquina', libro, (), t0, 860, cj); tx.cps = max(38, tx.n / max(.6, d - t0 - 1.8))
            elif ct == 'anton': tx = Rotulo(p['texto'].upper(), f0, int(68 * kf), 'franja', libro, (), t0, 860, cj)
            else: tx = Rotulo(p['texto'], T.PAGI, 66, 'banda', libro, (), t0, 860, cj, paso=.045)
            tx.coloca(ABAJO - 20 - tx.alto); s.rot.append(tx)
        if i == 0 and not s.rot[0].caja: y = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]; s.scrim = 1 - .55 * np.exp(-((y - .16) / .17) ** 2)
        # voces: cada bocadillo sale cuando empieza su frase y el plano dura lo que dura el diálogo
        s.voz = []; t = s.dial[0].t0 if s.dial else 0
        for q, (v, x) in zip(s.dial, dice):
            a, seg = VZ.audio(f'{s.esc}.{v}', x); q.t0 = t; s.voz.append((t + .05, a, q.punta[0])); s.toma.habla(v, t + .05, a, VZ.SR); t += seg + .22
        if s.dial: s.dur = max(s.dur if p.get('texto') else 3.0 if i == 0 else 2.2, t + .25)
    def __call__(s, u, t):
        b = s.toma.crudo(t)
        if s.color is None: s.color = Color(s.toma.f[len(s.toma.f) // 2], 1.08, .08); s._b = None
        if s._b is not b: s._b = b; s._c = s.color(b)
        z = 1 + .035 * u; im = cv2.warpAffine(s._c, np.float32([[z, 0, (1 - z) * W / 2], [0, z, (1 - z) * H * .45]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32) / 255
        if s.scrim is not None: im *= s.scrim
        for q in s.rot: q(im, t)
        for q in s.dial: q(im, t)
        return im
    def cerrar(s): s.toma.cerrar()


def texto_boton(libro):
    """La cuenta de TikTok nueva no puede tener enlace en la bio hasta los 1.000 seguidores: se pide buscarlo."""
    return 'BUSCA EL TÍTULO' if libro == 'nosotros' else 'BUSCA «TEO LARREA»'


class Reto(Escena):
    """Un muñeco del libro reta a quien mira el vídeo: etiqueta RETO, el texto y la voz."""
    def __init__(s, texto, libro):
        s.esc = RT.ESCENA[libro]; s.clave = 'situacion'; s.quieto = False; s.tarj = None; s.libro = libro; s.toma = PJ.Clip(s.esc, 'a'); s.color = None; s.dial = []
        top, voces = PJ.QUIEN[s.esc + '_a']; quien = RT.VOZ[libro]; a, seg = VZ.audio(quien, texto); s.dur = max(3.6, seg + 1.0); s.voz = [(.35, a, voces[quien.split('.')[1]][0])]; s.toma.habla(quien.split('.')[1], .35, a, VZ.SR)
        y = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]; s.scrim = None if s.esc in PJ.CLARAS else 1 - .6 * np.exp(-((y - .2) / .17) ** 2)
        s.et = _boton('RETO', libro, ARRIBA + 50); f = TM.mont(58, 800); cj = (CREMA, TINTA, TM.ROJO)
        for tam in (66, 60, 54, 48, 43):
            tx = Rotulo(texto, os.path.join(T.A_, 'fuentes/ArchivoBlack-Regular.ttf'), tam, 'franja', libro, (), .30, 900, cj, maxl=5, paso=.12)
            if ARRIBA + 130 + tx.alto <= H * top - 24: break
        s.rot = [tx.coloca(ARRIBA + 130)]; s.pie = _boton_pie('RESPONDE Y SÍGUEME', 1470)
    def __call__(s, u, t):
        im = Escena.__call__(s, u, t); e = muelle(t - .05, 10, 9)
        if e > .05: s.et.sombra(im, 8, e, .6); s.et.pinta(im, 0, e)
        if t > 1.2: e = muelle(t - 1.2, 9, 9) * (1 + .03 * max(0, np.sin((t - 1.8) * 5.2)) * (t > 1.8))
        if t > 1.2 and e > .05: s.pie.sombra(im, 8, e, .6); s.pie.pinta(im, 0, e)
        return im


def _boton_pie(t, y):
    f = TM.mont(44, 800); w = int(f.getlength(t)) + 96; p = _caja(w, 96, CREMA, 48); ImageDraw.Draw(p).text((48, 48), t, font=f, fill=TINTA + (255,), anchor='lm'); return Pieza(p, (W / 2, y), .4)


def _boton(t, libro, y):
    col, tin = resalte(libro); f = TM.fuente(libro, 74); w = int(f.getlength(t)) + 110; p = _caja(w, 132, col, 66); bb = f.getbbox('E')
    ImageDraw.Draw(p).text((55, 66 - (bb[1] + bb[3]) / 2), t, font=f, fill=tin + (255,)); return Pieza(p, (W / 2, y), .4)


class Cierre:
    """El libro y la llamada a la acción."""
    clave = 'cierre'; quieto = False; tarj = None
    def __init__(s, libro):
        s.dur = DUR_CTA; s.libro = libro; s.claro = libro in CLAROS; s.toma = TM.Toma(libro, 'a', 4.0, DUR_CTA); s.color = None; s.l3 = Libro3D(libro); s.motas = Motas(99, resalte(libro)[0])
        a, b, c, enlace = TM._lineas_cta(libro); f0, k, ac, _ = TM.LIB[libro]; tinta = TINTA if s.claro else BLANCO; s.a = Rotulo(a, f0, int(104 * k), 'banda', libro, ('AMAZON',), .55, 940, None, tinta, 1).coloca(1112)
        sub = b if not c else f'{b}  ·  {c}'; f = TM.mont(38, 600); s.s = Pieza(_letra(sub, f, tinta), (W / 2, 1262), 0 if s.claro else .6); s.b = s.av = None
        if enlace: s.b = _boton(texto_boton(libro), libro, 1392)
        import random as R_
        a, seg = VZ.audio(RT.VOZ[libro], R_.choice(RT.CIERRES)); s.voz = [(.45, a, .5)]; s.dur = max(DUR_CTA, seg + .9)
        if libro == 'nadie': s.av = Pieza(_letra('Obra de ficción inspirada en los relatos y leyendas sobre el Área 51.', TM.mont(27, 500), (225, 222, 216)), (W / 2, 1510), .5)
    def __call__(s, u, t):
        b = s.toma.crudo(t)
        if s.color is None: s.color = Color(b)
        im = fondo_tarjetas(s.color(b), s.claro, resalte(s.libro)[0]); s.motas(im, t); s.l3(im, t, 610); s.a(im, t); k = sale((t - .85) / .3); s.s.sombra(im, 0, 1, k); s.s.pinta(im, (1 - k) * 20, 1, k)
        if s.b:
            e = muelle(t - 1.0, 9, 9) if t > 1.0 else 0
            if e > .05: e *= 1 + .035 * max(0, np.sin((t - 1.6) * 5.2)) * (t > 1.6); s.b.sombra(im, 10, e, .8); s.b.pinta(im, 0, e)
        if s.av: s.av.sombra(im, 0, 1, k); s.av.pinta(im, 0, 1, k)
        return im
    def cerrar(s): s.toma.cerrar()


# ---------------------------------------------------------------- transiciones
N_TR = 9   # fotogramas (0,3 s)


def transicion(tipo, i, a, b, d):
    """a = último fotograma del plano anterior, b = fotograma nuevo; i de 0 a N_TR - 1; d = sentido (-1 o 1)."""
    x = (i + 1) / (N_TR + 1); k = suave(x); vel = 6 * x * (1 - x) / 1.5
    if tipo == 'corte':   # barrido lateral con desenfoque de movimiento
        s = int(round(k * W)); q = np.concatenate([a, b], 1)[:, s:s + W] if d > 0 else np.concatenate([b, a], 1)[:, W - s:2 * W - s]; n = int(vel * 170) | 1
        return cv2.blur(np.ascontiguousarray(q), (n, 1)) if n > 2 else np.ascontiguousarray(q)
    def z(im, e): return cv2.warpAffine(im, np.float32([[e, 0, (1 - e) * W / 2], [0, e, (1 - e) * H / 2]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    if tipo == 'zoom':
        q = z(a, 1 + .55 * k) * (1 - k) + z(b, 1.22 - .22 * k) * k; 
        for e in (.008, .016, .032, .064): q = (q + z(q, 1 + e * vel)) / 2   # desenfoque radial: 16 copias muy juntas
        return q
    q = a * (1 - k) + b * k; n = vel * 5
    if n < .4: return q
    p = cv2.GaussianBlur(cv2.resize(q, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), max(.5, n)); p = cv2.resize(p, (W, H)); m = min(1, vel * 1.2); return q * (1 - m) + p * m


# ---------------------------------------------------------------- sonido
SR = Mu.SR
def _soplo(dur=.42, g=1.0):
    n = int(dur * SR); r = np.random.default_rng(4).normal(0, 1, n); u = np.arange(n) / n; e = np.sin(np.pi * u ** .7) ** 2
    return (Mu.bp(r, 350, 1400) * (1 - u) + Mu.bp(r, 1200, 5200) * u) * e * g
def _toque(f=170, dur=.16):
    n = int(dur * SR); t = np.arange(n) / SR; return np.sin(2 * np.pi * (f + 160 * np.exp(-t * 60)) * t) * np.exp(-t * 26) + .25 * Mu.tic(np.random.default_rng(2), dur)[:n] * 1.0
def _tecla(r): n = int(.03 * SR); return Mu.bp(r.normal(0, 1, n), 1500, 5000) * np.exp(-np.arange(n) / SR * 170)


def _pop(f=430, dur=.09):
    """El bocadillo que salta: una gota corta que sube de tono."""
    t = np.arange(int(dur * SR)) / SR; return np.sin(2 * np.pi * (f * t + f * 4 * t * t)) * np.exp(-t * 42) * np.minimum(1, t * 900)
def _mensaje():
    t = np.arange(int(.5 * SR)) / SR; return sum(np.sin(2 * np.pi * f * np.maximum(0, t - d)) * np.exp(-np.maximum(0, t - d) * 14) * (t >= d) for f, d in ((880, 0), (1318, .11))) * .5
def j_par(q): return sum(map(ord, q.voz)) % 2 == 0


def sonido(planos, est, num, slug, wav):
    ini = np.cumsum([0] + [p.dur for p in planos]); total = ini[-1]; ta = ini[-2]
    S = Mu.pista(est['musica'], num * 7919 + len(slug), total, ta, list(ini[1:-2])); M = Mu.Mezcla(total); r = np.random.default_rng(num); M.add(_toque(110, .3), 0.0, .30)
    for i, p in enumerate(planos):
        t = ini[i]
        if i and not p.quieto: M.add(_soplo(), t - .12, .34, -.3 if i % 2 else .3)
        if p.tarj and not p.quieto: M.add(_toque(130), t + .20, .26)
        for q in getattr(p, 'dial', []): M.add(_mensaje() if q.msj else _pop(480 if j_par(q) else 390), t + q.t0, .14 if q.msj else .12, float(np.clip(q.punta[0] * 2 - 1, -.5, .5)))
        for q in getattr(p, 'rot', []):
            if q.modo == 'maquina':
                for c in range(0, q.n, 2): M.add(_tecla(r), t + q.t0 + .12 + c / q.cps, r.uniform(.08, .14), r.uniform(-.2, .2))
            elif q.t0 > 0: M.add(_toque(240, .1), t + q.t0, .14)
    M.add(_toque(320, .14), ta + 1.05, .24)
    for j, m in enumerate((0, 7, 12)): M.add(Mu.campana(Mu.hz(76 + m), 1.6), ta + .55 + j * .07, .035, (j - 1) * .5)
    fx = np.stack([M.L, M.R], 1); V = np.zeros_like(fx); baja = np.ones(len(fx))
    for i, p in enumerate(planos):   # las voces, y la música más baja mientras hablan
        for t0, a, x in getattr(p, 'voz', []):
            if VZ.SR != SR: a = np.interp(np.arange(int(len(a) * SR / VZ.SR)) * VZ.SR / SR, np.arange(len(a)), a)
            j = int((ini[i] + t0) * SR); n = min(len(a), len(V) - j); pan = float(np.clip(x * 2 - 1, -.35, .35))
            V[j:j + n, 0] += a[:n] * (1 - max(0, pan)); V[j:j + n, 1] += a[:n] * (1 + min(0, pan)); baja[max(0, j - int(.12 * SR)):j + n + int(.1 * SR)] = .20
    k = int(.14 * SR); baja = np.convolve(np.pad(baja, (k, k), 'edge'), np.ones(k) / k, 'same')[k:-k][:, None] if V.any() else 1.0
    x = S * .85 * baja + fx * (.6 if V.any() else 1) + V * 1.9; x = np.tanh(x * .9) / .9 if np.abs(x).max() > 1 else x
    wavfile.write(wav, SR, (np.clip(x, -1, 1) * 32767).astype(np.int16)); return total


def _volumen(wav):
    """Ganancia para dejarlo en -14 LUFS, el nivel de TikTok y YouTube."""
    e = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', wav, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return -14.0 - float(e.split('Integrated loudness:')[1].split('I:')[1].split('LUFS')[0])


# ---------------------------------------------------------------- vídeo completo
def crear_planos(idea, libro, est, fondo):
    r = random.Random(idea['id']); estado = dict(cams=0)
    return [Escena(i, p, idea, libro, est, estado) if TM.clave(p['fondo']) == 'situacion' else Plano(i, p, idea, libro, est, fondo, r, estado) for i, p in enumerate(_planos(idea))] + ([Reto(est['reto'], libro)] if est.get('reto') else []) + [Cierre(libro)]


def _planos(idea):
    """Con reto, sobra el último plano que solo enseña la cubierta: ya sale en el cierre."""
    P = idea['planos']; u = P[-1]['fondo']; return P[:-1] if len(P) > 2 and not P[-1].get('texto') and isinstance(u, str) and u.startswith('cubierta') else P


def fotogramas(planos, tipo):
    prev = None
    for j, p in enumerate(planos):
        n = round(p.dur * FPS)
        for i in range(n):
            im = p(i / max(1, n - 1), i / FPS)
            if prev is not None and i < (4 if p.quieto else N_TR): im = prev * (1 - (i + 1) / 5) + im * ((i + 1) / 5) if p.quieto else transicion(tipo, i, prev, im, 1 if j % 2 else -1)
            yield im
        prev = im; p.cerrar()


def producir(idea, libro, est, num, fondo, destino):
    planos = crear_planos(idea, libro, est, fondo); wav = destino + '.wav'; tmp = destino + '.part.mp4'; sonido(planos, est, num, idea['slug'], wav); g = _volumen(wav)
    vig = T.VIG_SUAVE.astype(np.float32) * 255; gr = [(q[..., 0] * .20).astype(np.float32)[..., None] for q in T.GRAIN]
    c = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', wav, '-map', '0:v', '-map', '1:a',
         '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv',
         '-c:v', 'libx264', '-profile:v', 'high', '-crf', '20', '-maxrate', '8M', '-bufsize', '16M', '-preset', 'fast', '-g', '60',
         '-af', f'volume={g:.2f}dB,aresample=192000,alimiter=limit=0.68:level=false:attack=2:release=60', '-ar', '48000', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', tmp]
    p = subprocess.Popen(c, stdin=subprocess.PIPE)
    try:
        for i, im in enumerate(fotogramas(planos, est['trans'])): p.stdin.write(np.clip(im * vig + gr[i % 6], 0, 255).astype(np.uint8).tobytes())
    finally:
        p.stdin.close(); ok = p.wait() == 0
    os.remove(wav)
    if not ok: raise SystemExit('ffmpeg falló: ' + destino)
    os.replace(tmp, destino)


def portada(idea, libro, path):
    """El libro sobre la mesa, el gancho y el botón, con el mismo estilo que el vídeo."""
    sit = next((p['fondo']['situacion'] for p in idea['planos'] if TM.clave(p['fondo']) == 'situacion'), None); claro = libro in CLAROS or bool(sit and sit['escena'] in PJ.CLARAS)
    if sit: t = PJ.Clip(sit['escena'], 'a'); b = t.crudo(1.5); im = Color(b, 1.08, .08)(b).astype(np.float32) / 255
    else: t = TM.Toma(libro, 'a', 5.0, 4.0); b = t.crudo(1.0); t.cerrar(); im = Color(b)(b).astype(np.float32) / 255
    y = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    f0, k, _, _ = TM.LIB[libro]; tope = H * PJ.QUIEN[sit['escena'] + '_a'][0] - 40 if sit else H
    for tam in (136, 124, 112, 100, 88):   # sin tapar las caras
        q = Rotulo(idea['gancho'], f0, int(tam * k), 'banda', libro, idea.get('rojo', []), 0, 920 if not claro else 860, (CREMA, TINTA, TM.ROJO) if claro else None, visible=True)
        if 190 + q.alto <= tope: break
    q.coloca(190)
    if not claro: im *= 1 - .72 * np.exp(-np.clip((y * H - 190 - q.alto) / 230, 0, None) ** 2)
    q(im, 0.0); a, _, _, enlace = TM._lineas_cta(libro); p = _boton(texto_boton(libro) if enlace else a, libro, 1600); p.sombra(im); p.pinta(im)
    Image.fromarray(np.clip(im * T.VIG_SUAVE * 255, 0, 255).astype(np.uint8)).save(path, quality=92)
