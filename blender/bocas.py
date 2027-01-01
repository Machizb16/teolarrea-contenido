"""Bocas que hablan: renderiza solo el recuadro de la boca de quien habla, en cada fotograma de una toma, con la boca cerrada, media y abierta.
src/personajes.py las pega sobre la toma siguiendo el volumen de la voz.

Uso: python3 blender/bocas.py CARPETA ESCENA CAM VOZ          (reanudable; 608x1080 y 12 muestras, como las tomas)
     python3 blender/bocas.py CARPETA montar                  crea assets/situaciones/bocas/<escena>_<cam>_<voz>.npz
"""
import sys, os, json, glob, time
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
NIV = (0.0, .15, .42); RX, RY = 608, 1080
# qué muñeco (por orden de creación en escenas.py) es cada voz
QUE = {'walter': dict(walter=0), 'pareja': dict(a=0, b=1), 'autobus': dict(sara=0), 'cena': dict(el=0, ella=1), 'cama': dict(el=0), 'lector': dict(ella=0),
       'familia': dict(pilar=0, luis=1, tomas=5), 'forastero': dict(julian=0, ines=1), 'oraculo': dict(elias=0, marta=1)}


def render(D, esc, cam, voz):
    import muneco as Mu, escenas, bpy
    from mathutils import Vector
    from bpy_extras.object_utils import world_to_camera_view as proy
    hechos = []; est = dict(niv=None); ini, pose = Mu.Muneco.__init__, Mu.Muneco.pose
    def nuevo(s, *a, **k): hechos.append(s); ini(s, *a, **k)
    def posar(s, *a, **k):
        if est['niv'] is not None and s is hechos[QUE[esc][voz]]: k['abre'] = NIV[est['niv']]; k['boca'] = max(k.get('boca', .4), .25) if est['niv'] else k.get('boca', .4)
        pose(s, *a, **k)
    Mu.Muneco.__init__, Mu.Muneco.pose = nuevo, posar; real = Mu.foto
    def foto(ruta):
        i = int(os.path.basename(ruta).split('_')[2]); S = bpy.context.scene; f = est['f']
        for n in range(len(NIV)):
            sal = f'{D}/{esc}_{cam}_{voz}_{i:02d}_{n}.png'
            if os.path.exists(sal): continue
            t = time.time(); est['niv'] = n; f(i); m = hechos[QUE[esc][voz]]; bpy.context.view_layer.update()
            P = [proy(S, S.camera, m.h.matrix_world @ Vector(m._sup(x, z, .02))) for x in (-.21, 0, .21) for z in (-.40, -.25, -.10)]
            x0, x1, y0, y1 = (max(0, min(p.x for p in P)), min(1, max(p.x for p in P)), max(0, min(p.y for p in P)), min(1, max(p.y for p in P)))
            if x1 - x0 < .02: continue
            R = S.render; R.use_border = R.use_crop_to_border = True; R.border_min_x, R.border_max_x, R.border_min_y, R.border_max_y = x0, x1, y0, y1; R.image_settings.file_format = 'PNG'; real(sal)
            json.dump([x0, 1 - y1], open(sal[:-4] + '.json', 'w')); print('BOCA', esc, cam, voz, i, n, round(time.time() - t, 1), flush=True)
        open(ruta, 'w').close()
    src = open(os.path.join(AQUI, 'escenas.py')).read().replace('limpia(); f, ex = ESC[esc](cam);', "limpia(); f, ex = ESC[esc](cam); EST['f'] = f;")
    Mu.foto = foto; tmp = f'{D}/_{esc}_{cam}_{voz}'; sys.argv = ['x', tmp, esc, cam, str(RX), str(RY), '12']
    g = dict(__name__='esc', __file__=os.path.join(AQUI, 'escenas.py'), EST=est); exec(compile(src, 'escenas.py', 'exec'), g); g['main']()


def montar(D):
    import cv2
    dst = os.path.join(os.path.dirname(AQUI), 'assets', 'situaciones', 'bocas'); os.makedirs(dst, exist_ok=True); G = {}
    for f in sorted(glob.glob(f'{D}/*_[0-9][0-9]_[0-9].png')):
        k, i, n = os.path.basename(f)[:-4].rsplit('_', 2); G.setdefault(k, {})[(int(i), int(n))] = f
    for k, F in G.items():
        d = {}
        for (i, n), f in F.items():
            a = cv2.imread(f)[..., ::-1]; a = cv2.resize(a, None, fx=1080 / RX, fy=1920 / RY, interpolation=cv2.INTER_LANCZOS4); a = cv2.addWeighted(a, 1.5, cv2.GaussianBlur(a, (5, 5), 0), -.5, 0)
            x, y = json.load(open(f[:-4] + '.json')); d[f'xy_{i}_{n}'] = np.array([round(x * RX) * 1080 / RX, round(y * RY) * 1920 / RY], np.float32); d[f'im_{i}_{n}'] = cv2.imencode('.jpg', a[..., ::-1], [1, 93])[1]
        np.savez(f'{dst}/{k}.npz', **d); print('bocas', k, len(F))


if __name__ == '__main__':
    os.makedirs(sys.argv[1], exist_ok=True); montar(sys.argv[1]) if sys.argv[2] == 'montar' else render(*sys.argv[1:5])
