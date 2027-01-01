"""Cola de YouTube Shorts: los mismos vídeos que TikTok, el mismo día y a la misma hora. Zapier sube 5 al día como máximo; lo que no cabe espera aquí.

Uso:
  python3 src/youtube.py anotar <manifest.json> <BASE_URL>  # apunta en estado.json (`youtube`) las piezas con hora
  python3 src/youtube.py pendientes                         # los `params` de Zapier de las que toca subir hoy, primero las que salen antes
  python3 src/youtube.py subido <id> <id_de_youtube>        # anota la que ya está en YouTube
  python3 src/youtube.py urls                               # vídeos que aún hacen falta (lo usa publicar_media.sh para no borrarlos)
"""
import os, sys, json, datetime as D
from zoneinfo import ZoneInfo
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); ESTADO = os.path.join(ROOT, 'estado.json'); MADRID = ZoneInfo('Europe/Madrid'); AL_DIA = 5


def main():
    o = sys.argv[1]; E = json.load(open(ESTADO)); C = E.setdefault('youtube', []); ahora = D.datetime.now(MADRID); fecha = lambda x: D.datetime.fromisoformat(x['cuando'])
    pend = sorted((x for x in C if not x.get('video_id')), key=fecha)
    if o == 'anotar':
        base = sys.argv[3].rstrip('/'); ya = {x['id'] for x in C}
        for p in json.load(open(sys.argv[2])):
            if p['id'] in ya or not p.get('cuando'): continue
            v = os.path.basename(p['video_tiktok']); C.append(dict(id=p['id'], cuando=p['cuando'], title=p['titulo_youtube'], description=p['texto_tiktok'], tags=p['tags_youtube'], video=f'{base}/{v}', thumbnail=f"{base}/{v.replace('_tt.mp4', '.jpg')}")); print('anotada', p['id'], p['cuando'])
    elif o == 'pendientes':
        for x in pend[:AL_DIA]:
            t = fecha(x)
            if t < ahora + D.timedelta(minutes=20): t = (ahora + D.timedelta(hours=2)).replace(second=0, microsecond=0)   # se ha pasado la hora: sale dentro de 2 h
            print(json.dumps(dict(id=x['id'], params=dict(title=x['title'], description=x['description'], tags=x['tags'], video=x['video'], thumbnail=x['thumbnail'], privacy_status='private', publish_at=t.isoformat(), made_for_kids=False, notify_subscribers=True, default_language='es', default_audio_language='es')), ensure_ascii=False))
        print(f'pendientes: {len(pend)}'); return
    elif o == 'subido':
        x = next(x for x in C if x['id'] == sys.argv[2]); x['video_id'] = sys.argv[3]
        for k in ('title', 'description', 'tags', 'video', 'thumbnail'): x.pop(k, None)
        print('subida', x['id'])
    elif o == 'urls':
        for x in pend: print(x['video']); print(x['thumbnail'])
        return
    json.dump(E, open(ESTADO, 'w'), ensure_ascii=False, indent=1)


if __name__ == '__main__': main()
