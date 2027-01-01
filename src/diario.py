"""Generador diario de piezas para TikTok y YouTube Shorts.

Uso:
  python3 src/diario.py --n 2            # elige al azar 2 libros distintos y genera una idea sin usar de cada uno
  python3 src/diario.py --ids n21 n22    # genera ideas concretas
  python3 src/diario.py --marcar n21 n22 # marca ideas como publicadas en borrador (actualiza estado.json)
Salida: $TRABAJO/salida/<fecha>/ con los .mp4, las portadas .jpg y manifest.json
"""
import os, sys, json, argparse, datetime, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'src'))
os.environ.setdefault('TRABAJO', '/tmp/teolarrea')
IDEAS = os.path.join(ROOT, 'ideas.json')
ESTADO = os.path.join(ROOT, 'estado.json')

CTA = '📖 «Nadie se va del todo», thriller y ciencia ficción de Teo Larrea. Tapa blanda y Kindle en Amazon. 🔗 Enlace en la bio.'
AVISO = 'Obra de ficción inspirada en los relatos y leyendas sobre el Área 51.'
LIBROS = ['nadie', 'abras', 'mires', 'creas', 'elijas', 'leas', 'hiper', 'cuenta', 'tequiero', 'nosotros']
CTA_COL = {
    'abras': '📖 «No abras este libro», de Teo Larrea. Novela interactiva de la colección Libros prohibidos.',
    'mires': '📖 «No mires este libro», de Teo Larrea. Novela interactiva de la colección Libros prohibidos.',
    'creas': '📖 «No creas este libro», de Teo Larrea. Novela interactiva de la colección Libros prohibidos.',
    'elijas': '📖 «No elijas este libro», de Teo Larrea. Novela interactiva de la colección Libros prohibidos.',
    'leas': '📖 «No leas este libro», de Teo Larrea. Novela interactiva de la colección Libros prohibidos.',
    'cuenta': '📖 «Haz la cuenta», de Teo Larrea. El método práctico para resolver los problemas de tu vida con números sencillos.',
    'tequiero': '📖 «Te quiero, envíame dinero», de Teo Larrea. Thriller psicológico de la colección Crímenes de hoy.',
    'nosotros': '📖 «Expediente Nosotros», libro-juego para parejas: se escribe, se pega, se dibuja y se firma entre dos.',
    'hiper': '📖 «Cómo sobrevivir emocionalmente a la era de la hiperconexión», de Teo Larrea. Claves prácticas para proteger tu mente, tu atención y tus vínculos.',
}
CTA_FIN = 'Disponible en Amazon, en Kindle y en tapa blanda. Gratis con Kindle Unlimited. 🔗 Enlace en la bio.'
CTA_FIN_LIBRO = {'hiper': 'Disponible en Amazon, en Kindle y en tapa blanda. 🔗 Enlace en la bio.'}
TAGS_COL = ['libros', 'novela interactiva', 'booktok', 'teo larrea', 'libros prohibidos', 'thriller psicologico']
# Hashtags fijos (decisión del autor): solo estos 5 en TikTok y YouTube Shorts, según el tipo de libro.
HASHTAGS = {'hiper': '#desconexiondigital #saludmental #bienestaremocional #mindfulness #libros',
            'cuenta': '#finanzaspersonales #ahorro #librosrecomendados #booktokespaña #libros',
            'tequiero': '#estafaromantica #thrillerpsicologico #librosrecomendados #booktokespaña #libros',
            'nosotros': '#preguntasparaparejas #ideasparaparejas #planesenpareja'}   # su ficha pide 2 o 3, no 5
HASHTAGS_FICCION = '#booktok #booktokespaña #librosrecomendados #thrillerpsicologico #libros'


def hashtags(idea): return HASHTAGS.get(libro_de(idea), HASHTAGS_FICCION)


def texto_tiktok(texto, libro):
    """TikTok: sin «Enlace en la bio» mientras la cuenta teo.larrea no tenga enlace (pide 1.000 seguidores)."""
    return texto.replace('🔗 Enlace en la bio.', '🔎 Búscalo por su título.' if libro == 'nosotros' else '🔎 Busca «Teo Larrea» en Amazon.')


def libro_de(idea): return idea.get('libro', 'nadie')


def cargar_estado():
    if os.path.exists(ESTADO):
        return json.load(open(ESTADO))
    return {'usadas': [], 'historial': []}


def fondo(spec, dur):
    import series as S, coleccion as C, hiper, leas, cuenta, tequiero, nosotros
    if C.es_fondo(spec):
        return C.fondo(spec)
    if isinstance(spec, str):
        return getattr(S, spec)()
    if 'situacion' in spec:   # solo si faltan las tomas del libro: la escena sin bocadillos
        import personajes as PJ, numpy as np
        q = spec['situacion']; c = PJ.Clip(q['escena'], q.get('cam', 'a')); return lambda u, t: c.crudo(t).astype(np.float32) / 255
    if 'clock' in spec:
        h, m = spec['clock']; return S.clock_at(h, m, spec.get('segundos'))
    if 'notebook' in spec:
        return S.notebook(spec['notebook'], dur)
    if 'sketch' in spec:
        z = spec.get('zoom', [1.0, 1.12]); c = spec.get('centro', [[0.5, 0.5], [0.5, 0.5]])
        luz = spec.get('luz', [[0.4, 0.45], [0.6, 0.45]])
        return S.sketch(spec['sketch'], spec.get('rot', 0.0), luz, z[0], z[1], tuple(c[0]), tuple(c[1]))
    raise ValueError(spec)


def portada(idea, num, path):
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont
    import series as S, trailer2 as T
    W, H = T.W, T.H
    fn = fondo(idea['portada'], 3)
    a = np.clip(fn(0.7, 3.3) * T.VIG * 1.05, 0, 1)
    arr = (a * 255).astype(np.float32)
    yy = np.linspace(0, 1, H)[:, None, None]
    arr *= (1 - 0.55 * np.exp(-((yy - 0.3) / 0.16) ** 2))
    img = Image.fromarray(arr.clip(0, 255).astype(np.uint8)); d = ImageDraw.Draw(img)
    def ct(y, t, f, fill):
        w = d.textlength(t, font=f); x = (W - w) / 2
        for dx, dy in [(0, 6), (4, 6), (-4, 6), (0, 10)]: d.text((x + dx, y + dy), t, font=f, fill=(0, 0, 0))
        d.text((x, y), t, font=f, fill=fill)
    size = 132; lines = S.wrap(idea['gancho'], T.BEBAS, size, 900)
    while len(lines) > 4:
        size -= 10; lines = S.wrap(idea['gancho'], T.BEBAS, size, 900)
    f = ImageFont.truetype(T.BEBAS, size); y = 430 - len(lines) * size * 0.5
    red = set(idea.get('rojo', []))
    for l in lines:
        hot = any(w.strip('.,:;¿?¡!«»').upper() in red for w in l.split())
        ct(y, l, f, (236, 92, 92) if hot and len(l.split()) <= 2 else (246, 247, 249)); y += size * 1.02
    ct(150, 'NADIE SE VA DEL TODO', ImageFont.truetype(T.BEBAS, 46), (205, 212, 220))
    fb = ImageFont.truetype(T.BEBAS, 76); t = 'ENLACE EN LA BIO'
    w = d.textlength(t, font=fb); x0 = (W - w) / 2 - 50; yb = 1350
    d.rounded_rectangle((x0, yb, x0 + w + 100, yb + 110), radius=18, fill=(200, 38, 43))
    d.text((x0 + 50, yb + 15), t, font=fb, fill=(255, 255, 255))
    ct(yb + 135, 'Tapa blanda y Kindle en Amazon', ImageFont.truetype(T.PAGI, 42), (222, 226, 230))
    img.convert('RGB').save(path, quality=90)


def variantes(idea, evitar=()):
    """Música y formato de cada pieza: al azar, pero distintos entre las piezas del mismo día."""
    import random, series as S, musica as Mu
    r = random.Random(idea['id'] + datetime.date.today().isoformat())
    libro = libro_de(idea)
    musicas = [m for m in Mu.POR_LIBRO[libro] if m not in [e['musica'] for e in evitar]] or Mu.POR_LIBRO[libro]
    est = {k: r.choice(v) for k, v in S.ESTILOS.items()}
    if any(e['gancho'] == est['gancho'] for e in evitar):
        est['gancho'] = r.choice([g for g in S.ESTILOS['gancho'] if g not in [e['gancho'] for e in evitar]])
    est['musica'] = idea.get('musica') or r.choice(musicas)
    import retos
    est['reto'] = retos.reto(idea, cargar_estado())
    return est


def generar_una(idea, libro, est, num, out):
    """Genera el vídeo y la portada de una idea y devuelve su ficha para el manifest."""
    import series as S, coleccion as C, cuenta as CU, hiper as HP, tequiero as TQ, nosotros as NS, tomas as TM
    video = os.path.join(out, f'{idea["id"]}_{idea["slug"]}.mp4'); cov = os.path.join(out, f'{idea["id"]}_{idea["slug"]}.jpg')
    if TM.hay(libro):   # estilo realista: montaje profesional (src/pro.py)
        import pro
        pro.producir(idea, libro, est, num, fondo, video); pro.portada(idea, libro, cov); est['tomas'] = libro
    else:               # sin tomas de Blender: fondos dibujados
        spec = dict(slug=idea['slug'], hook=idea['gancho'], red=tuple(r.strip('.,:;¿?¡!«»').upper() for r in idea.get('rojo', [])),
                    pos=[p.get('pos') for p in idea['planos']],
                    shots=[((lambda s=p['fondo'], d=p.get('dur', 3.7): fondo(s, d)), p.get('dur', 3.7), p.get('texto'))
                           for p in idea['planos']], estilo=est, musica=est['musica'])
        if libro != 'nadie': spec['hook_font'] = (C.ANTON, 104)
        if libro == 'hiper': spec['cierre'] = HP.asegurar_cierres(); spec['cinta'] = HP.TERRA
        elif libro == 'cuenta': spec['cierre'] = CU.asegurar_cierres(); spec['cinta'] = CU.AZUL
        elif libro == 'tequiero': spec['cierre'] = TQ.asegurar_cierres(); spec['cinta'] = TQ.ROJO
        elif libro == 'nosotros':   # colores cálidos, sin fondos negros: franjas crema y letra de máquina
            spec['cinta'] = NS.ROJO; spec['hook_font'] = (NS.COURB, 88); spec['cierre'] = NS.asegurar_cierres()
            est['claro'] = [NS.CREMA, NS.TINTA, NS.ROJO]
            if est['texto'] == 'anton': est['texto'] = 'maquina'
        elif libro != 'nadie': spec['cierre'] = C.asegurar_cierres(libro)
        S.render_video(num, spec); S.assemble(num, spec)
        shutil.copy(os.path.join(S.OUT, f'TikTok_{num:02d}_{idea["slug"]}.mp4'), video)
        if libro == 'nadie': portada(idea, num, cov)
        else: {'hiper': HP, 'cuenta': CU, 'tequiero': TQ, 'nosotros': NS}.get(libro, C).portada(idea, cov)
    desc = ('🎯 ' if est['reto'].startswith('Reto') else '🎯 RETO: ') + f'{est["reto"]}\n\n{idea["descripcion"]}' if est.get('reto') else idea['descripcion']
    if libro == 'nadie':
        texto = f'{desc}\n\n{CTA}\n{AVISO}\n\n{hashtags(idea)}'
        tags = idea.get('tags_youtube', ['thriller', 'novela', 'area 51', 'booktok', 'libros'])
    else:
        fin = NS.cta_fin() if libro == 'nosotros' else CTA_FIN_LIBRO.get(libro, CTA_FIN)
        texto = f'{desc}\n\n{CTA_COL[libro]}\n{fin}\n\n{hashtags(idea)}'
        tags = idea.get('tags_youtube', TAGS_COL)
    print('generada', idea['id'], est, flush=True)
    return dict(id=idea['id'], libro=libro, slug=idea['slug'], musica=est['musica'], formato=est, video=video, portada=cov,
                titulo_tiktok=idea['titulo'][:90], titulo_youtube=(idea['titulo'][:88] + ' #shorts'), texto=texto, texto_tiktok=texto_tiktok(texto, libro), tags_youtube=tags)


def generar(ideas_sel, todas):
    import tomas as TM
    hoy = datetime.date.today().isoformat()
    out = os.path.join(os.environ['TRABAJO'], 'salida', hoy); os.makedirs(out, exist_ok=True)
    orden = [i['id'] for i in todas]; usados = []; tareas = []
    for idea in ideas_sel:
        est = variantes(idea, usados[-2:]); usados.append(est)   # con más de 3 piezas solo se evita repetir con las dos anteriores
        tareas.append((idea, libro_de(idea), est, orden.index(idea['id']) + 1, out))
    n = min(len(tareas), max(1, (os.cpu_count() or 1) // 2))
    if n > 1 and all(TM.hay(t[1]) for t in tareas):   # las piezas del día, a la vez
        from concurrent.futures import ProcessPoolExecutor
        with ProcessPoolExecutor(n) as ex: man = list(ex.map(generar_una, *zip(*tareas)))
    else: man = [generar_una(*t) for t in tareas]
    json.dump(man, open(os.path.join(out, 'manifest.json'), 'w'), ensure_ascii=False, indent=1)
    print('MANIFEST', os.path.join(out, 'manifest.json'))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--n', type=int, default=0); ap.add_argument('--ids', nargs='*'); ap.add_argument('--marcar', nargs='*')
    a = ap.parse_args()
    ideas = json.load(open(IDEAS)); est = cargar_estado()
    if a.marcar:
        for i in a.marcar:
            if i not in est['usadas']: est['usadas'].append(i)
            import retos
            est.setdefault('retos', []).append(retos.reto(next(x for x in ideas if x['id'] == i), est))
        est['historial'].append({'fecha': datetime.date.today().isoformat(), 'ids': a.marcar})
        json.dump(est, open(ESTADO, 'w'), ensure_ascii=False, indent=1)
        resumen(ideas, est); return
    if a.ids:
        sel = [i for i in ideas if i['id'] in a.ids]
    else:
        sel = elegir(ideas, est, a.n)
    if not sel:
        print('NO QUEDAN IDEAS: amplía ideas.json'); sys.exit(2)
    generar(sel, ideas)
    resumen(ideas, est)


def libres_por_libro(ideas, est):
    return {l: [i for i in ideas if libro_de(i) == l and i['id'] not in est['usadas']] for l in LIBROS}


def con_personajes(idea): return any(isinstance(p['fondo'], dict) and 'situacion' in p['fondo'] for p in idea['planos'])


def elegir(ideas, est, n):
    """n piezas de libros distintos elegidos al azar (si no hay bastantes libros con ideas, repite). Dentro de cada libro van primero las ideas con personajes."""
    import random
    lib = libres_por_libro(ideas, est)
    lib = {l: [i for i in v if con_personajes(i)] for l, v in lib.items()} if any(con_personajes(i) for v in lib.values() for i in v) else lib   # siempre con muñecos
    con = [l for l in LIBROS if lib[l]]
    random.shuffle(con)
    sel = []
    while len(sel) < n and any(lib[l] for l in con):
        for l in con:
            if lib[l] and len(sel) < n:
                con_p = [i for i in lib[l] if con_personajes(i)]; i = random.choice(con_p or lib[l]); lib[l].remove(i); sel.append(i)
    return sel


def resumen(ideas, est):
    lib = libres_por_libro(ideas, est)
    for l in LIBROS:
        m = sum(map(con_personajes, lib[l])); aviso = '  <- AMPLIAR (paso 7)' if m < 2 else ''
        print(f'ideas con muñecos sin usar [{l}]: {m}{aviso}')


if __name__ == '__main__':
    main()
