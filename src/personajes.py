"""Situaciones con personajes: tomas en 3D de estilo stop motion (assets/situaciones/<escena>_<cam>.mp4, hechas con blender/escenas.py) con diálogo en bocadillos.

En ideas.json un plano se escribe así:
  {"fondo": {"situacion": {"escena": "cena", "cam": "a", "dice": [["ella", "¿Qué tal tu día?"], ["el", "Mmm."]]}}, "dur": 4.2, "texto": null}
cam: a = plano medio (deja sitio al gancho arriba) | b = plano corto de la reacción. `dice` admite 1 o 2 bocadillos en `a` y hasta 3 en `b`.
QUIEN da, por escena y cámara, la altura libre sobre las cabezas y dónde está cada voz (x, y de la punta del bocadillo, de 0 a 1).
"""
import os, glob, subprocess
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont
import tomas as TM
T = TM.T
W, H, AH = T.W, T.H, TM.AH
DIR = os.environ.get('SITUACIONES', os.path.join(T.A_, 'situaciones')); FPS, LAZO = 10, 13   # del fotograma LAZO al final se repite en vaivén
MONT = TM.MONT
CREMA, TINTA, ROJO = TM.CREMA, TM.TINTA, TM.ROJO
LIBRO = dict(ines='tequiero', walter='nadie', pareja='nosotros', autobus='cuenta', cena='hiper', cama='hiper', lector='abras', familia='mires', forastero='creas', oraculo='elijas', carro='leas')
CLARAS = {'autobus', 'cena', 'pareja', 'forastero'}   # fondo claro: el gancho va en franjas de color
# escena_cam: (borde superior de las cabezas, {voz: (x, y)})
QUIEN = {
    'ines_a': (.41, dict(movil=(.72, .45), ella=(.40, .425))), 'ines_b': (.33, dict(movil=(.72, .375), ella=(.36, .335))),
    'walter_a': (.42, dict(walter=(.50, .43))), 'walter_b': (.355, dict(walter=(.50, .365))),
    'pareja_a': (.41, dict(a=(.34, .43), b=(.68, .43))), 'pareja_b': (.36, dict(a=(.27, .385), b=(.72, .385))),
    'autobus_a': (.405, dict(sara=(.54, .42))), 'autobus_b': (.33, dict(sara=(.56, .35))),
    'cena_a': (.41, dict(el=(.27, .43), ella=(.73, .425))), 'cena_b': (.335, dict(el=(.06, .385), ella=(.62, .35))),
    'cama_a': (.41, dict(el=(.50, .425))), 'cama_b': (.33, dict(el=(.50, .35))),
    'lector_a': (.41, dict(ella=(.48, .425), libro=(.62, .425))), 'lector_b': (.30, dict(ella=(.50, .315), libro=(.62, .315))),
    'familia_a': (.345, dict(tomas=(.86, .415), luis=(.55, .365), pilar=(.32, .39))), 'familia_b': (.30, dict(tomas=(.78, .40), luis=(.40, .315))),
    'forastero_a': (.355, dict(julian=(.36, .375), ines=(.74, .55))), 'forastero_b': (.385, dict(julian=(.10, .21), ines=(.57, .47))),
    'oraculo_a': (.31, dict(oraculo=(.30, .325), elias=(.72, .385))), 'oraculo_b': (.335, dict(oraculo=(.12, .24), marta=(.62, .355))),
    'carro_a': (.49, dict(primero=(.14, .515), camara=(.38, .515), julian=(.62, .515), oraculo=(.86, .515))), 'carro_b': (.42, dict(primero=(.05, .46), camara=(.37, .455), julian=(.66, .455), oraculo=(.95, .46)))}
NOMBRE = dict(tomas='TOMÁS', julian='JULIÁN', oraculo='ORÁCULO', camara='LA CÁMARA', primero='EL PRIMERO', elias='ELÍAS', ines='INÉS', walter='WALTER', sara='SARA', luis='LUIS', pilar='PILAR', marta='MARTA', movil='DANIEL', libro='EL LIBRO')


def ruta(esc, cam): return os.path.join(DIR, f'{esc}_{cam}.mp4')
def hay(esc, cam): return os.path.exists(ruta(esc, cam))


class Clip:
    """La toma entera en memoria; crudo(t) da el fotograma del segundo t y, al terminar la acción, sigue respirando en vaivén."""
    def __init__(s, esc, cam):
        d = subprocess.run(['ffmpeg', '-v', 'error', '-i', ruta(esc, cam), '-vf', f'scale={W}:{AH}:flags=lanczos', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE, check=True).stdout
        s.f = np.frombuffer(d, np.uint8).reshape(-1, AH, W, 3); s.n = len(s.f); s.esc, s.cam = esc, cam; s.hab = []; s.cal = {}; s._u = None
    def habla(s, voz, t0, a, sr):
        """Apunta una frase: desde t0, la boca de `voz` sigue el volumen del audio (0 cerrada, 1 media, 2 abierta; 15 cambios por segundo)."""
        if not s.cal: s.cal = {os.path.basename(g)[len(f'{s.esc}_{s.cam}_'):-4]: np.load(g) for g in glob.glob(os.path.join(DIR, 'bocas', f'{s.esc}_{s.cam}_*.npz'))}
        f = os.path.join(DIR, 'bocas', f'{s.esc}_{s.cam}_{voz}.npz')
        if not os.path.exists(f): return
        h = sr // 15; e = np.array([np.sqrt(np.mean(a[i:i + h] ** 2)) for i in range(0, max(1, len(a) - h // 2), h)]); r = np.percentile(e, 90) + 1e-6; n = [0 if x < .16 * r else 1 if x < .62 * r else 2 for x in e]
        for i in range(2, len(n)):   # sin quedarse abierta: a la tercera seguida, media
            if n[i] == n[i - 1] == n[i - 2] == 2: n[i] = 1
        s.hab.append((voz, t0, n, np.load(f)))
    def _boca(s, im, i, n, B):
        k = f'im_{i}_{n}'
        if k not in B: return im
        p = cv2.imdecode(B[k], 1)[..., ::-1].astype(np.float32); x, y = B[f'xy_{i}_{n}']; x, y = int(round(x)), int(round(y - (H - AH) / 2)); h, w = p.shape[:2]
        yy, xx = np.mgrid[0:h, 0:w]; d = np.minimum(np.minimum(xx, w - 1 - xx) / (.16 * w), np.minimum(yy, h - 1 - yy) / (.16 * h)); m = np.clip(d, 0, 1).astype(np.float32)
        X0, Y0 = max(0, x), max(0, y); X1, Y1 = min(W, X0 + w), min(AH, Y0 + h); dx, dy = X0 - x, Y0 - y; q = im[Y0:Y1, X0:X1].astype(np.float32); p, m = p[dy:dy + Y1 - Y0, dx:dx + X1 - X0], m[dy:dy + Y1 - Y0, dx:dx + X1 - X0]
        im = im.copy(); im[Y0:Y1, X0:X1] = (q * (1 - m[..., None]) + p * m[..., None]).astype(np.uint8); return im
    def crudo(s, t):
        i = int(t * FPS + 1e-6)
        if i >= s.n: v = s.n - 1 - LAZO; q = (i - s.n + 1) % (2 * v); i = s.n - 1 - q if q <= v else LAZO + q - v
        k = (i,) + tuple(n[int((t - t0) * 15)] if 0 <= t - t0 < len(n) / 15 else 0 for _, t0, n, _ in s.hab)
        if s._u and s._u[0] == k: return s._u[1]
        im = s.f[i]; ya = {v: (0, B) for v, B in s.cal.items()} if i >= LAZO else {}   # acabada la acción, quien calla cierra la boca
        for (voz, _, _, B), n in zip(s.hab, k[1:]): ya[voz] = (max(n, ya.get(voz, (0,))[0]), B)
        for n, B in ya.values(): im = s._boca(im, i, n, B)
        s._u = (k, im); return im
    def cerrar(s): s.f = s.f[:1]


def _lineas(t, f, maxw):
    """Reparte el texto en líneas parecidas entre sí."""
    pal = t.split(); mejor = None
    for m in range(maxw, 200, -20):
        lin = []; l = ''
        for p in pal:
            q = (l + ' ' + p).strip()
            if l and f.getlength(q) > m: lin.append(l); l = p
            else: l = q
        lin.append(l)
        if max(f.getlength(x) for x in lin) > maxw: break
        if mejor and len(lin) > len(mejor): break
        mejor = lin
    return mejor or [t]


class Bocadillo:
    """Bocadillo con el nombre de quien habla y una punta hacia su cabeza. Aparece con un salto pequeño desde la punta."""
    def __init__(s, voz, texto, punta, t0, color, maxw=800, tam=58, claro=False):
        s.voz, s.t0, s.punta, s.color, s.claro = voz, t0, punta, color, claro; s.maq = voz == 'oraculo'; s.msj = voz == 'movil'; s.texto = texto
        ruta_f = T.COURB if s.maq else MONT; f = ImageFont.truetype(ruta_f, tam)
        if not s.maq: f.set_variation_by_axes([700])
        s.lin = _lineas(texto.upper() if s.maq else texto, f, maxw); s.f = f; s.lh = int(tam * 1.22); s.nom = NOMBRE.get(voz); s.fn = ImageFont.truetype(MONT, 30); s.fn.set_variation_by_axes([800])
        s.w = int(max(max(f.getlength(l) for l in s.lin), s.fn.getlength(s.nom) + 40 if s.nom else 0)) + 84; s.h = s.lh * len(s.lin) + 50 + (18 if s.nom else 0)
    def coloca(s, y1, cola=True):
        """y1: borde inferior. Dibuja la pieza con la punta incluida."""
        px = float(np.clip(s.punta[0] * W, 90, W - 90)); x0 = int(np.clip(px - s.w * (.5 if .35 < s.punta[0] < .65 else .3 if s.punta[0] <= .35 else .7), 48, W - 48 - s.w)); s.x0, s.y0, s.y1 = x0, y1 - s.h, y1
        py = max(y1 + 26, min(s.punta[1] * H, y1 + 74)) if cola else y1; m = 60; ss = 2; w, h = s.w + 2 * m, int(py - s.y0) + 2 * m; im = Image.new('RGBA', (w * ss, h * ss)); d = ImageDraw.Draw(im)
        col, tin = ((14, 40, 26), (126, 255, 172)) if s.maq else ((43, 43, 45), (255, 255, 255)) if s.msj else ((255, 252, 245), TINTA)
        q = lambda x, y: ((x - x0 + m) * ss, (y - s.y0 + m) * ss)
        if cola: bx = float(np.clip(px, x0 + 70, x0 + s.w - 70)); d.polygon([q(bx - 30, y1 - 8), q(bx + 30, y1 - 8), q(px, py)], fill=col + (255,))
        d.rounded_rectangle((*q(x0, s.y0), *q(x0 + s.w, y1)), (40 if not s.maq else 14) * ss, fill=col + (255,), outline=(126, 255, 172, 255) if s.maq else None, width=4 * ss)
        im = im.resize((w, h), Image.LANCZOS); d = ImageDraw.Draw(im); y = m + (43 if s.nom else 25)
        for l in s.lin: d.text((m + s.w / 2, y + s.lh / 2), l, font=s.f, fill=tin + (255,), anchor='mm'); y += s.lh
        if s.nom:
            c = (30, 92, 58) if s.maq else ROJO if s.msj else s.color; wn = int(s.fn.getlength(s.nom)) + 36; nx = m + 30; d.rounded_rectangle((nx, m - 24, nx + wn, m + 26), 14, fill=tuple(c) + (255,)); d.text((nx + wn / 2, m + 1), s.nom, font=s.fn, fill=(255, 255, 255, 255), anchor='mm')
        a = np.asarray(im).astype(np.float32) / 255; al = a[..., 3]; so = cv2.GaussianBlur(np.roll(al, 10, 0), (0, 0), 13) * .38; s.a = np.dstack([a[..., :3] * al[..., None], al, so]); s.org = (x0 - m, s.y0 - m); s.anc = (px, py); return s
    def __call__(s, im, t, sale=9e9):
        t0 = t - s.t0
        if t0 <= 0: return
        k = min(1.0, t0 / .1); e = 1 - .45 * np.exp(-13 * t0) * np.cos(19 * t0) if t0 < .6 else 1.0
        x, y = s.org; a = s.a
        if abs(e - 1) > .004:
            M = np.float32([[e, 0, (1 - e) * (s.anc[0] - x)], [0, e, (1 - e) * (s.anc[1] - y)]]); a = cv2.warpAffine(a, M, (a.shape[1], a.shape[0]), flags=cv2.INTER_LINEAR)
        h, w = a.shape[:2]; X0, Y0, X1, Y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h); q = a[Y0 - y:Y1 - y, X0 - x:X1 - x] * k; z = im[Y0:Y1, X0:X1]
        z *= 1 - np.maximum(q[..., 3:4], q[..., 4:5]); z += q[..., :3]


def tiempos(dice, dur, t0):
    """Cuándo aparece cada bocadillo: reparte el plano según lo que se tarda en leer cada uno."""
    if not dice: return []
    c = np.array([14 + len(x[1]) for x in dice], float); fin = max(t0 + .2, dur); return list(t0 + np.concatenate([[0], np.cumsum(c)[:-1]]) / c.sum() * (fin - t0))


def bocadillos(esc, cam, dice, dur, t0, color, y_min):
    """Los apila encima de las cabezas, en orden de lectura. Lanza un error si no caben, para verlo al escribir la idea."""
    top, voces = QUIEN[f'{esc}_{cam}']
    for tam in (58, 52, 47):
        b = [Bocadillo(v, x, voces[v], t, color, tam=tam) for (v, x), t in zip(dice, tiempos(dice, dur, t0))]; y = min(H * voces[dice[-1][0]][1] - 34, H * top - 26 if len(dice) > 1 or voces[dice[-1][0]][1] <= top + .08 else 9e9) if b else 0; ys = []
        for q in reversed(b): ys.append(y); y -= q.h + 46
        if not b or y + 46 - 24 >= y_min: break
    else: raise ValueError(f'los bocadillos de {esc}_{cam} no caben: {dice}')
    sig = None
    for q, yy in zip(reversed(b), ys):   # la punta solo se dibuja si el bocadillo de debajo no la tapa
        q.coloca(int(yy), cola=q.voz != 'libro'); px = q.anc[0]
        if sig and q.voz != 'libro' and sig.x0 - 40 < px < sig.x0 + sig.w + 40: q.coloca(int(yy), cola=False)
        sig = q
    return b
