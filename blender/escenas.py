"""Situaciones con personajes, una por libro (pip install bpy). Cada toma son 20 fotogramas a 10 por segundo, como el stop motion:
del 0 al 13 pasa algo; del 13 al 19 el personaje respira y se puede repetir en vaivén. src/pro.py pone encima los diálogos.

Uso: python3 escenas.py CARPETA ESCENA CAM [ancho alto muestras] [fotogramas separados por comas]      (CAM: a = plano medio, b = reacción)
     python3 escenas.py CARPETA montar          crea assets/situaciones/<escena>_<cam>.mp4 con las tomas completas
Los personajes salen de docs/*.md: nada de lo que se ve revela la trama.
"""
import sys, os, math, subprocess, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
N = 20


def main():
    global sm
    from muneco import (limpia, mat, mundo, area, punto, camara, prepara, foto, Muneco, caja, bola, cil, toro, tubo, torno, vacio, libro, movil, taza, estanteria, malla, sm, Vector, bpy, mueve)
    pi, sin, cos = math.pi, math.sin, math.cos
    MAD, NOG = (150, 100, 62), (92, 58, 36)

    def salon(pared, suelo=(120, 84, 56), y=2.2):
        caja((12, .1, 8), (0, y, 3), mat(pared), 0); caja((12, 10, .1), (0, -1, -.95), mat(suelo, 'madera'), 0); caja((12, .06, .22), (0, y - .07, -.78), mat(tuple(min(255, int(c * 1.12)) for c in pared)), .01)
    def sofa(col, w=2.7, y=.45):
        m = mat(col, 'tela'); caja((w, .5, 1.25), (0, y + .35, .55), m, .2); caja((w, 1.3, .55), (0, y - .1, -.32), m, .16)
        for q in (-1, 1): caja((.42, 1.35, .95), (q * (w / 2 + .1), y - .12, .0), m, .19)
    def ventana(x, z, w, h, y, cielo, emis=1.0, marco=(232, 224, 208), cruz=True):
        caja((w, .03, h), (x, y - .05, z), mat(cielo, 'luz', emis), 0); mm = mat(marco)
        for q in (-1, 1): caja((.09, .12, h + .16), (x + q * w / 2, y - .09, z), mm, .02); caja((w + .16, .12, .09), (x, y - .09, z + q * h / 2), mm, .02)
        if cruz: caja((.05, .08, h), (x, y - .08, z), mm, .01); caja((w, .08, .05), (x, y - .08, z), mm, .01)
    def lampara_pie(x, y, z, col=(255, 214, 150), pot=45): cil(.03, 2.4, (x, y, z - 1.2), mat((70, 56, 44), 'metal')); cil(.36, .45, (x, y, z), mat(col, 'luz', 1.6), r2=.24, bv=0); punto((x, y - .05, z - .05), (1, .72, .42), pot, .2)
    def cuadro(x, z, w, h, y, col, marco=(120, 84, 52)): caja((w, .05, h), (x, y - .05, z), mat(marco, 'madera'), .015); caja((w - .12, .02, h - .12), (x, y - .085, z), mat(col), 0)
    def planta(x, y, z, e=1.0):
        torno([(0, 0), (.16 * e, 0), (.22 * e, .34 * e), (.19 * e, .34 * e), (0, .30 * e)], mat((190, 104, 70)), loc=(x, y, z))
        for k in range(13):
            a = k * 2.4; L = (.5 + .25 * sin(k * 5)) * e; p = [(x, y, z + .3 * e), (x + cos(a) * L * .35, y + sin(a) * L * .3, z + .3 * e + L * .75), (x + cos(a) * L * .85, y + sin(a) * L * .7, z + .3 * e + L * .85)]; o = tubo(p, .045 * e, mat((62, 110 + k * 3, 72)))
            for i, r in enumerate((.5, 1.5, .1)): o.data.splines[0].bezier_points[i].radius = r
    def tierra(a, b, u): return a + (b - a) * u
    mv = lambda i: sm(0, 1, i)
    osc = lambda i, k=1.0, f=0.0: sin(2 * pi * (i / 20) * k + f)   # vaivén de respiración

    # ------------------------------------------------------------ Te quiero, envíame dinero: Inés de espaldas y el mensaje (la ficha pide «sin caras»; hueso, carbón y un solo rojo)
    def ines(cam):
        from PIL import Image, ImageDraw, ImageFont
        salon((92, 90, 88), (70, 64, 60)); mundo((.55, .6, .7), .24); ventana(-.15, 2.35, 2.3, 1.75, 2.2, (34, 40, 54), .8, (222, 214, 202)); caja((3.4, .8, .1), (0, 1.0, .42), mat((206, 198, 184), 'madera'), .02)
        for x, z in ((-.9, 1.95), (-.55, 1.92), (.2, 1.96), (.62, 1.93), (-.2, 1.9)): bola(.022, (x, 2.13, z), mat((255, 214, 150), 'luz', 6), seg=16)   # luces del puerto
        bola(.13, (-.75, 2.13, 2.85), mat((240, 236, 224), 'luz', 1.6)); taza((-1.0, .85, .47), (236, 230, 218)); planta(1.5, 1.0, .47, .75); lampara_pie(1.75, 1.6, 2.6, (246, 236, 214), 40)
        for z in (.10, .42): caja((.98, .07, .20), (-.28, -.40, z), mat((206, 198, 184), 'madera'), .04)
        for q in (-.44, .44): caja((.08, .08, 1.7), (-.28 + q, -.40, -.25), mat((206, 198, 184), 'madera'), .03)
        P = Muneco((-.28, .1, 0), giro=pi, estilo='melena', pelo=(118, 104, 98), ropa=(186, 24, 46), gafas=(60, 50, 50)); mo = vacio(); caja((.46, .05, .88), (0, 0, 0), mat((40, 40, 42)), .04, padre=mo)
        def pant(n, nombre):
            im = Image.new('RGB', (420, 820), (237, 232, 223)); d = ImageDraw.Draw(im); F_ = lambda q: ImageFont.truetype(os.path.join(RA, 'assets', 'fuentes', 'ArchivoBlack-Regular.ttf'), q); d.rectangle((0, 0, 420, 110), fill=(43, 43, 43)); d.ellipse((24, 24, 86, 86), fill=(150, 144, 136)); d.text((106, 55), 'Daniel', font=F_(40), fill=(255, 255, 255), anchor='lm')
            for q, (yo, w, h) in enumerate(((0, 270, 90), (1, 200, 70), (0, 300, 130), (0, 230, 90))[:n]):
                y = 145 + (0, 115, 210, 365)[q]; x = 396 - w if yo else 24; d.rounded_rectangle((x, y, x + w, y + h), 26, fill=(200, 16, 46) if yo else (255, 255, 255))
                for k in range(h // 40): d.rounded_rectangle((x + 24, y + 22 + k * 36, x + w - 30 - 50 * (k == h // 40 - 1), y + 36 + k * 36), 7, fill=(240, 190, 196) if yo else (120, 114, 108))
            p = f'/tmp/_in{os.getpid()}_{n}.png'; im.save(p); m = bpy.data.materials.new('ch'); m.use_nodes = True; t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(p); q = m.node_tree.nodes['Principled BSDF']; q.inputs['Base Color'].default_value = (0, 0, 0, 1); m.node_tree.links.new(t.outputs[0], q.inputs['Emission Color']); q.inputs['Emission Strength'].default_value = 1.15
            o = malla([(-.21, -.0265, -.41), (.21, -.0265, -.41), (.21, -.0265, .41), (-.21, -.0265, .41)], [(0, 1, 2, 3)], m, mo, False); u = o.data.uv_layers.new()
            for a, c in zip(u.data, ((0, 0), (1, 0), (1, 1), (0, 1))): a.uv = c
            return o
        p1, p2 = pant(3, 0), pant(4, 0); pt = [bola(.018, (-.14 + .05 * q, -.032, -.075), mat((90, 86, 82)), (1, .3, 1), mo, 16) for q in range(3)]; lz = punto((.45, -.25, 1.6), (.95, .95, 1), 5, .2)
        area((-3, -4, 4.2), (0, 0, 1), (1, .92, .82), 210, 2.4); area((3, -3.5, 3), (0, 0, 1.2), (.8, .88, 1), 60, 2); area((-1.6, 1.9, 2.9), (0, 0, 1.4), (.7, .8, 1), 60, 1)
        camara((0, -8.0, 1.85), (0, 0, 1.74), 60, 3.4, (.3, -.2, 1.4)) if cam == 'a' else camara((.25, -4.9, 1.75), (.24, 0, 1.62), 62, 3.0, (.6, .0, 1.5))
        def f(i):
            nuevo = i >= (9 if cam == 'a' else 5); p1.location.y = .01 * nuevo; p2.location.y = .01 * (not nuevo); z = 1.52 + .01 * osc(i); mo.location = (.63, .06, z); mo.rotation_euler = (-.08, .05 + .02 * sin(i * .7), 0)
            for q, o in enumerate(pt): e = 0 if nuevo else .7 + .6 * max(0, sin(i * 1.1 - q * .9)); o.scale = (e, .3 * e, e) if e else (.001,) * 3
            lz.data.energy = 4 + 5 * nuevo * (.6 + .4 * math.exp(-(i - 9) ** 2 / 8)); k = mv((i - (10 if cam == 'a' else 6)) / 4)
            P.pose(lean=(2, 0, -2 + osc(i)), cab=(6 - 4 * k, -20, -4 - 7 * k), mi=(-.91, .06, 1.10 + .01 * osc(i)), md=(.34, -.62, .56) if k < .5 else (.34 - .2 * k, -.50, .56 + .42 * k))
        return f, .2

    # ------------------------------------------------------------ Nadie se va del todo: Walter escribe de noche
    def walter(cam):
        salon((112, 100, 84), (96, 78, 62)); mundo((.35, .42, .55), .30); caja((3.6, 1.2, .1), (0, -.55, .10), mat(NOG, 'madera'), .02); ventana(-1.05, 2.45, 1.15, 1.1, 2.2, (24, 34, 58), .5); estanteria(1.15, 1.95, 1.45, 1.35, 3, llena=.35, semilla=5, sep=.6)
        rj = mat((172, 34, 30), 'brillo'); caja((.75, .5, .42), (1.25, -.35, .37), rj, .03); caja((.3, .05, .05), (1.25, -.35, .64), mat((190, 190, 190), 'metal'), .02)
        for z in (.28, .42): caja((.62, .02, .03), (1.25, -.61, z), mat((200, 200, 200), 'metal'), .008)
        for q, c in ((.95, (150, 150, 146)), (1.3, (90, 110, 96)), (1.6, (170, 130, 60))): cil(.10, .28, (q, 1.85, 1.65 if q != 1.3 else 2.26), mat(c, 'metal'))
        # flexo
        tubo([(-1.15, -.45, .15), (-1.35, -.35, .85), (-.95, -.55, 1.35)], .025, mat((40, 78, 66), 'brillo')); cil(.20, .05, (-1.15, -.45, .17), mat((40, 78, 66), 'brillo')); o = cil(.24, .28, (-.86, -.60, 1.30), mat((40, 78, 66), 'brillo'), (0, -.55, 0), r2=.09); punto((-.80, -.62, 1.20), (1, .70, .38), 34, .08); bola(.07, (-.80, -.62, 1.20), mat((255, 220, 160), 'luz', 9))
        caja((.62, .44, .03), (0, -.72, .17), mat((226, 214, 186)), .01, (0, 0, .05))
        for k in range(6): caja((.44 - .06 * (k % 3), .008, .003), (-.02, -.58 - k * .05, .188), mat((90, 90, 96)), 0, (0, 0, .05))
        P = Muneco((0, .12, 0), estilo='calvo', pelo=(226, 224, 218), ropa=(84, 98, 92), prenda='rebeca', camisa=(196, 186, 164), gafas=(52, 46, 42), mayor=True, piel=(230, 178, 146)); la = vacio(); o = cil(.018, .42, (0, 0, .12), mat((226, 170, 40), 'brillo'), padre=la); cil(.018, .06, (0, 0, -.12), mat((60, 50, 44)), padre=la, r2=.003, rot=(pi, 0, 0))
        faro = area((-2.4, 3.6, 2.4), (.2, 0, 1.4), (.9, .95, 1), 0, .5); barr = area((-1.4, 1.2, 2.6), (0, 0, 1.5), (.85, .92, 1), 0, .4); fz = [bola(.065, (-1.33 + .5 * q, 2.10, 2.22), mat((235, 242, 255), 'luz', 8)) for q in (0, 1)]
        area((2.5, -4, 3), (0, 0, 1), (.65, .78, 1), 90, 2); area((-2, -4, 2.5), (0, 0, 1.2), (1, .8, .6), 120, 2)
        camara((0, -8.0, 2.0), (0, 0, 1.72), 60, 2.8, (0, -.4, 1.4)) if cam == 'a' else camara((.4, -5.0, 1.8), (-.02, 0, 1.62), 62, 2.4, (0, -.45, 1.5))
        def f(i):
            k = mv((i - 7) / 4) if cam == 'a' else 1; esc = (1 - k); h = Vector((.20 + .05 * esc * sin(i * 1.7), -.74 + .03 * esc * cos(i * 2.3), .30)); la.location = h + Vector((0, -.03, 0)); la.rotation_euler = (.5, .45, 0)
            for q, o in enumerate(fz): s = k * (.55 + .45 * (cam == 'a' or i > 5)); o.scale = (max(.001, s),) * 3; o.location.x = -1.45 + .5 * q + .25 * mv(i / 23)
            barr.data.energy = 26 * k
            if cam == 'a': P.pose(lean=(8 - 4 * k, 0, 0), cab=(16 - 15 * k, -26 * k, 0), mira=(-.8 * k, -.7 + .8 * k), parpado=1 if i in (7, 19) else 0, ceja=(.0 + .9 * k, 0), boca=0 - .15 * k, mi=(-.30, -.62, .26), md=h, gmd=(-30, -10, -10))
            else: j = mv((i - 8) / 4); P.pose(lean=(4, 0, 0), cab=(4 - 2 * j, -24 + 24 * j + .5 * osc(i), 0), mira=(-.9 + .9 * j, .1), parpado=1 if i in (8, 9, 18) else .05, ceja=(.9 - 1.1 * j, .9 * j), boca=-.2, mi=(-.30, -.62, .26), md=h, gmd=(-30, -10, -10))
        return f, .3

    # ------------------------------------------------------------ Expediente Nosotros: dos en el sofá, con manta y tazas
    def pareja(cam):
        salon((238, 216, 192), (190, 140, 96)); sofa((196, 128, 116), 3.0); mundo((1, .88, .74), .55); lampara_pie(1.62, 1.35, 2.5, pot=40); ventana(-1.0, 2.85, 1.0, 1.35, 2.2, (255, 206, 160), 1.0)
        for k, (x, c) in enumerate(((.05, (214, 96, 84)), (.42, (232, 190, 130)), (.80, (120, 150, 150)))): caja((.30, .03, .36), (x, 2.12, 2.95 - .12 * (k % 2)), mat((250, 246, 238)), .005, (0, .07 * (k - 1), 0)); caja((.24, .01, .24), (x, 2.095, 2.98 - .12 * (k % 2)), mat(c), 0, (0, .07 * (k - 1), 0))
        tubo([(-.15, 2.10, 3.22), (.42, 2.08, 3.10), (1.0, 2.10, 3.22)], .008, mat((190, 30, 38)))
        A = Muneco((-.67, .16, 0), estilo='rizado', pelo=(54, 34, 28), piel=(176, 118, 84), ropa=(236, 224, 200), giro=.12); B = Muneco((.67, .16, 0), estilo='corto', pelo=(150, 84, 46), ropa=(186, 60, 56), giro=-.12, barba=None, piel=(240, 186, 152))
        # manta sobre las piernas
        from mathutils import noise
        v, fa = [], []; K = 90
        for j in range(K + 1):
            for i in range(K + 1): a, b = i / K, j / K; x = -1.42 + 2.84 * a; y = .02 - .95 * min(1, b * 1.4); z = .30 + .10 * math.exp(-((abs(x) - .6) / .4) ** 2) - (1.2 * max(0, b - .55)) + .045 * noise.noise(Vector((x * 3, b * 4, 1))) + .02 * sin(x * 16 + 3 * noise.noise(Vector((x, b * 3, 5)))) * b; v.append((x, y - .12 * b, z))
        for j in range(K):
            for i in range(K): q = j * (K + 1) + i; fa.append((q, q + 1, q + K + 2, q + K + 1))
        o = malla(v, fa, mat((224, 158, 150), 'punto')); q = o.modifiers.new('s', 'SOLIDIFY'); q.thickness = .05
        ta = taza((0, 0, 0), (250, 244, 232)); tb = taza((0, 0, 0), (120, 146, 144)); area((-3, -4.5, 4), (0, 0, 1), (1, .86, .70), 230, 3); area((3, -4, 2.5), (0, 0, 1), (1, .80, .72), 90, 3)
        camara((0, -9.0, 1.9), (0, 0, 1.75), 60, 2.8, (0, -.3, 1.4)) if cam == 'a' else camara((0, -6.2, 1.75), (0, 0, 1.68), 62, 2.4, (0, -.3, 1.5))
        def f(i):
            br = .012 * osc(i); ta.location = (-.78, -.62, .52 + br); tb.location = (.80, -.62, .52 - br)
            if cam == 'a': k = mv((i - 6) / 4); r = k * abs(sin(i * 1.25)) * (i < 15); A.pose(lean=(0, 6, 3 + 2 * k), cab=(2, 26, 5), mira=(.8, 0), parpado=1 if i in (4, 21) else 0, ceja=(.4 + .3 * k, 0), boca=.6, abre=.45 * abs(sin(i * 1.5)) * (i < 7), mi=(-.18, -.62, .62 + br), md=(.42, -.45, .66)); B.pose(lean=(0, -6, -2 - 2 * r), cab=(-6 * r, -30 * (1 - .3 * k), -4), mira=(-.8, 0), parpado=1 if r > .55 or i == 9 else 0, ceja=(.2 + .7 * k, 0), boca=.3 + .7 * k, abre=.55 * k * (i < 16) * (.5 + .5 * r), md=(.20, -.62, .62 - br), mi=(-.40, -.50, .60), sube=.02 * r)
            else: k = mv((i - 5) / 6); A.pose(lean=(0, 6, 3 + 2 * k), cab=(0, 24, 7 + 4 * k), mira=(.8, 0), parpado=1 if i in (3, 18) else .05, ceja=(.4, -.3), boca=.8, mi=(-.18, -.62, .62 + br), md=(.42, -.45, .66)); B.pose(lean=(0, -6, -3 - 2 * k), cab=(3 * k, -24 + 4 * k, -7 - 4 * k), mira=(-.8, 0), parpado=1 if i in (10, 11, 20) else .05, ceja=(.5, -.4), boca=.4 + .5 * k, md=(.20, -.62, .62 - br), mi=(-.40, -.50, .60))
        return f, .05

    # ------------------------------------------------------------ Haz la cuenta: Sara en el autobús
    def autobus(cam):
        mundo((.75, .86, 1), .5); az = (44, 82, 120); caja((9, .1, 2.2), (0, 1.25, .1), mat(az), .02); caja((9, .1, 1.4), (0, 1.25, 4.05), mat((226, 226, 220)), .02); g = mat((52, 58, 64)); am = mat((236, 178, 44), 'brillo')
        for x in (-2.55, 1.75): caja((.22, .16, 2.3), (x, 1.22, 2.3), g, .04)
        caja((9, .16, .10), (0, 1.2, 1.24), g, .02); caja((9, .16, .10), (0, 1.2, 3.36), g, .02); cil(.045, 7, (-1.0, .35, 2), am); tubo([(-6, .3, 3.75), (0, .3, 3.75), (6, .3, 3.75)], .04, am)
        for x in (.1, .8): caja((.05, .05, .5), (x, .3, 3.5), mat((40, 40, 44)), .01); toro(.13, .03, (x, .3, 3.15), mat((240, 236, 226)), (pi / 2, 0, 0))
        caja((1.3, .28, 1.75), (.1, .62, .55), mat((38, 104, 112), 'tela'), .13); caja((1.25, .3, .42), (.1, .62, 1.62), mat((222, 160, 48), 'tela'), .13); caja((6, 3, .1), (0, 9, 0), mat((120, 126, 130)), 0); caja((60, .1, 14), (0, 16, 5), mat((190, 220, 240), 'luz', .9), 0)
        import random; rr = random.Random(3); ed = vacio()
        for k in range(16): h = rr.uniform(2.6, 6); c = rr.choice(((226, 184, 130), (238, 224, 198), (206, 130, 96), (240, 206, 150), (214, 200, 190))); x = k * 1.7; caja((1.55, 1, h), (x, 9, h / 2 - .4), mat(c), .02, padre=ed); [caja((.26, .04, .42), (x + q, 8.48, z), mat((84, 100, 116), 'brillo'), .01, padre=ed) for q in (-.45, 0, .45) for z in (1.6, 2.6, 3.6, 4.6) if z < h - .6]
        for k in range(8): bola(.7, (k * 3.4 + .8, 7.2, 1.9), mat((96, 148, 86)), (1, .8, 1.15), ed, 24); cil(.09, 2, (k * 3.4 + .8, 7.2, .8), mat((96, 70, 50)), padre=ed)
        P = Muneco((.1, .05, 0), estilo='recogido', pelo=(74, 44, 30), ropa=(232, 176, 60), prenda='sudadera', tipo='tela', piel=(236, 180, 142), pendientes=(240, 240, 240)); mc = mat((190, 84, 66), 'tela'); caja((.72, .36, .62), (.1, -.50, .20), mc, .14); caja((.46, .12, .28), (.1, -.70, .12), mat((166, 68, 54), 'tela'), .06); toro(.10, .025, (.1, -.5, .54), mc, (pi / 2, 0, 0))
        area((-2.5, -4, 4), (0, 0, 1.2), (1, .93, .84), 190, 3); area((2, .8, 3.8), (0, 0, 1.4), (.8, .9, 1), 60, 1)
        camara((0, -8.0, 1.8), (0, 0, 1.76), 60, 3.2, (0, -.3, 1.4)) if cam == 'a' else camara((.35, -5.0, 1.7), (.08, 0, 1.68), 62, 2.6, (0, -.45, 1.5))
        def f(i):
            ed.location.x = -7 - i * .16 - (0 if cam == 'a' else 4); b = .018 * abs(sin(i * 1.4)); y = math.exp(-((i - 6) / 2.6) ** 2)
            if cam == 'a': P.pose(sube=b, lean=(0, 0, 1.2 * osc(i)), cab=(-12 * y + 5 * mv((i - 10) / 4), 8 - 26 * mv((i - 9) / 4), 3 + 3 * osc(i)), mira=(-.6 * mv((i - 9) / 4), .1), parpado=1 if 4 <= i <= 8 or i == 18 else .22, ceja=(.7 * y, -.7), boca=-.25, abre=1.0 * y if y > .15 else 0, md=(.13 * y + .24 * (1 - y), -.56, 1.05 * y + .50 * (1 - y)), mi=(-.24, -.66, .50), gmd=(0, 0, 0))
            else: k = mv((i - 6) / 3); P.pose(sube=b, cab=(-3 * k, -16 + 14 * k, 5 - 9 * k), mira=(-.7 + .9 * k, .1 + .8 * k * (i < 17)), parpado=1 if i in (6, 18) else 0, ceja=(1.2 * k, 0), boca=-.1 + .75 * k, abre=.45 * k * (i < 13), md=(.52, -.45, .50 + 1.0 * k), mi=(-.24, -.66, .50), gmd=(-15 * k, 8 * k, 0.1))
        return f, 0

    # ------------------------------------------------------------ Cómo sobrevivir: una cena con un móvil de más
    def cena(cam):
        salon((206, 190, 162), (150, 108, 74)); mundo((1, .92, .8), .38); ventana(-1.25, 2.9, .95, 1.4, 2.2, (70, 98, 120), .9); planta(1.7, 1.5, -.9, 1.5); caja((3.3, 1.5, .10), (0, -.65, .16), mat((176, 124, 80), 'madera'), .03)
        tubo([(.1, .1, 5), (.1, .1, 4.2), (.1, .1, 3.45)], .012, mat((40, 40, 40))); torno([(.07, .42), (.12, .38), (.34, .06), (.36, 0), (.33, 0), (.10, .33)], mat((196, 96, 52), 'brillo'), loc=(.1, .1, 3.05)); bola(.10, (.1, .1, 3.12), mat((255, 226, 170), 'luz', 9)); punto((.1, -.1, 2.98), (1, .78, .5), 62, .15)
        for x in (-.62, .62): cil(.33, .03, (x, -.95, .225), mat((244, 238, 224), 'brillo')); [bola(.07, (x + .11 * cos(a), -.95 + .09 * sin(a), .27), mat(c, 'brillo'), padre=None) for a, c in ((0, (196, 70, 48)), (2, (226, 180, 80)), (4, (98, 140, 74)), (5.2, (196, 70, 48)))]
        for x in (-.05, 1.22): torno([(0, 0), (.09, 0), (.105, .26), (.095, .26), (.08, .03), (0, .03)], mat((170, 200, 206), 'brillo'), loc=(x, -.75, .21))
        A = Muneco((-.66, .10, 0), estilo='corto', pelo=(44, 32, 28), ropa=(38, 84, 80), giro=.10, piel=(222, 164, 126)); B = Muneco((.66, .10, 0), estilo='largo', pelo=(120, 70, 40), ropa=(206, 106, 66), giro=-.10, piel=(240, 190, 158), pendientes=(230, 200, 130)); mo = movil(emis=2.6); lz = punto((-.6, -.62, 1.15), (.65, .82, 1), 5, .12)
        area((-3, -4.5, 3.8), (0, 0, 1), (1, .88, .74), 130, 3); area((3, -4, 2.5), (0, 0, 1), (.85, .92, 1), 45, 3)
        camara((0, -9.0, 2.0), (0, 0, 1.72), 60, 2.8, (0, -.3, 1.4)) if cam == 'a' else camara((.5, -5.4, 1.8), (.42, 0, 1.66), 62, 2.2, (.6, -.45, 1.5))
        def f(i):
            mo.location = (-.62, -.60, .80 + .01 * osc(i)); mo.rotation_euler = (-.5, 0, .1); t = .03 * abs(sin(i * 1.6)) * (i % 7 < 4)
            A.pose(lean=(5, 0, 0), cab=(17, 3, 2 + osc(i)), mira=(0, -.9), parpado=.15 if i != 12 else 1, ceja=(.3, 0), boca=.75, mi=(-.16, -.55, .66), md=(.18, -.56 - t, .66 + t), gmi=(-20, 20, 15), gmd=(-20, -20, -15))
            if cam == 'a': k = mv((i - 7) / 4); B.pose(lean=(0, -8, -2), cab=(2 + 6 * k, -34 + 6 * k, -2 - 5 * k), mira=(-.8, -.1 - .5 * k), parpado=1 if i in (7, 19) else .08 + .15 * k, ceja=(.6 - .3 * k, -.9 * k), boca=.7 - 1.2 * k, abre=.5 * abs(sin(i * 1.5)) * (i < 6), mi=(-.36, -.62, .32), md=(.36, -.62, .32))
            else: k = mv((i - 6) / 4); s_ = math.exp(-((i - 7) / 2.5) ** 2); B.pose(lean=(0, -4, 0), cab=(6 - 5 * k, -30 + 30 * k, -5 + 9 * k), mira=(-.8 + .8 * k, -.4 + .4 * k), parpado=1 if i in (6, 7, 18) else .25 * (1 - k), ceja=(.2 + .7 * k, -.8 + .5 * k), boca=-.45, sube=.02 * s_, mi=(-.36, -.62, .32), md=(.34 - .16 * k, -.55, .32 + .74 * k))
        return f, .05

    # ------------------------------------------------------------ Cómo sobrevivir: en la cama, con el móvil
    def cama(cam):
        salon((40, 66, 70)); mundo((.25, .4, .6), .2); ventana(1.15, 2.9, 1.0, 1.4, 2.2, (40, 60, 104), .8); caja((3.1, .22, 1.9), (-.1, .75, .85), mat((150, 98, 64), 'madera'), .12)
        for x, c in ((-.45, (236, 228, 212)), (.45, (226, 214, 196))): caja((1.0, .32, .72), (x, .52, .95), mat(c, 'tela'), .16, (-.15, 0, 0))
        from mathutils import noise
        v, fa = [], []; K = 90
        for j in range(K + 1):
            for i in range(K + 1): a, b = i / K, j / K; x = -1.7 + 3.4 * a; v.append((x, .0 - 2.4 * b, .40 + .20 * math.exp(-((x) / .45) ** 2) * (1 - .3 * b) - .5 * max(0, abs(x) - 1.35) + .06 * noise.noise(Vector((x * 2.2, b * 5, 3))) + .025 * sin(x * 9 + b * 7)))
        for j in range(K):
            for i in range(K): q = j * (K + 1) + i; fa.append((q, q + 1, q + K + 2, q + K + 1))
        o = malla(v, fa, mat((200, 102, 62), 'tela')); q = o.modifiers.new('s', 'SOLIDIFY'); q.thickness = .08
        caja((.7, .6, 1.2), (-1.75, .4, .2), mat((120, 80, 54), 'madera'), .03); cil(.17, .10, (-1.62, .15, .97), mat((236, 230, 214), 'brillo'), (pi / 2, 0, 0)); cil(.14, .11, (-1.62, .14, .97), mat((250, 250, 244)), (pi / 2, 0, 0)); [tubo([(-1.62, .07, .97), (-1.62 + dx / 2, .07, .97 + dz / 2), (-1.62 + dx, .07, .97 + dz)], .010, mat((30, 30, 30))) for dx, dz in ((.055, .055), (0, .10))]
        P = Muneco((0, .22, .12), estilo='mechon', pelo=(70, 48, 36), ropa=(196, 206, 206), piel=(232, 176, 140), tipo='tela'); mo = movil(emis=4); lz = punto((0, -.72, 1.5), (.6, .78, 1), 10, .2); area((2.3, .5, 4), (0, 0, 1.3), (.45, .65, 1), 60, 1.2); area((-2.5, -4, 3), (0, 0, 1), (.6, .72, 1), 75, 3); area((-2.2, .2, 1.8), (0, 0, 1.4), (1, .66, .4), 16, .6)
        camara((0, -8.0, 2.05), (0, 0, 1.86), 60, 2.8, (0, -.3, 1.5)) if cam == 'a' else camara((-.35, -5.0, 1.9), (0, 0, 1.78), 62, 2.4, (0, -.45, 1.6))
        def f(i):
            k = mv((i - 6) / 4); lz.data.energy = 9 + 2 * sin(i * 2.7) * (i < 14)
            if cam == 'a': mo.location = (0, -.42, .95 + .01 * osc(i)); mo.rotation_euler = (-.45, 0, 0); t = .06 * abs(sin(i * .9)); P.pose(lean=(-4, 0, 0), cab=(15, 0, 3 + 2 * osc(i)), mira=(0, -.8), parpado=1 if i in (5, 14) else .30, ceja=(.2, -.3), boca=.05, mi=(-.17, -.58, .70), md=(.17, -.60, .70 + t), gmi=(-20, 20, 15), gmd=(-20, -20, -15))
            else: mo.location = (0, -.42 - .2 * k, .95 - .32 * k); mo.rotation_euler = (-.45 - .5 * k, 0, 0); lz.data.energy *= 1 - .5 * k; P.pose(lean=(-4, 0, 0), cab=(13 - 14 * k, 20 * k * (i < 13) * -1, 2), mira=(-.8 * k * (i < 13), -.8 + .8 * k), parpado=1 if i in (6, 13, 20) else .15 * (1 - k), ceja=(.2 + 1.0 * k, -.6 * k), boca=-.35 * k, mi=(-.17, -.58 - .1 * k, .70 - .28 * k), md=(.17, -.58 - .1 * k, .70 - .28 * k), gmi=(-20, 20, 15), gmd=(-20, -20, -15))
        return f, .3

    # ------------------------------------------------------------ No abras: alguien que abre lo que no debe
    def lector(cam):
        salon((92, 34, 32), (70, 46, 32)); mundo((.8, .5, .35), .12); estanteria(-.95, 1.95, -.9, 1.5, 7, semilla=2, sep=.66); estanteria(1.05, 1.95, -.9, 1.7, 7, semilla=9, sep=.66); caja((3.4, 1.2, .1), (0, -.75, .10), mat(NOG, 'madera'), .02)
        for x, h in ((-1.12, .5), (-1.42, .34)): cil(.11, h, (x, -.6, .15 + h / 2), mat((240, 226, 196), 'piel')); cil(.17, .04, (x, -.6, .17), mat((186, 140, 62), 'metal'))
        ll = [(bola(.045, (x, -.6, .27 + h), mat((255, 190, 90), 'luz', 14), (1, 1, 2.0)), h) for x, h in ((-1.12, .5), (-1.42, .34))]; lv = punto((-1.2, -.7, 1.0), (1, .62, .3), 40, .1); taza((1.15, -.6, .15), (40, 40, 42))
        P = Muneco((0, .14, 0), estilo='flequillo', pelo=(38, 28, 28), ropa=(220, 204, 172), piel=(240, 188, 156), gafas=None); L = libro('abras', .88); area((-2.5, -4.5, 3.6), (0, 0, 1), (1, .82, .62), 135, 2.4); area((2.6, .8, 3.6), (0, 0, 1.2), (1, .5, .4), 60, 1); area((2.6, -4, 2), (0, 0, 1), (.8, .85, 1), 30, 3)
        camara((0, -8.0, 1.9), (0, 0, 1.70), 60, 2.8, (0, -.6, 1.2)) if cam == 'a' else camara((.25, -5.2, 1.75), (0, 0, 1.52), 62, 2.8, (0, -.6, 1.4))
        def f(i):
            lv.data.energy = 40 + 7 * sin(i * 2.1) + 4 * sin(i * 3.7)
            for o, h in ll: o.scale = (1, 1, 2.0 + .3 * sin(i * 2.4 + h * 9))
            if cam == 'a': k = mv((i - 4) / 4); g = math.exp(-((i - 11) / 1.8) ** 2) * sin(i * 3.1); x, z = .05 * g, .66 + .06 * k; L.location = (x, -.72, z); L.rotation_euler = (.12, .10 * g, .04 * g); P.pose(lean=(3 - 7 * mv((i - 10) / 2), 0, 2 * g), cab=(14 - 15 * mv((i - 10) / 2), 0, 3), mira=(0, -.8 + .5 * mv((i - 10) / 2)), parpado=1 if i in (3, 10) else 0, ceja=(.1 + 1.1 * mv((i - 10) / 2), 0), boca=.5 - .4 * k, abre=.75 * mv((i - 10) / 2) * (i < 17), mi=(x - .33, -.70, z), md=(x + .33, -.70, z), gmi=(0, 0, 10), gmd=(0, 0, -10))
            else: k = mv((i - 5) / 5); z = 1.02 - .16 * k; L.location = (0, -.72, z); L.rotation_euler = (.06, .05 * osc(i) * .3, 0); P.pose(lean=(2, 0, 0), cab=(4, -14 + 14 * k, 4 - 6 * k), mira=(-.9 + .9 * k + .7 * k * (12 < i < 17), -.1), parpado=1 if i in (4, 17) else 0, ceja=(1.0 - .4 * k, .3 * k), boca=.9 * k, mi=(-.33, -.70, z), md=(.33, -.70, z), gmi=(0, 0, 10), gmd=(0, 0, -10))
        return f, .3

    # ------------------------------------------------------------ No mires: la foto de cada Nochebuena
    def familia(cam):
        salon((156, 92, 70), (110, 74, 50), 2.6); mundo((1, .8, .6), .32); cuadro(-.55, 3.35, .8, .6, 2.6, (90, 120, 124)); ventana(.85, 3.2, .85, 1.2, 2.6, (40, 58, 96), .7)
        for k in range(5): cil(.95 - k * .18, .75, (-1.95, 1.7, .35 + k * .52), mat((38 + 4 * k, 92 + 5 * k, 62)), r2=.10, bv=0)
        import random; rr = random.Random(5)
        for k in range(46): h = rr.uniform(0, 2.6); r_ = (.92 - h * .33); a = rr.uniform(pi, 2 * pi); bola(.05, (-1.95 + r_ * cos(a), 1.7 + r_ * sin(a), .12 + h), mat(rr.choice(((214, 60, 50), (240, 200, 110), (255, 226, 170))), 'luz' if k % 2 else 'brillo', 5 if k % 2 else 0), seg=16)
        caja((3.5, 1.1, .1), (0, -.70, .12), mat((240, 232, 216), 'tela'), .03); caja((3.52, .03, .8), (0, -1.26, -.25), mat((236, 226, 208), 'tela'), .01); ve = []
        for x in (-.8, 0, .8): cil(.045, .34, (x, -.75, .34), mat((214, 60, 50), 'piel')); cil(.10, .05, (x, -.75, .19), mat((206, 164, 80), 'metal')); ve.append(bola(.03, (x, -.75, .56), mat((255, 196, 100), 'luz', 16), (1, 1, 2), seg=16)); punto((x, -.8, .62), (1, .66, .34), 5, .05)
        for x in (-1.25, -.42, .42, 1.25): cil(.24, .025, (x, -.98, .185), mat((248, 246, 240), 'brillo'))
        pil = Muneco((-.62, .75, .32), estilo='recogido', pelo=(150, 146, 144), ropa=(70, 44, 84), pendientes=(240, 214, 140), mayor=True, esc=.92); lui = Muneco((.18, .85, .42), estilo='corto', pelo=(66, 46, 34), ropa=(60, 100, 84), esc=.95, barba=(66, 46, 34)); mar = Muneco((-1.22, .10, .05), estilo='melena', pelo=(110, 62, 36), ropa=(196, 58, 52), esc=.88); sar = Muneco((-.28, -.02, -.02), estilo='flequillo', pelo=(140, 88, 50), ropa=(236, 222, 190), nino=True, esc=.70); dan = Muneco((.42, .02, -.06), estilo='mechon', pelo=(84, 54, 36), ropa=(224, 164, 60), nino=True, esc=.66)
        tom = Muneco((1.15, .15, .10), estilo='calvo', pelo=(176, 170, 164), ropa=(74, 84, 104), prenda='traje', corbata=(150, 40, 40), camisa=(240, 236, 226), bigote=(170, 164, 158), gafas=(60, 50, 44), mayor=True, tipo='tela', esc=.94)
        fl = area((0, -7, 2.8), (0, 0, 1.2), (1, 1, 1), 0, .5); area((-3, -4.5, 4.2), (0, 0, 1), (1, .82, .62), 190, 3); area((3, -4.5, 3), (0, 0, 1), (1, .78, .62), 70, 3)
        camara((0, -9.6, 1.95), (0, 0, 1.62), 60, 4, (0, .1, 1.3)) if cam == 'a' else camara((.55, -6.6, 1.95), (.52, 0, 1.66), 62, 3.2, (.9, .0, 1.4))
        def f(i):
            for q, o in enumerate(ve): o.scale = (1, 1, 2 + .35 * sin(i * 2.2 + q * 2))
            j = i if cam == 'a' else 30; fin = mv((j - 10) / 2); s_ = .4 + .4 * fin
            for q, (P, g) in enumerate(((pil, 0), (lui, 10), (mar, -4), (sar, 12), (dan, 14))): P.pose(cab=(0, (g + 16) * (1 - fin) * (1 if P is not mar else .6), 2 * osc(i, 1, q)), mira=((.8 if fin < .5 else 0), 0), parpado=1 if i == (5 + 3 * q) % 22 else 0, ceja=(.3 + (.5 if P in (sar, dan) else 0), 0), boca=(.35 if P is pil else .9) * s_ + .1, abre=.4 * (P in (dan, lui)) * (4 < j < 11), mi=(-.30, -.50, .30) if P in (sar, dan) else None, md=(.30, -.50, .30) if P in (sar, dan) else None)
            if cam == 'a': u = mv(i / 9); tom.loc0 = Vector((3.2 - 2.05 * u, -.9 + 1.05 * u, .10)); r = 1 - mv((i - 8) / 3); tom.g.rotation_euler = (0, 0, -.9 * r); tom.pose(sube=.12 * r * abs(sin(i * 1.5)), lean=(4 * r, 0, 10 * r), cab=(0, 25 * r, 0), mira=(.4 * r, 0), parpado=1 if i in (12, 20) else 0, ceja=(.9 * r + .3, 0), boca=.5, abre=.7 * r, mi=(-.5 + .1 * r, -.45, .55 + .25 * r * sin(i * 1.5)), md=(.5, -.45 * r - .1, .35 + .35 * r * abs(cos(i * 1.5))))
            else: q = math.exp(-((i - 9) / 1.1) ** 2); fl.data.energy = 700 * q; b = abs(sin(i * .9)) * (1 - mv((i - 6) / 3)); tom.pose(sube=.02 * b, cab=(0, -8 + 8 * mv(i / 5), 0), mira=(0, 0), parpado=1 if 9 <= i <= 11 or i == 19 else 0, ceja=(.8 * b + .3 + .3 * q, 0), boca=.55, abre=.5 * b, mi=(-.42, -.42, .40), md=(.10, -.44, .78 - .05 * b))
        return f, .0

    # ------------------------------------------------------------ No creas: el forastero del agua y la niña que no se cree nada
    def forastero(cam):
        mundo((.55, .75, 1), .75); caja((40, .1, 20), (0, 14, 6), mat((150, 200, 232), 'luz', .85), 0); caja((16, 16, .1), (0, 3, -.95), mat((206, 176, 134)), 0); bl = (244, 236, 220); tj = mat((186, 96, 62))
        for x, w, h, y in ((-2.3, 1.9, 3.1, 4), (-.5, 1.7, 2.6, 4.6), (1.2, 1.8, 3.3, 4.2), (2.9, 1.7, 2.7, 4.5)):
            caja((w, 1.5, h), (x, y, h / 2 - .9), mat(bl), .03)
            for q in (-1, 1): caja((w + .2, 1.0, .10), (x, y + q * .42, h - .68), tj, .03, (-q * .55, 0, 0))
            for q in (-.42, .42): caja((.34, .05, .5), (x + q, y - .77, h - 1.65), mat((70, 104, 110)), .02); caja((.44, .12, .06), (x + q, y - .80, h - 1.95), mat((160, 110, 70)), .01); bola(.09, (x + q, y - .86, h - 1.86), mat((210, 60, 60)), seg=16)
        caja((1.1, .06, 1.1), (1.25, 1.35, 1.9), mat((228, 206, 160)), .02) if 0 else None
        torno([(0, 0), (.85, 0), (.9, .5), (.98, .55), (.98, .62), (.82, .62), (.78, .42), (0, .42)], mat((196, 188, 172)), loc=(1.35, 2.0, -.9)); cil(.78, .02, (1.35, 2.0, -.42), mat((120, 184, 200), 'brillo')); cil(.12, 1.3, (1.35, 2.0, -.2), mat((196, 188, 172))); bola(.2, (1.35, 2.0, .5), mat((196, 188, 172)))
        J = Muneco((-.35, .1, 0), estilo='corto', pelo=(52, 40, 36), ropa=(128, 130, 134), prenda='traje', corbata=(150, 36, 40), bigote=(52, 40, 36), tipo='tela', piernas=(110, 112, 116)); caja((.85, .32, .60), (-.98, -.30, -.55), mat((120, 70, 42), 'madera'), .06); toro(.10, .025, (-.98, -.30, -.22), mat((70, 40, 26)), (pi / 2, 0, 0))
        I = Muneco((.62, -.45, -.42), estilo='largo', pelo=(98, 58, 34), ropa=(206, 74, 62), nino=True, esc=.76, piernas=(60, 78, 112))
        bo = vacio(); torno([(0, 0), (.10, 0), (.11, .04), (.11, .30), (.04, .42), (.04, .50), (0, .50)], mat((150, 206, 220), 'brillo'), bo); cil(.045, .05, (0, 0, .52), mat((180, 130, 80)), padre=bo); cil(.113, .16, (0, 0, .17), mat((250, 246, 234)), padre=bo, bv=0); cil(.115, .05, (0, 0, .17), mat((196, 40, 40)), padre=bo, bv=0)
        area((-4, -5, 6), (0, 0, 1), (1, .90, .74), 620, 1.6); area((3, -4, 2.5), (0, 0, 1), (.8, .9, 1), 60, 3)
        camara((0, -9.4, 1.75), (.05, 0, 1.42), 60, 3.6, (0, -.2, 1.3)) if cam == 'a' else camara((.95, -5.3, 1.15), (.58, -.4, 1.12), 62, 2.6, (.62, -.8, 1.0))
        def f(i):
            sp = .02 * sin(i * 1.3); hb = J.en_mundo((-.55, -.42, 1.42 + sp)); bo.location = hb + Vector((0, -.06, -.12)); bo.rotation_euler = (0, .08 * sin(i * .9), 0); habla = abs(sin(i * 1.35)) * (i < 15)
            J.pose(lean=(0, 6, -2 + osc(i)), cab=(-2, 18 + 6 * sin(i * .5), 4 * sin(i * .6)), mira=(.6, -.4), parpado=1 if i in (6, 19) else 0, ceja=(.7 + .3 * sin(i * .8), 0), boca=.95, abre=.55 * habla, mi=(-.55, -.42, 1.42 + sp), md=(.62, -.40, .80 + .12 * sin(i * .7)))
            if cam == 'a': k = mv((i - 8) / 3); I.pose(cab=(-9, -24 + 10 * k, 4 + 8 * k), mira=(-.8, .5 - .3 * k), parpado=1 if i in (8, 20) else .15 * k, ceja=(.3 + .3 * k, .9 * k), boca=-.3, mi=(.16, -.42, .56), md=(-.14, -.46, .50))
            else: k = mv((i - 5) / 4); I.pose(lean=(0, 0, 1.5 * osc(i)), cab=(-5 + 4 * k, -28 + 28 * k, 5 + 6 * k), mira=(-.9 + .9 * k, .4 * (1 - k)), parpado=1 if i in (5, 6, 18) else .22, ceja=(.5, 1.0 - .3 * k), boca=-.35 + .15 * k, abre=.45 * abs(sin(i * 1.6)) * (8 < i < 15), mi=(.16, -.42, .56), md=(-.14, -.46, .50))
        return f, .0

    # ------------------------------------------------------------ No elijas: ORÁCULO y el salón recreativo
    def oraculo(cam):
        from PIL import Image, ImageDraw, ImageFont
        salon((44, 36, 78), (56, 50, 70)); mundo((.4, .4, .9), .22); rosa = (255, 70, 150); cian = (70, 220, 255)
        for z, c in ((3.75, rosa), (3.62, cian)): tubo([(-3, 2.1, z), (0, 2.1, z), (3, 2.1, z)], .025, mat(c, 'luz', 7))
        az = mat((26, 38, 88), 'brillo'); O = vacio((-.62, .35, 0)); caja((1.35, 1.0, 1.35), (0, .1, -.25), az, .05, padre=O); caja((1.35, .75, 1.75), (0, .22, 1.25), az, .06, padre=O); caja((1.45, .85, .42), (0, .14, 2.30), az, .05, padre=O); caja((1.35, .62, .10), (0, -.38, .50), mat((40, 54, 110), 'brillo'), .03, (.25, 0, 0), O); caja((1.12, .06, .92), (0, -.17, 1.42), mat((14, 16, 18), 'brillo'), .05, padre=O)
        import random; rr = random.Random(8)
        for k in range(20):   # estrellas pintadas a mano
            x, z = rr.uniform(-.6, .6), rr.uniform(-.8, .36); s_ = rr.uniform(.03, .065); pt = [(x + (s_ if q % 2 == 0 else s_ * .42) * sin(q * pi / 5), -.412, z + (s_ if q % 2 == 0 else s_ * .42) * cos(q * pi / 5)) for q in range(10)]; malla([(x, -.412, z)] + pt, [(0, q + 1, (q + 1) % 10 + 1) for q in range(10)], mat((246, 224, 150), 'luz', 1.2), O, False)
        def pantalla(lin, n):
            im = Image.new('RGB', (512, 400), (4, 20, 12)); d = ImageDraw.Draw(im); fo = ImageFont.truetype(os.path.join(RA, 'assets', 'fuentes', 'VT323-Regular.ttf'), 66)
            for q, t in enumerate(lin): d.text((256, 60 + q * 74), t, font=fo, fill=(110, 255, 160), anchor='mm')
            p = f'/tmp/_or{os.getpid()}_{n}.png'; im.save(p); m = bpy.data.materials.new('pant'); m.use_nodes = True; nn, l = m.node_tree.nodes, m.node_tree.links; t = nn.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(p); b = nn['Principled BSDF']; b.inputs['Base Color'].default_value = (0, 0, 0, 1); l.new(t.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 3.2; o = malla([(-.50, -.205, 1.02), (.50, -.205, 1.02), (.50, -.205, 1.82), (-.50, -.205, 1.82)], [(0, 1, 2, 3)], m, O, False); u = o.data.uv_layers.new()
            for a, c in zip(u.data, ((0, 0), (1, 0), (1, 1), (0, 1))): a.uv = c
            return o
        im = Image.new('RGB', (900, 250), (16, 20, 50)); d = ImageDraw.Draw(im); d.text((450, 125), 'ORÁCULO', font=ImageFont.truetype(os.path.join(RA, 'assets', 'fuentes', 'Anton-Regular.ttf'), 170), fill=(255, 214, 110), anchor='mm'); p = f'/tmp/_or{os.getpid()}_t.png'; im.save(p); m = bpy.data.materials.new('rot'); m.use_nodes = True; t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(p); b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (0, 0, 0, 1); m.node_tree.links.new(t.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 2.2; o = malla([(-.66, -.30, 2.13), (.66, -.30, 2.13), (.66, -.30, 2.47), (-.66, -.30, 2.47)], [(0, 1, 2, 3)], m, O, False); u = o.data.uv_layers.new()
        for a, c in zip(u.data, ((0, 0), (1, 0), (1, 1), (0, 1))): a.uv = c
        p1 = pantalla(['ELIGE', '', '¿A o B?'], 1); p2 = pantalla(['YA LO', 'SABÍA'], 2); bt = [cil(.075, .06, (x, -.46, .585), mat(c, 'luz', 1.6), (.25, 0, 0), O) for x, c in ((-.15, (230, 50, 50)), (.15, (250, 200, 60)))]; cil(.02, .22, (-.42, -.42, .66), mat((200, 200, 200), 'metal'), padre=O); bola(.06, (-.42, -.42, .78), mat((220, 40, 40), 'brillo'), padre=O)
        E = Muneco((.66, -.05, 0), estilo='mechon', pelo=(70, 46, 32), ropa=(240, 226, 196) if cam == 'a' else (240, 226, 196), tipo='tela', giro=-.25, gafas=(40, 40, 46), piernas=(60, 80, 116)); la = tubo([(.44, -.16, .12), (.50, .0, .15), (.54, .20, .18)], .018, mat((236, 180, 40), 'brillo'), E.h)
        if cam == 'b': E.g.location = (9, 9, 0); E.loc0 = Vector((9, 9, 0)); M = Muneco((.62, -.15, 0), estilo='largo', pelo=(52, 34, 28), ropa=(226, 96, 84), tipo='tela', piel=(226, 166, 126), pendientes=(250, 220, 120), giro=-.1, piernas=(230, 226, 214))
        lz = punto((-.62, -.55, 1.5), (.35, 1, .55), 14, .25); area((3, -4, 4), (0, 0, 1), rosa and (1, .55, .75), 130, 1.6); area((-3, -4.5, 3), (0, 0, 1), (.55, .75, 1), 130, 2); area((1.5, -5, 2), (.5, 0, 1.3), (1, .88, .76), 70, 2)
        camara((0, -9.4, 1.85), (0, 0, 1.52), 60, 4, (0, -.2, 1.4)) if cam == 'a' else camara((.75, -6.0, 1.75), (.36, 0, 1.6), 62, 2.8, (.62, -.5, 1.5))
        def f(i):
            if cam == 'a':
                k = mv((i - 3) / 3) * (1 - mv((i - 8) / 3)); w = i >= 8; w = bool(w); p1.location.y = .1 * w; p2.location.y = .1 * (not w); lz.data.energy = 14 + 16 * w * (.6 + .4 * sin(i * 2.4) * (i < 14)); bt[1].location.z = .585 - .03 * (5 <= i <= 8); so = mv((i - 9) / 2); hw = E.g.matrix_world.inverted() @ Vector((-.42, -.16, .72)); a = Vector((-.40, -.45, .45)); md = a.lerp(hw, k) + Vector((0, 0, 0)); E.pose(lean=(0, -8 * k, 5 * k - 3 * so), cab=(5 * k - 4 * so, -30 + 8 * so, -3), mira=(-.8, -.4 * k), parpado=1 if i in (8, 19) else 0, ceja=(.3 + 1.0 * so, 0), boca=.4 - .2 * so, abre=.8 * so * (i < 18), mi=md, md=(.45, -.35, .35 + .5 * so))
            else: p1.location.y = .1; p2.location.y = 0; k = mv((i - 6) / 4); M.pose(lean=(0, 0, 1.2 * osc(i)), cab=(-2, -30 + 30 * k, -5 + 9 * k), mira=(-.8 + .8 * k, 0), parpado=1 if i in (6, 7, 19) else .12, ceja=(.3 + .5 * k, .3), boca=.1 + .5 * k, abre=.4 * abs(sin(i * 1.6)) * (9 < i < 15), mi=(.16, -.42, .56), md=(-.14, -.46, .50))
        return f, .1

    # ------------------------------------------------------------ No leas: cuatro libros en el carro de una biblioteca vacía
    def carro(cam):
        salon((62, 78, 76), (84, 62, 46), 2.6); mundo((.5, .65, .8), .24)
        for x, s_ in ((-1.75, 3), (0, 4), (1.75, 6)): estanteria(x, 2.3, -.9, 1.6, 7, llena=.10, semilla=s_, sep=.66)
        md = mat((168, 116, 72), 'madera'); mt = mat((190, 176, 150), 'metal'); C_ = vacio()
        for z in (-.55, .28): caja((3.0, .95, .08), (0, -.25, z), md, .02, padre=C_); caja((3.0, .06, .20), (0, .20, z + .12), md, .02, padre=C_)
        for x in (-1.5, 1.5): caja((.08, .95, 1.6), (x, -.25, .0), md, .03, padre=C_); [toro(.09, .045, (x * .93, y, -.84), mat((40, 40, 42)), (0, pi / 2, 0), C_) for y in (-.6, .1)]
        import random; rr = random.Random(2)
        for k in range(9): h = rr.uniform(.4, .52); caja((.09, .32, h), (-1.2 + k * .12, -.2, -.50 + h / 2), mat(rr.choice(((120, 60, 50), (60, 86, 90), (190, 160, 110)))), .01, (0, .0, 0), C_)
        Ls = [libro(n, .92, None, (x, -.35, .80), (0, 0, 0), .15) for n, x in zip(('abras', 'mires', 'creas', 'elijas'), (-1.05, -.35, .35, 1.05))]; tubo([(.9, .8, 4.6), (.9, .8, 4.0), (.9, .8, 3.45)], .012, mat((40, 40, 40))); torno([(.06, .3), (.32, .05), (.34, 0), (.31, 0), (.05, .24)], mat((50, 92, 78), 'brillo'), loc=(.9, .8, 3.15)); bola(.09, (.9, .8, 3.2), mat((255, 226, 170), 'luz', 10)); punto((.9, .5, 3.0), (1, .78, .5), 60, .12)
        area((-3, -4.5, 4), (0, 0, .8), (1, .84, .64), 210, 2.2); area((3, -4, 2), (0, 0, .8), (.7, .85, 1), 60, 3); area((0, 1.4, 3), (0, 0, .8), (1, .75, .5), 50, 1.4)
        camara((0, -9.0, 1.75), (0, 0, 1.32), 60, 3.4, (0, -.4, .9)) if cam == 'a' else camara((-.9, -6.4, 1.35), (.05, 0, 1.08), 60, 2.8, (0, -.4, .9))
        def f(i):
            for q, L in enumerate(Ls):
                c = 2 + q * 4.2 if cam == 'a' else (3, 14, 8, 19)[q]; e = math.exp(-((i - c) / 1.5) ** 2); s_ = sin(i * 2.6); L.location.z = .80 + .13 * e * abs(s_); L.rotation_euler = (-.06 + .10 * e, .07 * e * s_ + (.05 * (-1) ** q if cam == 'b' else 0), .25 * e * (-1 if q > 1 else 1) + .03 * osc(i, 1, q))
        return f, .5

    ESC = dict(ines=ines, walter=walter, pareja=pareja, autobus=autobus, cena=cena, cama=cama, lector=lector, familia=familia, forastero=forastero, oraculo=oraculo, carro=carro)
    RA = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D, esc, cam = sys.argv[1:4]; rx, ry, spp = (int(x) for x in (sys.argv[4:7] or (608, 1080, 12))); fr = [int(x) for x in sys.argv[7].split(',')] if len(sys.argv) > 7 else range(N)
    os.makedirs(D, exist_ok=True); fr = [i for i in fr if not os.path.exists(f'{D}/{esc}_{cam}_{i:02d}.jpg')]
    if not fr: return
    limpia(); f, ex = ESC[esc](cam); prepara(rx, ry, spp, ex)
    for i in fr: t = time.time(); f(i); foto(f'{D}/{esc}_{cam}_{i:02d}_.jpg'); os.replace(f'{D}/{esc}_{cam}_{i:02d}_.jpg', f'{D}/{esc}_{cam}_{i:02d}.jpg'); print('FRAME', esc, cam, i, round(time.time() - t, 1), flush=True)


def montar(D):
    import glob
    dst = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets', 'situaciones'); os.makedirs(dst, exist_ok=True)
    for a in sorted(glob.glob(f'{D}/*_00.jpg')):
        k = os.path.basename(a)[:-7]
        if len(glob.glob(f'{D}/{k}_[0-9][0-9].jpg')) < N: print('incompleta', k); continue
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '10', '-i', f'{D}/{k}_%02d.jpg', '-vf', 'scale=1080:1920:flags=lanczos,unsharp=5:5:0.5,format=yuv420p', '-c:v', 'libx264', '-crf', '17', '-preset', 'slow', f'{dst}/{k}.mp4'], check=True); print('toma', k)


if __name__ == '__main__': montar(sys.argv[1]) if sys.argv[2] == 'montar' else main()
