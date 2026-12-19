"""Banco inicial de ideas de «Te quiero, envíame dinero» (`tequiero`). Solo lo que pone docs/tequiero.md.
Mensajes de chat sin años; las historias de Inés y Álex nunca se relacionan entre sí. Añade a ideas.json las que falten."""
import json
from ideas_coleccion import P, IDEAS

L = 'tequiero'
HT = '#estafaromantica #thrillerpsicologico #librosrecomendados #booktokespaña #libros'
TAGS = ['te quiero envíame dinero', 'teo larrea', 'estafa romántica', 'thriller psicológico', 'crímenes de hoy', 'libros']
AVISO = 'Obra de ficción; el mecanismo de la estafa es real. Si tienes dudas, llama al 017 del INCIBE (gratuito y confidencial).'
COV = 'cubierta_t'
CHAT = lambda *m, **k: {'chat': dict(mensajes=[list(x) for x in m], **k)}
ALARMA = lambda n, t, x='': {'alarma': {'numero': n, 'titulo': t, 'texto': x}}
DATO = lambda c, t, f: {'dato_t': {'cifra': c, 'texto': t, 'fuente': f}}
LISTA = lambda items, titulo=None, ritmo=0.7: {'lista_t': {'items': items, 'titulo': titulo, 'ritmo': ritmo}}


def I(id_, slug, titulo, gancho, rojo, planos, portada, descripcion, musica=None):
    d = dict(id=id_, libro=L, slug=slug, titulo=titulo, gancho=gancho, rojo=rojo, planos=planos, portada=portada,
             descripcion=descripcion + '\n\n' + AVISO, hashtags=HT, tags_youtube=TAGS)
    if musica: d['musica'] = musica
    return d


PRIMER_CHAT = CHAT(('el', 'Hola, Marisa. ¿Llegaste bien al hotel?'), ('yo', 'Creo que se ha equivocado de número.'),
                   ('el', 'Vaya, perdona. Qué vergüenza. Que tengas muy buena noche.'))

IDEAS_T = [
    I('t01', 'numero_equivocado', 'Él se equivocó de número. Ella contestó por educación.', 'ÉL SE EQUIVOCÓ DE NÚMERO. ELLA CONTESTÓ POR EDUCACIÓN.', ['EDUCACIÓN.'],
      [P(PRIMER_CHAT, dur=5.2), P({'escribiendo': {}}, 'Y alguien, al otro lado del mundo, apuntó la hora.', pos=0.3, dur=4.0),
       P(COV, 'Una estafa del amor contada desde los dos lados de la pantalla.', pos=0.9)],
      PRIMER_CHAT,
      'Un mensaje que no era para ella. Una respuesta por cortesía. Una disculpa demasiado amable. Así empieza «Te quiero, envíame dinero», el primer thriller de la colección Crímenes de hoy.'),
    I('t02', 'contestarias', '¿Contestarías a un mensaje de un número equivocado?', '¿CONTESTARÍAS A UN NÚMERO EQUIVOCADO?', ['EQUIVOCADO?'],
      [P(PRIMER_CHAT, dur=5.2), P({'escribiendo': {}}, 'Inés contestó. Por educación.', pos=0.3, dur=3.4), P(COV, '¿Y tú? Te leo en comentarios.', pos=0.9)],
      PRIMER_CHAT,
      'Contestar por educación no es un error. Pero muchas estafas románticas empiezan exactamente así: con un mensaje «equivocado» y una disculpa encantadora. ¿Tú contestarías? 👇'),
    I('t03', 'nunca_viene', 'Señal de alarma: nunca hay una cita en persona', 'SIEMPRE ESTÁ A PUNTO DE VENIR', ['VENIR'],
      [P(CHAT(('yo', '¿Cuándo vienes por fin?'), ('el', 'Este mes imposible, cariño. Me han alargado el turno.'), ('yo', 'Otra vez…'),
              ('el', 'Te lo compensaré. Te lo prometo.')), dur=6.0),
       P(ALARMA(1, 'Nunca hay una cita en persona', 'Siempre surge un imprevisto justo antes de veros.'), dur=4.2), P(COV, dur=2.8)],
      ALARMA(1, 'Nunca hay una cita en persona'),
      'Señal de alarma n.º 1: la cita en persona nunca llega. Un turno que se alarga, un vuelo cancelado, un problema de última hora. «Daniel» siempre está a punto de venir. Si te suena, para y habla con alguien de confianza.'),
    I('t04', 'otra_app', 'Señal de alarma: te pide cambiar de app', '«AQUÍ SE CORTA MUCHO. ¿HABLAMOS POR OTRA APP?»', ['APP?»'],
      [P(CHAT(('el', 'Aquí se me corta mucho la conexión.'), ('el', '¿Hablamos por otra app? Es más privada.'), ('yo', 'Vale, como quieras.')), dur=5.0),
       P(ALARMA(2, 'Te pide cambiar de app', 'Y a menudo, que no se lo cuentes a nadie.'), dur=4.2), P(COV, dur=2.8)],
      ALARMA(2, 'Te pide cambiar de app'),
      'Señal de alarma n.º 2: te pide pasar la conversación a otra aplicación «más privada». Una conversación que se esconde es una conversación que nadie puede ver contigo.'),
    I('t05', 'inversion', 'Señal de alarma: aparece una inversión', 'CUANDO EL AMOR TRAE UNA INVERSIÓN', ['INVERSIÓN'],
      [P(CHAT(('el', 'Hoy he tenido un buen día con mis inversiones.'), ('yo', 'Yo de eso no entiendo nada.'),
              ('el', 'Si quieres, un día te enseño. Sin prisa.')), dur=5.0),
       P(ALARMA(3, 'Aparece una inversión', 'Si quien te quiere te habla de rentabilidades, desconfía.'), dur=4.2), P(COV, dur=2.8)],
      ALARMA(3, 'Aparece una inversión'),
      'Señal de alarma n.º 3: en mitad de la relación aparece una inversión. Primero solo se menciona; luego llega la prisa. No es asesoramiento financiero: es una señal para parar y consultar con tu banco.'),
    I('t06', 'no_se_lo_cuentes', 'Señal de alarma: prisa y secreto', '«NO SE LO CUENTES A NADIE»', ['NADIE»'],
      [P(CHAT(('el', 'No se lo cuentes a nadie todavía. Es nuestro.'), ('el', 'Y tiene que ser hoy, Inés.')), dur=4.2),
       P(ALARMA(4, 'Hay prisa o secreto', 'Lo urgente y lo secreto juntos son la señal más clara.'), dur=4.2),
       P(COV, 'Cuéntaselo a alguien. Siempre.', pos=0.9)],
      ALARMA(4, 'Hay prisa o secreto'),
      'Señal de alarma n.º 4: prisa y secreto a la vez. «No se lo cuentes a nadie» y «tiene que ser hoy» juntos son la combinación más peligrosa. Contárselo a alguien de confianza es la mejor protección.'),
    I('t07', 'oferta_de_trabajo', 'Llegó por un trabajo de atención al cliente', 'LLEGÓ POR UN TRABAJO DE ATENCIÓN AL CLIENTE', ['CLIENTE'],
      [P('pantallas', 'Le quitaron el pasaporte en una gasolinera.', pos=0.86, dur=4.0),
       P('pantallas', 'Ahora tiene una pantalla, un guion y un número de clienta. Si ella no paga, lo pagará él.', pos=0.84, dur=4.6),
       P(DATO('300.000', 'personas de 66 países trabajan en centros de estafa, muchas captadas con ofertas de empleo falsas', 'ONU, febrero de 2026'), dur=4.6),
       P(COV, dur=2.6)],
      'pantallas',
      'Álex llegó con una oferta de trabajo de atención al cliente. Según la ONU (febrero de 2026), al menos 300.000 personas de 66 países trabajan en centros de estafa, muchas captadas con ofertas de empleo falsas. «Te quiero, envíame dinero» cuenta también ese lado de la pantalla.', musica='ambiente'),
    I('t08', 'edad_mas_afectada', 'La edad más afectada por los ciberdelitos en España', '¿QUIÉN CAE MÁS EN LOS FRAUDES ONLINE?', ['FRAUDES'],
      [P(DATO('51 a 65', 'años: el grupo de edad más afectado por los ciberdelitos en España en 2025', 'Ministerio del Interior'), dur=4.6),
       P(DATO('383.285', 'víctimas de fraudes informáticos en España en 2025', 'Ministerio del Interior'), dur=4.4),
       P(COV, 'Inés tiene 53 años. Y no es ingenua.', pos=0.9)],
      DATO('51 a 65', 'años: el grupo de edad más afectado', 'Ministerio del Interior'),
      'Según el Ministerio del Interior, en 2025 hubo en España 488.426 ciberdelitos; casi nueve de cada diez fueron fraudes informáticos, con 383.285 víctimas. El grupo más afectado: de 51 a 65 años. Le puede pasar a cualquiera. ¿Te lo esperabas? 👇'),
    I('t09', 'si_sospechas', 'Si sospechas de una estafa romántica, haz esto hoy', 'SI SOSPECHAS, HAZ ESTO HOY', ['HOY'],
      [P(LISTA(['Deja de pagar', 'Llama a tu banco', 'No borres nada', 'Denuncia', 'Llama al 017 del INCIBE'], 'Si sospechas', 0.6), dur=5.0),
       P('ayuda', dur=4.6), P(COV, dur=2.6)],
      LISTA(['Deja de pagar', 'Llama a tu banco', 'No borres nada', 'Denuncia'], 'Si sospechas'),
      'Si sospechas: deja de pagar, llama a tu banco, no borres nada y denuncia. La línea 017 del INCIBE es gratuita y confidencial, de 8:00 a 23:00 todos los días, también por WhatsApp (900 116 117) y Telegram (@INCIBE017); orienta, aunque no recoge denuncias. Guárdalo y compártelo.', musica='piano'),
    I('t10', 'cebo_engorde_matanza', 'Cebo. Engorde. Matanza.', 'CEBO. ENGORDE. MATANZA.', ['MATANZA.'],
      [P(LISTA(['Cebo', 'Engorde', 'Matanza'], 'Las tres partes del libro', 0.8), 'Son los nombres que usan los propios estafadores.', pos=0.85, dur=5.0),
       P({'escribiendo': {}}, 'En 2024 INTERPOL pidió dejar de llamarlo «matanza del cerdo»: estigmatiza a las víctimas.', pos=0.3, dur=4.6),
       P(COV, dur=2.6)],
      LISTA(['Cebo', 'Engorde', 'Matanza'], 'Las tres partes del libro'),
      '«Te quiero, envíame dinero» tiene tres partes: Cebo, Engorde y Matanza, los nombres que usan los propios estafadores. INTERPOL pidió en 2024 dejar de usar la expresión «matanza del cerdo» porque estigmatiza a las víctimas. Nosotros hablamos de víctimas, no de cerdos.'),
    I('t11', 'le_puede_pasar', 'Por qué una estafa romántica le puede pasar a cualquiera', 'LE PUEDE PASAR A CUALQUIERA', ['CUALQUIERA'],
      [P(LISTA(['Soledad: por fin alguien te escucha', 'Reciprocidad: te trata bien y quieres corresponder',
                'Coste hundido: ya has dado tanto que parar duele'], 'Tres razones, ninguna es ser tonta', 0.9), dur=5.6),
       P(COV, 'Le puede pasar a cualquiera. Y se puede reconocer.', pos=0.9)],
      LISTA(['Soledad', 'Reciprocidad', 'Coste hundido'], 'Le puede pasar a cualquiera'),
      'No hace falta ser ingenua. La soledad, la reciprocidad (quieres devolver tanta amabilidad) y el coste hundido (ya has dado tanto que parar duele) le pasan a cualquiera. Por eso es tan importante reconocer las señales.', musica='piano'),
    I('t12', 'siempre_un_imprevisto', 'Siempre a punto de venir. Siempre con un imprevisto.', '«MAÑANA COJO EL VUELO. POR FIN.»', ['FIN.»'],
      [P(CHAT(('el', 'Mañana cojo el vuelo. Por fin.'), ('yo', '¡No me lo creo!'), ('el', 'Inés… ha pasado algo en la aduana.')), dur=5.2),
       P({'escribiendo': {}}, 'Siempre a punto de venir. Siempre con un imprevisto.', pos=0.3, dur=3.8), P(COV, dur=2.6)],
      CHAT(('el', 'Mañana cojo el vuelo. Por fin.'), ('yo', '¡No me lo creo!')),
      '«Daniel» es amable, atento… y siempre está a punto de venir. Hasta que surge un imprevisto. «Te quiero, envíame dinero», de Teo Larrea: una estafa del amor contada desde los dos lados de la pantalla.'),
]


def main():
    ideas = json.load(open(IDEAS)); ya = {i['id'] for i in ideas}
    nuevas = [i for i in IDEAS_T if i['id'] not in ya]
    for i in nuevas: assert len(i['titulo']) <= 90, i['id']
    ideas += nuevas
    json.dump(ideas, open(IDEAS, 'w'), ensure_ascii=False, indent=1)
    print('añadidas', len(nuevas), 'total', len(ideas))


if __name__ == '__main__':
    main()
