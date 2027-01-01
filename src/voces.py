"""Voces de los muñecos, en castellano. Cada frase se guarda en assets/voces/ y solo se sintetiza la primera vez.

audio(quien, texto) -> (muestras mono a 48 kHz, segundos). `quien` es "<escena>.<voz>", como en personajes.QUIEN.
Modelos (los baja scripts/voces.sh, solo si hay frases nuevas): Supertonic 3 (licencia MIT) y Piper davefx (voz CC0). Ninguno pide atribución.
  python3 src/voces.py faltan            # cuántas frases de ideas.json y retos.py no tienen voz todavía
  python3 src/voces.py generar [ids…]    # las crea (todas las de ideas sin usar y retos, o solo las de esas ideas)
"""
import os, sys, glob, json, re, hashlib, subprocess
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); DIR = os.path.join(ROOT, 'assets', 'voces'); SR = 48000
MODELOS = os.environ.get('VOCES_MODELOS', '/tmp/teolarrea/voces')
M = 'highpass=f=75,equalizer=f=170:t=q:w=1:g=1.5,equalizer=f=3000:t=q:w=1:g=1.5,deesser=i=0.25,acompressor=threshold=0.1:ratio=2.6'
F = 'highpass=f=110,equalizer=f=3200:t=q:w=1:g=1,deesser=i=0.3,acompressor=threshold=0.1:ratio=2.4'
ROBOT = 'highpass=f=180,lowpass=f=5200,aecho=0.8:0.6:12|23:0.45|0.3,tremolo=f=38:d=0.28,acompressor=threshold=0.08:ratio=4'
LIBRO = M + ',aecho=0.85:0.5:45|90:0.18|0.1'; MOVIL = 'highpass=f=300,lowpass=f=3600,acompressor=threshold=0.08:ratio=4'
# (motor, locutor, velocidad, tono, filtro)
H1, H2, M1, M2 = ('super', 5), ('davefx', 0), ('super', 0), ('super', 1)
REPARTO = {
    'walter.walter': (*H2, .90, .90, M), 'ines.movil': (*H1, 1.0, 1.0, MOVIL), 'ines.ella': (*M1, .98, .98, F),
    'pareja.a': (*H1, 1.05, 1.05, M), 'pareja.b': (*M2, 1.05, 1.02, F), 'autobus.sara': (*M2, 1.05, 1.06, F),
    'cena.el': ('super', 6, 1.02, 1.03, M), 'cena.ella': (*M1, 1.02, 1.0, F), 'cama.el': (*H2, 1.0, 1.06, M),
    'lector.ella': (*M1, 1.05, 1.09, F), 'lector.libro': (*H2, .92, .84, LIBRO),
    'familia.tomas': ('super', 6, 1.02, .97, M), 'familia.luis': (*H1, 1.02, 1.0, M), 'familia.pilar': (*M2, .94, .88, F),
    'forastero.julian': (*H1, 1.0, .95, M), 'forastero.ines': (*M2, 1.05, 1.18, F),
    'oraculo.oraculo': (*H1, .95, .84, ROBOT), 'oraculo.elias': (*H2, 1.02, 1.08, M), 'oraculo.marta': (*M1, 1.02, 1.03, F),
    'carro.primero': (*H2, .96, .88, LIBRO), 'carro.camara': (*M2, 1.0, .94, F), 'carro.julian': (*H1, 1.0, .95, M), 'carro.oraculo': (*H1, .95, .84, ROBOT)}
DECIR = [(r'«|»', ''), (r'…', '...'), (r'\bWalter\b', 'Uólter'), (r'\bSara\b', 'Sara')]
_c = {}


def _clave(quien, texto): return hashlib.md5(json.dumps([quien, texto, REPARTO[quien]], ensure_ascii=False).encode()).hexdigest()[:14]
def ruta(quien, texto): return os.path.join(DIR, _clave(quien, texto) + '.ogg')


def _motor(n):
    if n not in _c:
        import sherpa_onnx as so
        p = (glob.glob(MODELOS + ('/*supertonic*/' if n == 'super' else '/*davefx*/')) or [None])[0]
        if not p: raise RuntimeError('faltan los modelos de voz: ejecuta bash scripts/voces.sh')
        if n == 'super':
            mc = so.OfflineTtsModelConfig(supertonic=so.OfflineTtsSupertonicModelConfig(duration_predictor=p + 'duration_predictor.int8.onnx', text_encoder=p + 'text_encoder.int8.onnx', vector_estimator=p + 'vector_estimator.int8.onnx',
                                          vocoder=p + 'vocoder.int8.onnx', tts_json=p + 'tts.json', unicode_indexer=p + 'unicode_indexer.bin', voice_style=p + 'voice.bin'), num_threads=2)
        else: mc = so.OfflineTtsModelConfig(vits=so.OfflineTtsVitsModelConfig(model=glob.glob(p + '*.onnx')[0], tokens=p + 'tokens.txt', data_dir=p + 'espeak-ng-data'), num_threads=2)
        _c[n] = so.OfflineTts(so.OfflineTtsConfig(model=mc))
    return _c[n]


def cruda(quien, texto):
    import sherpa_onnx as so
    motor, sid, vel, tono, _ = REPARTO[quien]
    for a, b in DECIR: texto = re.sub(a, b, texto)
    if motor == 'super': g = so.GenerationConfig(); g.sid = sid; g.speed = vel / tono; g.num_steps = 16; g.extra = {'lang': 'es'}; a = _motor('super').generate(texto, g)
    else:   # Piper, con los fonemas de espeak-ng
        import phonemizer, espeakng_loader
        from phonemizer.backend.espeak.wrapper import EspeakWrapper as E
        E.set_library(espeakng_loader.get_library_path()); E.set_data_path(espeakng_loader.get_data_path())
        ph = phonemizer.phonemize(texto, 'es', preserve_punctuation=True, with_stress=True).strip()
        g = so.GenerationConfig(); g.sid = 0; g.speed = vel / tono; g.phoneme_codepoints = [[ord(c) for c in ph]]; a = _motor('davefx').generate(texto, g)
    x = np.array(a.samples, np.float32); k = np.flatnonzero(np.abs(x) > .012 * max(.05, np.abs(x).max()))
    return (x[max(0, k[0] - a.sample_rate // 40):k[-1] + a.sample_rate // 12] if len(k) else x), a.sample_rate


def guardar(quien, texto, x, sr):
    _, _, _, tono, fx = REPARTO[quien]; os.makedirs(DIR, exist_ok=True)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(sr), '-ac', '1', '-i', '-', '-af', f'asetrate={int(sr * tono)},aresample={SR},{fx},loudnorm=I=-17:TP=-2:LRA=7,aresample={SR}', '-c:a', 'libopus', '-b:a', '56k', ruta(quien, texto)],
                   input=x.astype(np.float32).tobytes(), check=True)


def audio(quien, texto):
    f = ruta(quien, texto)
    if not os.path.exists(f): guardar(quien, texto, *cruda(quien, texto))
    d = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-'], stdout=subprocess.PIPE, check=True).stdout
    x = np.frombuffer(d, np.float32); return x, len(x) / SR


def frases(ids=None):
    import retos
    I = json.load(open(os.path.join(ROOT, 'ideas.json'))); U = set(json.load(open(os.path.join(ROOT, 'estado.json')))['usadas']); out = []
    for i in I:
        if (i['id'] in ids) if ids else (i['id'] not in U):
            for p in i['planos']:
                q = p['fondo'].get('situacion') if isinstance(p['fondo'], dict) else None
                if q: out += [(f'{q["escena"]}.{v}', t) for v, t in q.get('dice', [])]
            if i.get('reto'): out.append((retos.VOZ[i.get('libro', 'nadie')], i['reto']))
    if not ids:
        for l, R in retos.RETOS.items(): out += [(retos.VOZ[l], t) for t in R]
    for l in retos.VOZ: out += [(retos.VOZ[l], t) for t in retos.CIERRES]
    return list(dict.fromkeys(out))


if __name__ == '__main__':
    L = [f for f in frases(sys.argv[2:] or None) if not os.path.exists(ruta(*f))]
    if sys.argv[1:2] == ['generar']:
        for f in L: audio(*f); print('voz', *f, flush=True)
    else: print('frases sin voz:', len(L))
