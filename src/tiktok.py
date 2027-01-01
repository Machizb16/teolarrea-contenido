"""Prepara las piezas del día para TikTok: portada y hora de publicación.

Uso:
  python3 src/tiktok.py huecos                         # cuántos vídeos hacen falta hoy (0, 1 o 2), según lo que cabe en la cola
  python3 src/tiktok.py preparar <manifest.json>      # crea <id>_<slug>_tt.mp4 y asigna `metodo`, día y hora a cada pieza
  python3 src/tiktok.py confirmar <manifest.json> id… # anota en estado.json las que Buffer ya ha aceptado

Cola: el plan gratuito de Buffer admite 10 publicaciones programadas por canal. Las que no caben salen con `metodo` "draft" y sin hora.
Portada: Buffer usa como portada el primer fotograma. Los dos primeros (0,07 s) se cambian por el del segundo 3.
Horas: 2 al día, en franjas distintas, con 4 h o más entre las dos; la pareja de franjas cambia cada día y una hora
exacta no se repite en 200 días (ni queda a menos de 15 min de las de los 3 días de alrededor).
"""
import os, sys, json, random, datetime as D, subprocess
from zoneinfo import ZoneInfo
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); ESTADO = os.path.join(ROOT, 'estado.json')
MADRID = ZoneInfo('Europe/Madrid'); POR_DIA = 2; SEGUNDO_PORTADA = 3.0; MAX_COLA = 10
FRANJAS = {'mañana': (8 * 60, 10 * 60 + 30), 'mediodía': (12 * 60 + 30, 14 * 60 + 45), 'tarde': (16 * 60, 18 * 60 + 30), 'noche': (19 * 60 + 15, 21 * 60 + 15), 'última': (21 * 60 + 30, 23 * 60)}


def minutos(t): return t.hour * 60 + t.minute
def franja(m): return next((f for f, (a, b) in FRANJAS.items() if a <= m <= b), None)


def huecos(ocupadas, n, ahora=None):
    """Los próximos n huecos libres, a partir de mañana, completando primero los días con menos de 2."""
    ahora = ahora or D.datetime.now(MADRID); oc = sorted(ocupadas); out = []; dia = ahora.date() + D.timedelta(1)
    while len(out) < n:
        hoy = [t for t in oc if t.date() == dia]
        while len(hoy) < POR_DIA and len(out) < n:
            r = random.Random(f'{dia}-{len(hoy)}-{len(oc)}'); ayer = {franja(minutos(t)) for t in oc if t.date() == dia - D.timedelta(1)}; op = []
            for f, (a, b) in FRANJAS.items():
                if hoy and {f, franja(minutos(hoy[0]))} == ayer: continue
                for m in range(a, b + 1):
                    if hoy and (f == franja(minutos(hoy[0])) or abs(m - minutos(hoy[0])) < 240): continue
                    if any(minutos(t) == m and abs((t.date() - dia).days) < 200 for t in oc): continue
                    if any(abs(minutos(t) - m) < 15 and abs((t.date() - dia).days) <= 3 for t in oc): continue
                    op.append((f, m))
            f = r.choice(sorted({f for f, _ in op})); m = r.choice([m for g, m in op if g == f])
            t = D.datetime.combine(dia, D.time(m // 60, m % 60), MADRID); oc.append(t); hoy.append(t); out.append(t)
        dia += D.timedelta(1)
    return sorted(out)


def portada(src, dst):
    png = dst + '.png'; q = ['ffmpeg', '-y', '-loglevel', 'error']
    subprocess.run(q + ['-ss', str(SEGUNDO_PORTADA), '-i', src, '-frames:v', '1', png], check=True)
    subprocess.run(q + ['-i', src, '-i', png, '-filter_complex', "[0:v][1:v]overlay=0:0:enable='lt(n,2)':format=yuv420,format=yuv420p[v]", '-map', '[v]', '-map', '0:a', '-c:a', 'copy',
                        '-c:v', 'libx264', '-profile:v', 'high', '-crf', '17', '-preset', 'fast', '-g', '60', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709',
                        '-movflags', '+faststart', dst], check=True); os.remove(png)


def main():
    if sys.argv[1] == 'huecos':
        n = sum(D.datetime.fromisoformat(x['cuando']) > D.datetime.now(MADRID) for x in json.load(open(ESTADO)).get('tiktok', [])); print(max(0, min(POR_DIA, MAX_COLA - n))); return
    orden, man = sys.argv[1:3]; P = json.load(open(man)); E = json.load(open(ESTADO)); prog = E.setdefault('tiktok', [])
    if orden == 'preparar':
        oc = [D.datetime.fromisoformat(x['cuando']).astimezone(MADRID) for x in prog]; libres = max(0, MAX_COLA - sum(t > D.datetime.now(MADRID) for t in oc)); k = min(len(P), libres)
        for p, t in zip(P, huecos(oc, k) + [None] * (len(P) - k)):
            dst = p['video'][:-4] + '_tt.mp4'; portada(p['video'], dst); p['video_tiktok'] = dst; p['metodo'] = 'schedule' if t else 'draft'; p['cuando'] = t.isoformat() if t else None; print(p['id'], os.path.basename(dst), p['metodo'], p['cuando'], flush=True)
        json.dump(P, open(man, 'w'), ensure_ascii=False, indent=1)
    elif orden == 'confirmar':
        ya = {x['id'] for x in prog}; prog += [{'id': p['id'], 'cuando': p['cuando']} for p in P if p['id'] in sys.argv[3:] and p['id'] not in ya and p['cuando']]
        json.dump(E, open(ESTADO, 'w'), ensure_ascii=False, indent=1); print('programadas en total:', len(prog))


if __name__ == '__main__': main()
