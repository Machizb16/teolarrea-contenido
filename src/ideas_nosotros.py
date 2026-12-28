"""Banco inicial de ideas de «Expediente Nosotros» (`nosotros`). Solo lo que pone docs/nosotros.md.
Lenguaje inclusivo, tuteo de España, sin tópicos ni tono policial, sin spoilers ni fechas.
Tres de cada cuatro ideas valen por sí solas (el libro sale solo en el cierre); el resto habla del libro.
Cada descripción lleva UNA sola llamada a la acción de la ficha. Añade a ideas.json las que falten."""
import json
from ideas_coleccion import P, IDEAS

L = 'nosotros'
HT = '#preguntasparaparejas #ideasparaparejas #planesenpareja'
TAGS = ['expediente nosotros', 'preguntas para parejas', 'ideas para parejas', 'planes en pareja', 'regalos para parejas', 'libro para parejas']
CTA_ENVIA = 'Envíaselo a quien tiene que contestar contigo.'
CTA_NOCHE = 'Guárdalo para esta noche.'
CTA_CUAL = '¿Cuál le harías primero? Te leo.'
CTA_ETIQ = 'Etiqueta a la persona con la que lo rellenarías.'

PREG = lambda t, n=None: {'pregunta': {'texto': t, 'numero': n} if n else {'texto': t}}
NOTA = lambda *l, firma=None: {'nota': {'lineas': list(l), 'firma': firma} if firma else {'lineas': list(l)}}
LISTA = lambda items, titulo=None, ritmo=0.8: {'lista_n': {'items': items, 'titulo': titulo, 'ritmo': ritmo}}
DOS = lambda a, b, ta='TÚ', tb='YO': {'dos': {'a': a, 'b': b, 'ta': ta, 'tb': tb}}
FOTOS = lambda a, b, e=('atardecer', 'tazas'): {'polaroids': {'pies': [a, b], 'escenas': list(e)}}
COV = 'cubierta_n'


def I(id_, slug, titulo, gancho, rojo, planos, portada, descripcion, cta, musica=None):
    d = dict(id=id_, libro=L, slug=slug, titulo=titulo, gancho=gancho, rojo=rojo, planos=planos, portada=portada,
             descripcion=descripcion + '\n\n' + cta, hashtags=HT, tags_youtube=TAGS)
    if musica: d['musica'] = musica
    return d


IDEAS_X = [
    # ---- útiles o divertidas por sí solas
    I('x01', 'lo_primero', '¿Qué fue lo primero que te gustó de mí?', '¿QUÉ FUE LO PRIMERO QUE TE GUSTÓ DE MÍ?', ['GUSTÓ'],
      [P(PREG('¿Qué fue lo primero que te gustó de mí?'), dur=4.6),
       P(DOS('Cómo me mirabas.', 'Tu risa. Sin dudar.'), 'Cada uno contesta por separado.', pos=0.87, dur=4.6),
       P(NOTA('No vale decir «todo».', '«Todo» es hacer trampa.'), dur=4.6)],
      PREG('¿Qué fue lo primero que te gustó de mí?'),
      'Una pregunta para esta noche: ¿qué fue lo primero que te gustó de la otra persona? Contestad por separado y luego leedlo en voz alta. Y no vale decir «todo»: «todo» es hacer trampa.', CTA_ENVIA),
    I('x02', 'te_callaste', '¿Qué te moriste por decirme aquella noche y te callaste?', '¿QUÉ TE MORISTE POR DECIRME Y TE CALLASTE?', ['CALLASTE?'],
      [P(PREG('¿Qué te moriste por decirme aquella noche y te callaste?'), dur=5.2),
       P('sobre_n', 'Hay respuestas que merecen quedarse escritas a mano.', pos=0.82, dur=4.2)],
      PREG('¿Qué te moriste por decirme aquella noche y te callaste?'),
      'Aquella noche, uno de los dos se guardó algo. Hoy es buen momento para preguntarlo. Y si la respuesta merece la pena, que se quede escrita a mano.', CTA_ENVIA),
    I('x03', 'aqui_me_quedo', '¿En qué momento pensaste: «aquí me quedo»?', '¿EN QUÉ MOMENTO PENSASTE: «AQUÍ ME QUEDO»?', ['QUEDO»?'],
      [P(PREG('¿En qué momento pensaste: «aquí me quedo»?'), dur=4.6),
       P(FOTOS('Aquí ya me gustabas.', 'Y aquí, más.'), 'Seguro que tenéis una foto de ese día.', pos=0.14, dur=4.2)],
      PREG('¿En qué momento pensaste: «aquí me quedo»?'),
      'Hay un día concreto en que cada uno pensó «aquí me quedo». ¿Coincide con el de la otra persona? Preguntadlo y comparad.', CTA_NOCHE),
    I('x04', 'al_oido', 'Si esta noche fuera nuestra primera cita, ¿qué me dirías al oído?', 'SI ESTA NOCHE FUERA NUESTRA PRIMERA CITA…', ['CITA…'],
      [P('manta', '…¿qué me dirías al oído?', pos=0.2, dur=4.0),
       P(NOTA('Contigo, hasta los lunes', 'tienen su gracia.'), dur=4.8)],
      'manta',
      'Manta, algo rico de picar y una sola pregunta: si esta noche fuera vuestra primera cita, ¿qué le dirías al oído?', CTA_ETIQ, musica='piano'),
    I('x05', 'conquistarme', 'Si tuvieras que conquistarme otra vez, ¿por dónde empezarías?', 'SI TUVIERAS QUE CONQUISTARME OTRA VEZ…', ['OTRA', 'VEZ…'],
      [P(PREG('Si tuvieras que conquistarme otra vez, ¿por dónde empezarías?'), dur=5.4),
       P(DOS('Por un café.', 'Por hacerte reír.'), dur=4.4)],
      PREG('Si tuvieras que conquistarme otra vez, ¿por dónde empezarías?'),
      'Pregunta para dos: si tuvieras que conquistar otra vez a tu pareja, ¿por dónde empezarías? Lo bonito es comparar las respuestas.', CTA_ENVIA),
    I('x06', 'cinco_preguntas', '5 preguntas para hacerle a tu pareja esta noche', '5 PREGUNTAS PARA HACERLE A TU PAREJA ESTA NOCHE', ['NOCHE'],
      [P(LISTA(['¿Qué fue lo primero que te gustó de mí?', '¿Qué te callaste aquella noche?', '¿Cuándo pensaste «aquí me quedo»?',
                '¿Qué me dirías al oído?', '¿Cómo me conquistarías otra vez?'], 'Para esta noche', 0.9), dur=6.6)],
      LISTA(['¿Qué fue lo primero que te gustó de mí?', '¿Cuándo pensaste «aquí me quedo»?'], 'Para esta noche'),
      'Cinco preguntas para hacerle a tu pareja esta noche:\n1. ¿Qué fue lo primero que te gustó de mí?\n2. ¿Qué te moriste por decirme aquella noche y te callaste?\n3. ¿En qué momento pensaste «aquí me quedo»?\n4. Si esta noche fuera nuestra primera cita, ¿qué me dirías al oído?\n5. Si tuvieras que conquistarme otra vez, ¿por dónde empezarías?', CTA_CUAL),
    I('x07', 'gestos', 'Pequeños gestos que dicen «te quiero» sin decirlo', 'GESTOS QUE DICEN «TE QUIERO» SIN DECIRLO', ['«TE', 'QUIERO»'],
      [P(LISTA(['Un mensaje a medianoche', 'Guardarle el último trozo', 'Preguntar «¿has llegado bien?»', 'Compartir la manta sin quejarse'], 'Sin decirlo'), dur=5.6),
       P('manta', dur=3.4)],
      LISTA(['Un mensaje a medianoche', 'Guardarle el último trozo'], 'Sin decirlo'),
      'Pequeños gestos que dicen «te quiero» sin decirlo: un mensaje a medianoche, guardarle el último trozo, preguntar «¿has llegado bien?», compartir la manta sin quejarse. ¿Cuál falta en la lista?', CTA_ETIQ),
    I('x08', 'ya_sois_nosotros', 'Señales de que ya sois un «nosotros»', 'SEÑALES DE QUE YA SOIS UN «NOSOTROS»', ['«NOSOTROS»'],
      [P('cepillos', 'Dos cepillos de dientes en el mismo vaso.', pos=0.86, dur=3.8),
       P(LISTA(['Compartís manta y contraseñas', 'Una mirada basta para entenderos', 'Sus manías ya os hacen gracia'], 'Ya sois un «nosotros»'), dur=5.0)],
      'cepillos',
      'Señales de que ya sois un «nosotros»: dos cepillos en el mismo vaso, manta y contraseñas compartidas, esa mirada que no necesita explicación. ¿Cuántas cumplís?', CTA_ENVIA),
    I('x09', 'manias', 'Manías del otro que acabas echando de menos', 'MANÍAS QUE ACABAS ECHANDO DE MENOS', ['MENOS'],
      [P(DOS('Que cante en la ducha.', 'Que deje una luz encendida.', 'SU MANÍA', 'LA OTRA'), dur=4.6),
       P(NOTA('Manías que ya son', 'parte del encanto.'), dur=4.4)],
      DOS('Que cante en la ducha.', 'Que deje una luz encendida.', 'SU MANÍA', 'LA OTRA'),
      'Al principio te sorprendían. Ahora, si un día faltan, se nota. ¿Qué manía de tu pareja acabarías echando de menos?', CTA_ENVIA),
    I('x10', 'primera_foto', '¿Os acordáis de vuestra primera foto?', '¿OS ACORDÁIS DE VUESTRA PRIMERA FOTO?', ['FOTO?'],
      [P(FOTOS('Nuestra primera foto.', 'Y su historia.', ('cielo', 'atardecer')), dur=4.2),
       P(NOTA('Ni idea de lo que llevabas puesto:', 'te miraba a los ojos.'), dur=5.0)],
      FOTOS('Nuestra primera foto.', 'Y su historia.', ('cielo', 'atardecer')),
      'Buscad vuestra primera foto y que cada uno cuente su versión: dónde estabais, qué sonaba, qué pensabais. Seguro que no coinciden del todo.', CTA_NOCHE),
    I('x11', 'planes_casa', 'Planes sencillos para dos, sin salir de casa', 'PLANES PARA DOS SIN SALIR DE CASA', ['CASA'],
      [P(LISTA(['Cena en el suelo, con manta', 'Cada uno cuenta cómo os conocisteis', 'Una carta para leer en voz alta', 'Elegir la canción de vuestra historia'], 'Esta noche, en casa'), dur=6.0),
       P('manta', dur=3.2)],
      LISTA(['Cena en el suelo, con manta', 'Una carta para leer en voz alta'], 'Esta noche, en casa'),
      'Planes para dos sin salir de casa: cenar en el suelo con manta, contar cada uno su versión de cómo os conocisteis, escribiros una carta y leerla en voz alta o elegir la canción de vuestra historia.', CTA_NOCHE),
    I('x12', 'mensajes', 'Mensajes para mandarle a tu pareja ahora mismo', 'MENSAJES PARA MANDARLE A TU PAREJA AHORA MISMO', ['AHORA', 'MISMO'],
      [P(NOTA('De todas las casualidades,', 'tú eres mi favorita.'), dur=4.8),
       P(NOTA('Me gustabas entonces.', 'Me gustas más hoy.'), dur=4.4)],
      NOTA('De todas las casualidades,', 'tú eres mi favorita.'),
      'Dos mensajes para mandarle a tu pareja ahora mismo, sin motivo:\n«De todas las casualidades, tú eres mi favorita.»\n«Me gustabas entonces. Me gustas más hoy.»', CTA_ENVIA, musica='piano'),
    I('x13', 'regalos_hechos_a_mano', 'Ideas de regalo que no se compran hechas', 'REGALOS QUE NO SE COMPRAN HECHOS', ['HECHOS'],
      [P(LISTA(['Una carta escrita a mano', 'Una foto impresa con su historia detrás', 'Una lista de cosas que te gustan de esa persona',
                'Un libro que se rellena entre dos'], 'Regalos de verdad'), dur=6.0),
       P('sobre_n', dur=3.2)],
      LISTA(['Una carta escrita a mano', 'Una foto impresa con su historia'], 'Regalos de verdad'),
      'Regalos que no se compran hechos: una carta escrita a mano, una foto impresa con su historia detrás, una lista de cosas que te gustan de esa persona… o un libro que se rellena entre dos.', CTA_ETIQ),
    I('x14', 'enamorarse_otra_vez', 'Preguntas para volver a enamorarse de la misma persona', 'PREGUNTAS PARA VOLVER A ENAMORARSE DE LA MISMA PERSONA', ['MISMA'],
      [P(PREG('¿En qué momento pensaste: «aquí me quedo»?', 1), dur=4.4),
       P(PREG('Si tuvieras que conquistarme otra vez, ¿por dónde empezarías?', 2), dur=5.2)],
      PREG('¿En qué momento pensaste: «aquí me quedo»?', 1),
      'Preguntas para volver a enamorarse de la misma persona. Hacedlas sin prisa, muy cerca y, a ser posible, con algo rico de picar.', CTA_CUAL),
    # ---- hablan del libro
    I('x15', 'no_se_lee', 'Este libro no se lee: se escribe', 'ESTE LIBRO NO SE LEE: SE ESCRIBE', ['ESCRIBE'],
      [P('carpeta', 'Tiene el aspecto de una vieja carpeta de archivo.', pos=0.86, dur=3.8),
       P(DOS('Lo que me gustó de ti.', 'La canción que sonaba.'), 'Cada uno escribe su parte.', pos=0.87, dur=4.4),
       P(COV, 'Se escribe, se pega, se dibuja y se firma entre dos.', pos=0.93)],
      'carpeta',
      '«Expediente Nosotros» no se lee: se escribe. Preguntas, fotos, cartas y propuestas para hacer entre dos, para que dos personas recuerden cómo empezó lo suyo.', CTA_ETIQ),
    I('x16', 'lo_que_guarda', 'Parece una vieja carpeta de archivo. Lo que guarda es vuestro.', 'PARECE UNA CARPETA DE ARCHIVO. LO QUE GUARDA ES VUESTRO.', ['VUESTRO.'],
      [P('carpeta', dur=3.4),
       P(FOTOS('Solo para nosotros.', 'Lo que sonaba.', ('tazas', 'cielo')), dur=4.4),
       P(COV, 'Lo primero que os gustó. Las manías. Las cartas pendientes.', pos=0.93)],
      'carpeta',
      'Parece una vieja carpeta de archivo, pero lo que guarda dentro es vuestro: lo primero que os gustó del otro, la foto que nadie más debería ver, la canción que sonaba, las manías que ya son parte del encanto.', CTA_ENVIA),
    I('x17', 'voz_alta', 'Cada uno escribe su parte. Luego se lee en voz alta.', 'CADA UNO ESCRIBE SU PARTE. LUEGO SE LEE EN VOZ ALTA.', ['VOZ', 'ALTA.'],
      [P(DOS('Aquí ya me gustabas.', 'Y aquí, más.'), dur=4.4),
       P(NOTA('Y ahí es donde', 'ocurre lo bueno.'), dur=4.2),
       P(COV, 'Hay páginas para reírse y páginas para bajar la voz.', pos=0.93)],
      DOS('Aquí ya me gustabas.', 'Y aquí, más.'),
      'En «Expediente Nosotros» cada uno escribe su parte por separado. Luego se lee en voz alta. Y ahí es donde ocurre lo bueno.', CTA_NOCHE),
    I('x18', 'un_recuerdo', 'Al terminar, ya no es un libro: es un recuerdo', 'AL TERMINAR, YA NO ES UN LIBRO', ['LIBRO'],
      [P('sobre_n', 'Es un recuerdo que solo existe en vuestra casa.', pos=0.82, dur=4.2),
       P('carpeta', 'Una noche larga o semanas, sin prisa. Y volver a él cada año.', pos=0.86, dur=4.4),
       P(COV, 'Para parejas que acaban de empezar y para las que llevan media vida.', pos=0.93)],
      'sobre_n',
      'Se puede completar en una noche larga o saborear durante semanas. Al terminar, ya no es un libro: es un recuerdo que solo existe en vuestra casa, y al que se puede volver cada año.', CTA_ETIQ),
]


if __name__ == '__main__':
    d = json.load(open(IDEAS)); ya = {i['id'] for i in d}
    nuevas = [i for i in IDEAS_X if i['id'] not in ya]
    d += nuevas; json.dump(d, open(IDEAS, 'w'), ensure_ascii=False, indent=1)
    print('añadidas', len(nuevas))
