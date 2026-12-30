"""Muñecos 3D articulados y utilería para las escenas con personajes (ver escenas.py). Miran hacia -Y, donde está la cámara.
Un muñeco mide unas 2,3 unidades sentado (busto) y se mueve con pose(...) en cada fotograma."""
import bpy, math, os, random
from mathutils import Vector, Euler, noise
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def limpia():
    bpy.ops.wm.read_factory_settings(use_empty=True); _M.clear()


_M = {}
def lin(c): return tuple((x / 255 / 12.92 if x / 255 <= .04045 else ((x / 255 + .055) / 1.055) ** 2.4) for x in c)


def mat(col, tipo='plast', emis=0.0):
    """col en RGB 0-255. tipo: piel | tela | punto | pelo | plast | brillo | metal | madera | luz"""
    k = (tuple(col), tipo, emis)
    if k in _M: return _M[k]
    m = bpy.data.materials.new(str(k)); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; b = n['Principled BSDF']; c = lin(col)
    I = b.inputs; I['Base Color'].default_value = (*c, 1); I['Roughness'].default_value = dict(piel=.5, tela=.92, punto=.95, pelo=.55, plast=.5, brillo=.12, metal=.3, madera=.5).get(tipo, .6)
    if tipo == 'luz' or emis: I['Emission Color'].default_value = (*c, 1); I['Emission Strength'].default_value = emis or 3
    if tipo == 'metal': I['Metallic'].default_value = 1
    if tipo == 'brillo': I['Coat Weight'].default_value = .6
    if tipo == 'piel': I['Subsurface Weight'].default_value = .18; I['Subsurface Radius'].default_value = (.12, .05, .03); I['Subsurface Scale'].default_value = .5
    if tipo in ('tela', 'punto'): I['Sheen Weight'].default_value = .35; I['Sheen Roughness'].default_value = .5
    tc = n.new('ShaderNodeTexCoord')
    def bump(h, st, d): q = n.new('ShaderNodeBump'); q.inputs['Strength'].default_value = st; q.inputs['Distance'].default_value = d; l.new(h, q.inputs['Height']); l.new(q.outputs[0], I['Normal'])
    if tipo in ('piel', 'plast', 'tela'):
        t = n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = 90 if tipo == 'tela' else 7; t.inputs['Detail'].default_value = 5; l.new(tc.outputs['Object'], t.inputs[0]); bump(t.outputs[0], .35 if tipo == 'tela' else .10, .012 if tipo == 'tela' else .05)
    if tipo == 'punto':
        w = n.new('ShaderNodeTexWave'); w.bands_direction = 'Z'; w.inputs['Scale'].default_value = 11; w.inputs['Distortion'].default_value = .4; l.new(tc.outputs['Object'], w.inputs[0]); bump(w.outputs[1], .5, .02)
    if tipo == 'madera':
        mp = n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.5, 6, 6); l.new(tc.outputs['Object'], mp.inputs[0]); t = n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = 3; t.inputs['Detail'].default_value = 9; t.inputs['Distortion'].default_value = .7; l.new(mp.outputs[0], t.inputs[0])
        r = n.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .32; r.color_ramp.elements[0].color = (*[x * .5 for x in c], 1); r.color_ramp.elements[1].position = .68; r.color_ramp.elements[1].color = (*[min(1, x * 1.25) for x in c], 1); l.new(t.outputs[0], r.inputs[0]); l.new(r.outputs[0], I['Base Color']); bump(t.outputs[0], .2, .02)
    _M[k] = m; return m


def mat_imagen(ruta, rough=.45):
    m = bpy.data.materials.new('img'); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; t = n.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(ruta); l.new(t.outputs[0], n['Principled BSDF'].inputs['Base Color']); n['Principled BSDF'].inputs['Roughness'].default_value = rough; return m


# ---------------------------------------------------------------- formas
def _obj(m, padre=None, liso=True, bv=0, sub=0):
    o = bpy.context.object
    if m: o.data.materials.append(m)
    if liso:
        for p in o.data.polygons: p.use_smooth = True
    if bv: b = o.modifiers.new('b', 'BEVEL'); b.width = bv; b.segments = 4; b.limit_method = 'ANGLE'
    if sub: s = o.modifiers.new('s', 'SUBSURF'); s.levels = s.render_levels = sub
    if padre: o.parent = padre
    return o
def vacio(loc=(0, 0, 0), padre=None):
    o = bpy.data.objects.new('v', None); bpy.context.scene.collection.objects.link(o); o.location = loc; o.parent = padre; return o
def bola(r, loc, m, esc=(1, 1, 1), padre=None, seg=48): bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, radius=r, location=loc); o = _obj(m, padre); o.scale = esc; return o
def caja(dim, loc, m, bv=.03, rot=(0, 0, 0), padre=None):
    bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.scale = dim; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); o.location = loc; o.rotation_euler = rot; return _obj(m, padre, True, min(bv, min(dim) * .45))
def cil(r, h, loc, m, rot=(0, 0, 0), padre=None, bv=.01, r2=None): bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=r, radius2=r if r2 is None else r2, depth=h, location=loc, rotation=rot); return _obj(m, padre, True, bv)
def toro(R, r, loc, m, rot=(0, 0, 0), padre=None): bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=64, minor_segments=20, location=loc, rotation=rot); return _obj(m, padre)
def malla(v, f, m, padre=None, liso=True):
    me = bpy.data.meshes.new('m'); me.from_pydata(v, [], f); me.update(); o = bpy.data.objects.new('m', me); bpy.context.scene.collection.objects.link(o); me.materials.append(m); o.parent = padre
    for p in me.polygons: p.use_smooth = liso
    return o
def tubo(pts, r, m, padre=None):
    cu = bpy.data.curves.new('t', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 6; cu.resolution_u = 16; cu.use_fill_caps = True; s = cu.splines.new('BEZIER'); s.bezier_points.add(len(pts) - 1); cu.materials.append(m)
    o = bpy.data.objects.new('t', cu); bpy.context.scene.collection.objects.link(o); o.parent = padre; mueve(o, pts); return o
def mueve(o, pts):
    for p, x in zip(o.data.splines[0].bezier_points, pts): p.co = x; p.handle_left_type = p.handle_right_type = 'AUTO'
def torno(prof, m, padre=None, esc=(1, 1, 1), loc=(0, 0, 0), seg=64):
    v = [(r * math.cos(2 * math.pi * s / seg), r * math.sin(2 * math.pi * s / seg), z) for s in range(seg) for r, z in prof]; P = len(prof)
    o = malla(v, [(s * P + p, ((s + 1) % seg) * P + p, ((s + 1) % seg) * P + p + 1, s * P + p + 1) for s in range(seg) for p in range(P - 1)], m, padre); o.scale = esc; o.location = loc; q = o.modifiers.new('s', 'SUBSURF'); q.levels = q.render_levels = 1; return o
def sm(a, b, x): x = min(1, max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x)


def libro(nombre, alto=1.0, padre=None, loc=(0, 0, 0), rot=(0, 0, 0), grueso=.12):
    """Libro cerrado con la cubierta real mirando a -Y."""
    ruta = os.path.join(RAIZ, 'assets', 'cubiertas', nombre + '.jpg'); m = mat_imagen(ruta); im = [i for i in bpy.data.images if os.path.basename(i.filepath) == nombre + '.jpg'][0]; w = alto * im.size[0] / im.size[1]
    claro = nombre in ('cuenta', 'hiper', 'tequiero'); g = vacio(loc, padre); g.rotation_euler = rot; caja((w - .03, grueso - .03, alto - .03), (.01, 0, 0), mat((235, 228, 212)), .005, padre=g)
    t = mat((236, 230, 218) if claro else (150, 105, 60) if nombre == 'nosotros' else (18, 18, 20)); caja((w, .018, alto), (0, grueso / 2 - .009, 0), t, .005, padre=g); caja((.018, grueso, alto), (-w / 2 + .009, 0, 0), t, .005, padre=g); caja((w, .018, alto), (0, -grueso / 2 + .009, 0), t, .005, padre=g)
    y = -grueso / 2 - .0015; o = malla([(-w / 2, y, -alto / 2), (w / 2, y, -alto / 2), (w / 2, y, alto / 2), (-w / 2, y, alto / 2)], [(0, 1, 2, 3)], m, g, False); u = o.data.uv_layers.new()
    for q, c in zip(u.data, ((0, 0), (1, 0), (1, 1), (0, 1))): q.uv = c
    return g


def movil(padre=None, loc=(0, 0, 0), rot=(0, 0, 0), luz=(205, 225, 255), emis=2.5):
    """Móvil con la pantalla hacia +Y (hacia quien lo sujeta)."""
    g = vacio(loc, padre); g.rotation_euler = rot; caja((.30, .035, .58), (0, 0, 0), mat((44, 46, 54)), .03, padre=g); caja((.265, .006, .53), (0, .019, 0), mat(luz, 'luz', emis), .02, padre=g); caja((.10, .02, .10), (.07, -.022, .20), mat((45, 46, 52), 'brillo'), .02, padre=g); return g


def taza(loc, col, padre=None, r=.13):
    g = vacio(loc, padre); c = mat(col, 'brillo'); torno([(0, .01), (r * .85, .01), (r, .05), (r, r * 2.1), (r * .9, r * 2.1), (r * .88, .06), (0, .05)], c, g); torno([(0, r * 1.75), (r * .92, r * 1.75)], mat((52, 28, 14), 'brillo'), g); toro(r * .55, r * .17, (r * 1.15, 0, r * 1.1), c, (math.pi / 2, 0, 0), g); return g


def estanteria(x, y, z0, ancho, baldas, sep=.62, llena=.9, semilla=1, col=(96, 62, 38), prof=.34, tonos=((120, 40, 36), (38, 66, 74), (196, 160, 96), (70, 60, 50), (150, 120, 90), (44, 52, 86), (178, 96, 60), (210, 200, 180))):
    r = random.Random(semilla); md = mat(col, 'madera'); alto = sep * baldas
    for i in range(baldas + 1): caja((ancho, prof, .05), (x, y, z0 + i * sep), md, .01)
    for s in (-1, 1): caja((.06, prof, alto + .05), (x + s * ancho / 2, y, z0 + alto / 2), md, .01)
    caja((ancho, .03, alto), (x, y + prof / 2, z0 + alto / 2), mat(tuple(c * .6 for c in col)), .005)
    for i in range(baldas):
        q = x - ancho / 2 + .06
        while q < x + ancho / 2 - .14:
            w = r.uniform(.05, .11); h = r.uniform(.34, .50)
            if r.random() < llena: caja((w * .94, r.uniform(.2, .27), h), (q + w / 2, y - .02, z0 + i * sep + .03 + h / 2), mat(r.choice(tonos)), .012, (0, r.choice((0, 0, 0, 0, .1)), 0))
            q += w


# ---------------------------------------------------------------- pelo: una malla que envuelve la cabeza
def _pelo(estilo, m, cab, R):
    v, f = [], []; N, P = 128, 72; sem = Vector((3.1, 7.7, 1.3))
    for j in range(P + 1):
        for i in range(N):
            th, ph = math.pi * j / P, 2 * math.pi * i / N; d = Vector((math.sin(th) * math.sin(ph), -math.sin(th) * math.cos(ph), math.cos(th))); az = abs(math.atan2(d.x, -d.y)); x, y, z = d   # az: 0 = frente, pi = nuca
            lado = sm(.95, 1.35, az); atras = sm(1.5, 2.1, az); ray = 1 + .010 * math.sin(ph * 34 + 5 * noise.noise(d * 2)) + .02 * noise.noise(d * 3 + sem)
            if estilo in ('corto', 'mechon'): lim = .50 + .10 * math.sin(az * 2.2 + (.6 if x > 0 else 0)) - lado * .55 - atras * .55; vol = 1.09 + .10 * sm(.2, 1, z) * (1 - .4 * atras)
            elif estilo == 'melena': lim = .42 + .22 * sm(0, .8, abs(x + .25)) - lado * 1.35 - atras * .5; vol = 1.12 + .07 * lado
            elif estilo == 'largo': lim = .46 + .12 * sm(0, .8, abs(x)) - lado * 1.4 - atras * .5; vol = 1.11 + .06 * lado
            elif estilo == 'recogido': lim = .50 - .1 * x - lado * .5 - atras * .5; vol = 1.07
            elif estilo == 'rizado': lim = .45 - lado * .62 - atras * .5; vol = 1.20 + .13 * noise.noise(d * 5.5 + sem) + .05 * noise.noise(d * 12)
            elif estilo == 'calvo': lim = 0; vol = 1.08 + .06 * noise.noise(d * 6)
            elif estilo == 'flequillo': lim = .22 - lado * 1.2 - atras * .5; vol = 1.10 + .05 * lado
            else: lim = 2; vol = 1
            k = sm(lim - .05, lim + .09, z) if estilo != 'calvo' else sm(1.25, 1.6, az) * (1 - sm(.22, .42, z)) * sm(-.60, -.45, z); r = R * (.93 * (1 - k) + vol * ray * k); q = Vector((d.x * r, d.y * r * .97, d.z * r * 1.02))
            if estilo in ('melena', 'largo', 'flequillo') and k > 0 and z < .1:   # cae recto por los lados y por detrás
                cae = (.1 - z) * lado * {'melena': .30, 'largo': .95, 'flequillo': .42}[estilo]; q.z -= cae * R; q.x *= 1 + .10 * sm(0, .8, -z) * lado; hz = max(.001, math.hypot(d.x, d.y)); q.x += d.x / hz * R * max(0, 1.02 - hz) * .55 * k * lado; q.y += d.y / hz * R * max(0, 1.0 - hz) * .55 * k * atras
            v.append(q)
    for j in range(P):
        for i in range(N): a, b = j * N + i, j * N + (i + 1) % N; f.append((a, a + N, b + N, b))
    o = malla(v, f, m, cab); s = o.modifiers.new('s', 'SMOOTH'); s.iterations = 3; s.factor = .5; return o


class Muneco:
    """cfg: piel, pelo (color), estilo, ropa, tipo (material de la ropa), prenda (jersey|traje|rebeca|bata|sudadera), gafas, barba, bigote, alto, ancho, mejillas, ojos"""
    R = .50
    def __init__(s, loc=(0, 0, 0), giro=0, esc=1.0, piel=(236, 178, 140), pelo=(60, 38, 26), estilo='corto', ropa=(150, 50, 45), tipo='punto', prenda='jersey', camisa=(240, 236, 226), corbata=(120, 30, 34), gafas=None, barba=None, bigote=None, ancho=1.0, mayor=False, nino=False, pendientes=None, piernas=None):
        s.g = vacio(loc); s.g.rotation_euler = (0, 0, giro); s.g.scale = (esc,) * 3; s.loc0 = Vector(loc); R = s.R; mp = mat(piel, 'piel'); mr = mat(ropa, tipo); s.mr = mr; k = ancho; s.k = k
        s.t = vacio((0, 0, 0), s.g)   # tronco: gira desde la cadera
        torno([(0, -.02), (.36 * k, -.02), (.43 * k, .10), (.42 * k, .35), (.40 * k, .60), (.37 * k, .78), (.27 * k, .92), (.15, 1.0), (.12, 1.03), (0, 1.03)], mr, s.t, (1, .74, 1))
        cil(.125, .22, (0, -.005, 1.03), mp, padre=s.t)
        if prenda in ('jersey', 'sudadera'): toro(.155, .042, (0, -.01, 1.005), mr, padre=s.t).scale = (1, .92, 1)
        if prenda == 'sudadera':
            c = toro(.21, .085, (0, .06, .99), mr, (-.35, 0, 0), s.t); c.scale = (1.08, 1.0, 1)
            for q in (-1, 1): tubo([(.07 * q, -.20, .95), (.075 * q, -.30, .82), (.07 * q, -.315, .68)], .012, mat(camisa), s.t)
        def frente(x, z, ex=.012):   # punto sobre el pecho
            pr = [(.43, .10), (.42, .35), (.40, .60), (.37, .78), (.27, .92), (.15, 1.0)]; r = pr[-1][0]
            for (r0, z0), (r1, z1) in zip(pr, pr[1:]):
                if z0 <= z <= z1: r = r0 + (r1 - r0) * (z - z0) / (z1 - z0)
            r *= k; return (x, -math.sqrt(max(0, r * r - x * x)) * .74 - ex, z)
        def parche(borde, m, ex):   # tejido pegado al pecho; borde(z) -> (x0, x1)
            v, f = [], []; n = 16; zs = [borde['z0'] + (borde['z1'] - borde['z0']) * i / n for i in range(n + 1)]
            for z in zs:
                x0, x1 = borde['f'](z)
                for i in range(9): v.append(frente(x0 + (x1 - x0) * i / 8, z, ex))
            for j in range(n):
                for i in range(8): a = j * 9 + i; f.append((a, a + 1, a + 10, a + 9))
            o = malla(v, f, m, s.t); q = o.modifiers.new('s', 'SOLIDIFY'); q.thickness = .02; q.offset = 0; return o
        if prenda in ('traje', 'rebeca', 'bata'):
            zb = .42 if prenda == 'traje' else .12
            parche(dict(z0=zb, z1=.985, f=lambda z: (-(.02 + .15 * (z - zb) / (.985 - zb)), .02 + .15 * (z - zb) / (.985 - zb))), mat(camisa, 'tela'), .010)
            for q in (-1, 1):
                tubo([frente(q * (.02 + .15 * u), zb + u * (.96 - zb), .022) for u in (0, .25, .5, .75, 1)], .030 if prenda != 'rebeca' else .024, mr, s.t); toro(.12, .03, (0, -.02, 1.0), mat(camisa, 'tela'), padre=s.t)
            if prenda == 'traje' and corbata: parche(dict(z0=.44, z1=.96, f=lambda z: (-.045 - .03 * sm(.9, .5, z), .045 + .03 * sm(.9, .5, z))), mat(corbata, 'tela'), .028); bola(.045, frente(0, .955, .04), mat(corbata, 'tela'), (1, .7, .9), s.t)
            if prenda != 'traje':
                for z in (.2, .4, .6): bola(.022, frente(.10 + .06 * z, z, .04), mat((230, 220, 200), 'brillo'), (1, .5, 1), s.t)
        # cabeza
        s.c = vacio((0, -.01, 1.10), s.t); s.h = h = vacio((0, 0, .40), s.c)
        ca = bola(R, (0, 0, 0), mp, (1.0, .97, 1.02), h, 64)
        for vv in ca.data.vertices:   # mejillas llenas y mentón
            z = vv.co.z / R
            if z < .15: q = 1 + .06 * math.exp(-((z + .35) / .3) ** 2); vv.co.x *= q; vv.co.y *= q
        for q in (-1, 1): bola(.095, (q * (R + .015), .03, -.03), mp, (.55, .8, 1.15), h); bola(.055, (q * (R + .045), .0, -.03), mat(tuple(int(c * .86) for c in piel), 'piel'), (.4, .7, 1.1), h)
        bola(.062 if not nino else .045, s._sup(0, -.075, .02), mat(tuple(min(255, int(c * f)) for c, f in zip(piel, (1.0, .92, .90))), 'piel'), (1.0, .9, .85), h)
        col = tuple(int(a * .72 + b * .28) for a, b in zip(piel, (228, 92, 84)))
        for q in (-1, 1): o = bola(.085, s._sup(q * .27, -.13, -.028), mat(col, 'piel'), (1.1, .5, .72), h); o.rotation_euler = (0, 0, q * .55)
        s.ojos, s.cejas, s.parp = [], [], []; neg = mat((22, 16, 15), 'brillo'); bl = mat((255, 255, 255), 'luz', 1.6); r0 = .062 if not nino else .072
        for q in (-1, 1):
            e = vacio((0, 0, 0), h); bola(r0, (0, 0, 0), neg, (.86, .45, 1.18), e); bola(.018, (.022, -.030, .030), bl, (1, .6, 1), e); bola(.009, (-.020, -.030, -.026), bl, (1, .6, 1), e); s.ojos.append((q, e))
            s.parp.append((q, tubo([(0, 0, 0)] * 3, .013, neg, h))); mc = mat(tuple(int(c * .8) for c in pelo) if not mayor else (205, 202, 196), 'pelo'); s.cejas.append((q, tubo([(0, 0, 0)] * 3, .020 if not nino else .014, mc, h)))
        s.boca = tubo([(0, 0, 0)] * 5, .013, mat((96, 34, 32)), h); s.ab = vacio((0, 0, 0), h); bola(.10, (0, 0, 0), mat((74, 18, 22), 'brillo'), (1, .32, 1), s.ab); bola(.062, (0, -.018, -.055), mat((214, 92, 92), 'piel'), (1.1, .4, .55), s.ab); bola(.07, (0, -.022, .066), mat((250, 248, 242), 'brillo'), (1.05, .25, .36), s.ab)
        if estilo: s.pelo = _pelo(estilo, mat(pelo, 'pelo'), h, R)
        if estilo == 'recogido': bola(.20, (0, .30, .47), mat(pelo, 'pelo'), (1, 1, .9), h)
        if estilo == 'mechon': bola(.13, (.06, -.30, .50), mat(pelo, 'pelo'), (1.7, 1, .6), h)
        if barba:
            v, f = [], []; N, P = 48, 24
            for j in range(P + 1):
                for i in range(N + 1):
                    a = -1.5 + 3.0 * i / N; z = -.98 + 1.02 * j / P; hz = math.sqrt(1 - z * z); lb = -.12 - .30 * math.exp(-(a / .42) ** 2) + .25 * sm(.9, 1.4, abs(a)); kk = 1 - sm(lb - .08, lb + .04, z); r = R * (.95 + kk * (.13 + .03 * noise.noise(Vector((a * 7, z * 9, 1))))); v.append((math.sin(a) * hz * r, -math.cos(a) * hz * r * .97, z * r * 1.02))
            for j in range(P):
                for i in range(N): a = j * (N + 1) + i; f.append((a, a + 1, a + N + 2, a + N + 1))
            malla(v, f, mat(barba, 'pelo'), h)
        if bigote:
            for q in (-1, 1): tubo([s._sup(0, -.155, .035), s._sup(q * .08, -.16, .04), s._sup(q * .16, -.20, .015)], .030, mat(bigote, 'pelo'), h)
        if gafas:
            mg = mat(gafas, 'brillo'); 
            for q in (-1, 1): p = s._sup(q * .175, .02, .06); o = toro(.118, .014, p, mg, (math.pi / 2, 0, q * .22), h); tubo([(p[0] + q * .115, p[1] + .03, p[2] + .02), (q * .50, -.12, .05), (q * .53, .04, .04)], .011, mg, h)
            tubo([s._sup(-.06, .03, .085), s._sup(0, .045, .085), s._sup(.06, .03, .085)], .013, mg, h)
        if pendientes:
            for q in (-1, 1): bola(.03, (q * (R + .05), -.02, -.16), mat(pendientes, 'metal'), padre=h)
        if mayor:   # arrugas suaves
            ar = mat(tuple(int(c * .80) for c in piel), 'piel')
            for q in (-1, 1): tubo([s._sup(q * .13, -.12, .004), s._sup(q * .19, -.18, .004), s._sup(q * .20, -.25, .002)], .007, ar, h)
            for z in (.27, .33): tubo([s._sup(-.14, z, .002), s._sup(0, z + .015, .002), s._sup(.14, z, .002)], .006, ar, h)
        # brazos y manos
        s.br = []; s.ma = []
        for q in (-1, 1):
            s.br.append(tubo([(0, 0, 0)] * 3, .098, mr, s.g)); bola(.118, (q * .315 * ancho, 0, .775), mr, padre=s.t); m = vacio((0, 0, 0), s.g); bola(.105, (0, 0, 0), mp, (.92, .75, 1.08), m); bola(.045, (-q * .085, -.03, .05), mp, (.8, .8, 1.5), m); toro(.088, .030, (0, 0, -.10), mr, padre=m); m.scale = (1.15,) * 3; s.ma.append(m)
        if piernas:
            for q in (-1, 1): s.__dict__.setdefault('pi', []).append(tubo([(q * .19, 0, .05), (q * .2, -.02, -.45), (q * .2, 0, -.95)], .135, mat(piernas, 'tela'), s.g)); s.__dict__.setdefault('za', []).append(bola(.15, (q * .2, -.08, -1.02), mat((40, 30, 28), 'brillo'), (.85, 1.35, .6), s.g))
        s.pose()
    def _sup(s, x, z, ex=0.0):
        """Punto sobre la cara, contando con las mejillas."""
        r = s.R; q = 1 + .06 * math.exp(-((z / r / 1.02 + .35) / .3) ** 2) * (z / r < .15); return (x, -math.sqrt(max(.0001, r * r - (x / q) ** 2 - (z / 1.02) ** 2)) * .97 * q - ex, z)
    def pose(s, lean=(0, 0, 0), cab=(0, 0, 0), mira=(0, 0), parpado=0.0, ceja=(0, 0), boca=.4, abre=0.0, mi=None, md=None, gmi=(0, 0, 0), gmd=(0, 0, 0), sube=0.0):
        """lean y cab: (cabeceo, giro, ladeo) en grados. ceja: (altura, enfado>0 / pena<0). boca: -1 triste .. 1 sonrisa. mi, md: manos izquierda y derecha EN PANTALLA."""
        R_ = lambda a: Euler((math.radians(a[0]), math.radians(a[2]), math.radians(a[1])), 'XYZ')
        s.g.location = s.loc0 + Vector((0, 0, sube)); s.t.rotation_euler = R_(lean); s.c.rotation_euler = R_(cab)
        for q, e in s.ojos: x, z = q * .175 + mira[0] * .035, .015 + mira[1] * .035; e.location = s._sup(x, z, -.002); e.rotation_euler = (0, 0, x * 1.9); e.scale = (1, 1, max(.02, 1 - parpado)); e.location = Vector(e.location) + Vector((0, .05, 0)) * (parpado > .85)
        for q, o in s.parp: z = .0 + mira[1] * .03; y = .004 if parpado > .85 else -.08; mueve(o, [s._sup(q * .175 + d, z + dz, y) for d, dz in ((-.062, .008), (0, -.022), (.062, .008))])
        for q, o in s.cejas: z = .165 + ceja[0] * .05; mueve(o, [s._sup(q * .175 + d * q, z + dz + ceja[1] * .045 * d / .08, .012) for d, dz in ((-.078, 0), (0, .022), (.082, -.004))])
        an = .115 + .025 * max(0, boca) - .03 * abre; cv = boca * .055
        if abre > .08: s.boca.scale = (0, 0, 0); s.ab.scale = (.72 + .28 * max(0, boca) - .22 * abre * (boca < .2), 1, .28 + .85 * abre); p = s._sup(0, -.235, -.004); s.ab.location = p; s.ab.rotation_euler = (.42, 0, 0)
        else: s.ab.scale = (.001,) * 3; s.boca.scale = (1, 1, 1); mueve(s.boca, [s._sup(u * an, -.225 + cv * (u * u * 1.6 - .6), .004) for u in (-1, -.5, 0, .5, 1)])
        bpy.context.view_layer.update(); inv = s.g.matrix_world.inverted() @ s.t.matrix_world
        for i, (q, h, g) in enumerate(((-1, mi, gmi), (1, md, gmd))):
            A = inv @ Vector((q * .325 * s.k, .0, .775)); B = Vector(h) if h is not None else Vector((q * .50 * s.k, -.12, .12)); D = B - A; L = D.length; ma = .80
            if L > ma: B = A + D * (ma / L); D = B - A; L = ma
            co = A + D * .5 + Vector((q * .75, .25, -.75)).normalized() * math.sqrt(max(0.0, (ma / 2 + .02) ** 2 - (L / 2) ** 2)); mueve(s.br[i], [A, co, B]); s.ma[i].location = B
            dr = (B - co); s.ma[i].rotation_euler = Euler([math.radians(x) for x in g]) if any(g) else dr.to_track_quat('Z', 'Y').to_euler()
    def en_mundo(s, p): return s.g.matrix_world @ Vector(p)


# ---------------------------------------------------------------- luces, cámara y render
def area(loc, hacia, col, pot, tam):
    l = bpy.data.lights.new('a', 'AREA'); l.energy = pot; l.color = col; l.size = tam; o = bpy.data.objects.new('a', l); bpy.context.scene.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector(hacia) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
def punto(loc, col, pot, r=.1): l = bpy.data.lights.new('p', 'POINT'); l.energy = pot; l.color = col; l.shadow_soft_size = r; o = bpy.data.objects.new('p', l); bpy.context.scene.collection.objects.link(o); o.location = loc; return o
def mundo(col, pot): w = bpy.data.worlds.new('w'); w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (*col, 1); b.inputs[1].default_value = pot; bpy.context.scene.world = w
def camara(loc, hacia, foco=60, f=2.8, nitido=None):
    c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); S = bpy.context.scene; S.collection.objects.link(o); S.camera = o; c.lens = foco; c.sensor_fit = 'VERTICAL'; c.sensor_height = 36; c.dof.use_dof = True; c.dof.aperture_fstop = f / 12; apunta(o, loc, hacia, nitido); return o
def apunta(o, loc, hacia, nitido=None): o.location = loc; o.rotation_euler = (Vector(hacia) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); o.data.dof.focus_distance = (Vector(nitido or hacia) - Vector(loc)).length
def prepara(rx, ry, spp, expo=0.0):
    S = bpy.context.scene; S.render.engine = 'CYCLES'; c = S.cycles; c.device = 'CPU'; c.samples = spp; c.use_adaptive_sampling = True; c.adaptive_threshold = .06; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.max_bounces = 4; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 4
    S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = rx, ry, 100; S.render.use_persistent_data = True; S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.view_settings.exposure = expo; S.render.image_settings.file_format = 'JPEG'; S.render.image_settings.quality = 95
def foto(ruta): S = bpy.context.scene; S.render.filepath = ruta; bpy.ops.render.render(write_still=True)
