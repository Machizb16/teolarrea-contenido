"""Estilo realista de todos los vídeos: tomas renderizadas con Blender (assets/tomas/<libro>_a.mp4 y _b.mp4, 10 s cada una).

  toma a: el libro real sobre la mesa.   toma b: detalle de los objetos, con el libro en primer término.
Los fondos dibujados que solo decoran se sustituyen por la toma; los que llevan contenido (preguntas, datos, chats, fotos,
retos...) se ven como una tarjeta sobre la toma desenfocada. El montaje está en pro.py. Las tomas se crean con blender/ (ver CLAUDE.md); si faltan las de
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
    def crudo(s, t):
        n = max(0, min(int(DUR * FPS) - 2, round((s.ini + t * s.vel) * FPS)))
        if s.p is None or n < s.n or n > s.n + 45: s._abrir(n)
        while s.n < n:
            d = s.p.stdout.read(W * AH * 3)
            if len(d) < W * AH * 3: break
            s.im = np.frombuffer(d, np.uint8).reshape(AH, W, 3); s.n += 1
        return s.im
    def __call__(s, u, t):
        a = s.crudo(t)
        if s.b:
            q = cv2.GaussianBlur(cv2.resize(a, (W // 6, AH // 6), interpolation=cv2.INTER_AREA), (0, 0), 5); a = cv2.convertScaleAbs(cv2.resize(q, (W, AH), interpolation=cv2.INTER_LINEAR), alpha=0.72)
        return a.astype(np.float32) / 255


SUELTAS = {'dos', 'pregunta', 'lista_n', 'polaroids'}   # de nosotros: papeles sueltos sobre la toma, sin panel detrás (ver pro.Tarjeta)


def clave(spec): return spec if isinstance(spec, str) else next(iter(spec))
def es_decorado(spec): return clave(spec) in DECOR or spec == 'camara'


# ---------------------------------------------------------------- textos del cierre y ajuste de líneas
def fuente(libro, s):
    f, k, _, _ = LIB[libro]; return ImageFont.truetype(f, int(s * k))


def mont(s, peso=600):
    f = ImageFont.truetype(MONT, s); f.set_variation_by_axes([peso]); return f


def _lineas_cta(libro):
    if libro == 'nosotros':
        import nosotros as NS
        return NS.frase_estado().upper(), 'Libro en tapa blanda', None, NS.ESTADO != 'pendiente'
    return 'LO TIENES EN AMAZON', 'Kindle y tapa blanda', (None if libro in ('hiper', 'nadie') else 'Gratis con Kindle Unlimited'), True


def _partir(t, ruta_f, s, maxw):
    import series as S
    lin = S.wrap(t, ruta_f, s, maxw); m = maxw   # equilibra las líneas: el ancho más estrecho que no añade otra
    while m > 200:
        l2 = S.wrap(t, ruta_f, s, m - 20)
        if len(l2) != len(lin) or max(ImageFont.truetype(ruta_f, s).getlength(l) for l in l2) > maxw: break
        lin = l2; m -= 20
    return lin
