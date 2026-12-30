"""Ideas con personajes: gancho, situación con diálogo, reacción y libro (ver personajes.py). Añade a ideas.json las que falten:  python3 src/ideas_situaciones.py"""
import json, os
import personajes as PJ
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIC = 'Las historias y los personajes son ficción.'
T017 = 'Obra de ficción; el mecanismo de la estafa es real. Si tienes dudas, llama al 017 del INCIBE (gratuito y confidencial).'
CUE = 'Personaje ficticio y cifras ilustrativas del libro. No es asesoramiento financiero.'


def _s(esc, cam, dice, dur): return {'fondo': {'situacion': {'escena': esc, 'cam': cam, 'dice': [list(d) for d in dice]}}, 'dur': dur, 'texto': None}
def _p(fondo, dur, texto=None, pos=None): return {'fondo': fondo, 'dur': dur, 'texto': texto, **({'pos': pos} if pos is not None else {})}


def I(id, slug, esc, gancho, rojo, titulo, a, b, resto, desc, da=4.4, db=4.4):
    return dict(id=id, slug=slug, titulo=titulo, gancho=gancho, rojo=rojo.split(), planos=[_s(esc, 'a', a, da), _s(esc, 'b', b, db)] + resto, portada=resto[0]['fondo'], descripcion=desc)


L = [
    # Te quiero, envíame dinero (Inés siempre de espaldas: la ficha pide «sin caras»)
    I('t13', 'mensaje_equivocado', 'ines', '«PERDÓN. CREO QUE ME HE EQUIVOCADO DE NÚMERO»', 'NÚMERO»', 'Un mensaje que no era para ella',
      [('movil', '¿Marisa? ¿Eres tú?')], [('ella', 'No soy Marisa. Espero que la encuentre.'), ('movil', 'Qué amable. Gracias.')],
      [_p({'alarma': {'numero': 1, 'titulo': 'El mensaje «equivocado»', 'texto': 'Así puede empezar: un error muy educado y una respuesta por cortesía.'}}, 4.4), _p('cubierta_t', 2.8)],
      'Inés contesta por educación. Es lo que haríamos casi todos. Un mensaje «equivocado» de alguien muy amable puede ser el primer paso de una estafa romántica.\n\n' + T017),
    I('t14', 'que_has_cenado', 'ines', 'ALGUIEN LE PREGUNTA CADA NOCHE QUÉ HA CENADO', 'CENADO', 'Alguien le pregunta cada noche qué ha cenado',
      [('movil', '¿Qué has cenado hoy?')], [('ella', 'Una tortilla. ¿Y tú?'), ('movil', 'Nada. Pensaba en ti.')],
      [_p({'alarma': {'numero': 2, 'titulo': 'La confianza lenta', 'texto': 'Primero llega el cariño. La petición, mucho después.'}}, 4.2), _p('cubierta_t', 2.8)],
      'Hacía tiempo que nadie le preguntaba algo así. La confianza lenta es parte del mecanismo, y por eso le puede pasar a cualquiera.\n\n' + T017),
    I('t15', 'y_si_voy_yo', 'ines', '«¿Y SI VOY YO A VERTE?»', 'VERTE?»', 'La pregunta que «Daniel» nunca contesta',
      [('ella', 'Compro el billete hoy mismo.')], [('movil', 'Esta semana es imposible, cariño.'), ('ella', 'Eso dijiste la otra.')],
      [_p('ayuda', 4.6), _p('cubierta_t', 2.8)],
      'Señal de alarma: nunca hay una cita en persona. Siempre surge un imprevisto. Si te suena, para, no pagues nada y habla con alguien de confianza.\n\n' + T017),
    # Nadie se va del todo
    I('n61', 'los_faros', 'walter', 'EL COCHE DE ENFRENTE HA ENCENDIDO LOS FAROS', 'FAROS', 'El coche de enfrente ha encendido los faros',
      [('walter', 'Otra noche más.')], [('walter', 'Que miren. Yo sigo escribiendo.')],
      [_p('headlights', 3.8, 'Hay un coche gris frente a su casa desde 1971.')],
      'Walter Hayes tiene 87 años y escribe a lápiz lo que juró callar. Enfrente, un coche gris. Desde 1971.', 4.2, 4.0),
    I('n62', 'ya_he_callado', 'walter', 'FIRMÓ QUE NUNCA LO CONTARÍA', 'NUNCA', 'Firmó en 1963 que nunca lo contaría',
      [('walter', 'Firmé en 1963.')], [('walter', 'Ya he callado bastante.')],
      [_p({'notebook': ['Groom Lake,', 'de 1963 a 1979.', 'Yo estuve allí.']}, 4.0, 'Lo escribe a lápiz. Y a escondidas.')],
      'En 1963, Walter Hayes firmó un acuerdo de confidencialidad. A los 87 años ha decidido romperlo, a lápiz y a escondidas.', 4.0, 4.0),
    # No abras este libro
    I('a26', 'cierrame_ahora', 'lector', 'HAY LIBROS QUE PREFIEREN QUE NO LOS ABRAS', 'NO', 'Hay libros que prefieren que no los abras',
      [('libro', 'Ciérrame. Ahora.')], [('ella', '¿Y si no quiero?'), ('libro', 'No eres el primero.')],
      [_p({'cubierta': 'abras'}, 3.6, 'Si sigues leyendo, ya has desobedecido.')],
      'La primera página te ordena que cierres el libro. ¿Tú qué harías? 👇\n\n' + FIC),
    I('a27', 'este_libro_contesta', 'lector', 'CUANDO EL LIBRO TE CONTESTA', 'CONTESTA', 'Cuando el libro te contesta',
      [('ella', 'Seguro que ya ni te acuerdas de mí.')], [('libro', 'Tengo memoria. Y buena letra.'), ('ella', 'Ah. Estupendo.')],
      [_p({'cubierta': 'abras'}, 3.6, 'Tus decisiones vuelven unas páginas después.')],
      'Es una novela interactiva: tú decides, y el libro te devuelve esas decisiones más adelante. No te ve ni te oye, pero tiene memoria. Y buena letra.\n\n' + FIC),
    # No mires este libro (nunca se señala nada de la foto de 1996)
    I('m26', 'que_nadie_se_mueva', 'familia', 'TIENE DIEZ SEGUNDOS PARA LLEGAR A SU SITIO', 'DIEZ', 'Diez segundos para llegar a su sitio en la foto',
      [('tomas', '¡Nadie se mueve hasta que yo llegue!')], [('tomas', '¿Ha salido bien?'), ('luis', 'Como todos los años.')],
      [_p('camara', 3.6, 'La cámara lo cuenta todo. «Yo no recuerdo. Yo fijo.»', .25)],
      'Todas las Nochebuenas, a las nueve, Tomás ponía el disparador y corría a su sitio. Esta historia la cuenta la cámara.\n\n' + FIC, 4.8),
    I('m27', 'el_que_llega_tarde', 'familia', 'EN TODA FAMILIA HAY ALGUIEN QUE CORRE HACIA LA FOTO', 'CORRE', '¿Quién corre hacia la foto en tu familia?',
      [('tomas', '¡Ya llego, ya llego!')], [('luis', '¿La repetimos?'), ('tomas', 'Sí. Dentro de un año.')],
      [_p({'foto': {'anio': 1993}}, 3.8, '¿Quién es en la tuya?', .86)],
      'Mismo salón, mismo encuadre, diez segundos de disparador. ¿Quién es el que corre en tu familia? Etiquétalo 👇\n\n' + FIC),
    # No creas este libro (no se cuenta cómo salió el timo)
    I('c26', 'que_laboratorio', 'forastero', '«ESTA AGUA CURA». ¿TE LO CREES?', 'CURA».', '«Esta agua cura.» ¿Te lo crees?',
      [('julian', 'Lo dice un laboratorio, señorita.')], [('ines', '¿Qué laboratorio?')],
      [_p({'rayas': 7}, 4.2, 'Este hombre te va a mentir siete veces. Encuéntralas.', .35)],
      'Verano de 1978. Un forastero de traje gris, una fuente y una niña de 12 años que no se cree nada. El agua no cura; la bata y el sello solo lo parecen.\n\n' + FIC),
    I('c27', 'solo_por_hoy', 'forastero', 'LA PREGUNTA QUE NINGÚN TIMADOR QUIERE OÍR', 'TIMADOR', 'La pregunta que ningún timador quiere oír',
      [('julian', 'Es solo por hoy, señorita.')], [('ines', '¿Y si lo pienso hasta mañana?')],
      [_p({'rayas': 1}, 4.0, 'La prisa también es un truco.', .35)],
      '«Solo hoy.» «Quedan pocas.» La prisa y la escasez son técnicas de persuasión de las de toda la vida. Pedir tiempo para pensarlo no cuesta nada.\n\n' + FIC),
    # No elijas este libro
    I('e16', 'marta_no_pregunta', 'oraculo', 'ELIGE. LA MÁQUINA YA LO SABÍA.', 'SABÍA.', 'Elige. La máquina ya lo sabía.',
      [('elias', 'La B. No, espera. ¡La A!')], [('oraculo', 'Yo no adivino. Calculo.'), ('marta', 'Yo no le pregunto a las máquinas.')],
      [_p({'marcador': {'yo': 0, 'oraculo': 1}}, 3.8, '¿Y tú? ¿Jugarías contra ella?', .8)],
      'Verano de 1989, Salón Neptuno. Una máquina que calcula lo que vas a elegir y una chica que no piensa preguntarle nada. ¿Tú jugarías? 👇\n\n' + FIC),
    I('e17', 'fresa_o_limon', 'oraculo', '¿FRESA O LIMÓN? NO LO PIENSES.', 'NO', '¿Fresa o limón? No lo pienses.',
      [('oraculo', 'Ya sé lo que vas a elegir.')], [('oraculo', 'Elige igualmente.'), ('marta', 'Conmigo no cuentes.')],
      [_p({'puertas': {'etiquetas': ['FRESA', 'LIMÓN']}}, 4.2, 'Di la primera que se te ha ocurrido.', .88)],
      'Al principio la gente le preguntaba tonterías: cara o cruz, fresa o limón. ¿Cuál has dicho tú? 👇\n\n' + FIC),
    # No leas este libro (nada de R. ni de la carta)
    I('l13', 'cuatro_libros_discuten', 'carro', 'CUATRO LIBROS DISCUTEN CUANDO NO HAY NADIE', 'DISCUTEN', 'Cuatro libros discuten cuando no hay nadie',
      [('primero', 'Yo lo recuerdo todo.'), ('camara', 'Yo no recuerdo. Yo fijo.')], [('oraculo', 'Yo no adivino. Calculo.'), ('julian', 'Y yo esta noche mentiré una vez.')],
      [_p({'cubierta': 'leas'}, 3.6, 'Nadie es una sola historia.')],
      'Un tahúr, una cámara, un timador y una máquina. Cuatro libros en un carro y, por primera vez, hablan juntos. ¿A cuál creerías?\n\n' + FIC, 5.0, 5.0),
    I('l14', 'gastados_o_leidos', 'carro', '¿QUIÉN TIRARÍA UN LIBRO QUE HABLA?', 'TIRARÍA', '¿Quién tiraría un libro que habla?',
      [('julian', '¿Al expurgo? ¿Nosotros?')], [('camara', 'Estamos gastados.'), ('julian', 'Estamos leídos. Es distinto.')],
      [_p({'cubierta': 'leas'}, 3.6, 'Nochevieja. La biblioteca cierra para siempre.')],
      'Esquinas dobladas, subrayados a lápiz, un aro de café. ¿Gastado o leído? Cuéntame cuál es el libro más leído de tu casa 👇\n\n' + FIC),
    # Haz la cuenta (no se dice qué decide Sara)
    I('k13', 'otra_vez_este_autobus', 'autobus', '¿CUÁNTO DE TU VIDA PASAS AQUÍ?', 'VIDA', '¿Cuánto de tu vida pasas en el autobús?',
      [('sara', 'Otra vez este autobús…')], [('sara', '¡Espera! Voy a hacer la cuenta.')],
      [_p({'cifra': {'cifra': '147 h', 'texto': 'al año en el autobús de la facultad', 'nota': 'Casi cuatro semanas laborales.'}}, 4.4), _p('cubierta_k', 2.8)],
      'Sara, 21 años, Sevilla, calcula que pasa unas 147 horas al año en el autobús de la facultad. ¿Y tú? Haz la cuenta y cuéntamelo 👇\n\n' + CUE, 4.0, 3.8),
    I('k14', 'todo_el_mundo_opina', 'autobus', '¿MÁSTER DE 9.000 € O TRABAJAR YA?', '9.000 €', '¿Máster de 9.000 € o trabajar ya?',
      [('sara', 'Todo el mundo opina.')], [('sara', '¿Y nadie tiene un lápiz?')],
      [_p({'lista_k': {'items': ['¿Es cara?', '¿Es difícil de deshacer?', '¿Se repite?'], 'titulo': '¿Merece una cuenta?', 'ritmo': .7}}, 4.6), _p('cubierta_k', 2.8)],
      'Antes de decidir a ojo, tres preguntas: ¿es cara?, ¿es difícil de deshacer?, ¿se repite? ¿Tú qué harías en el lugar de Sara? 👇\n\n' + CUE, 4.0, 3.8),
    # Cómo sobrevivir (sin culpar a nadie)
    I('h21', 'me_estas_escuchando', 'cena', '¿ME ESTÁS ESCUCHANDO?', 'ESCUCHANDO?', '¿Me estás escuchando?',
      [('ella', '¿Sabes qué me han dicho hoy?'), ('el', 'Mmm. Sí, sí.')], [('ella', 'Que nos mudamos a la Luna.'), ('el', 'Genial, cariño.')],
      [_p({'dato': {'cifra': '46 %', 'texto': 'dijo que su pareja le ignoraba por mirar el móvil.', 'fuente': 'Universidad de Baylor, 2016'}}, 4.6), _p('cubierta_h', 2.8)],
      'Imagina esta cena. Ignorar a alguien por mirar el móvil tiene nombre: phubbing. Nos pasa a casi todos sin darnos cuenta, y se puede cambiar. ¿A quién se lo mandarías?', 5.0, 4.8),
    I('h22', 'cena_para_dos', 'cena', 'CENA PARA DOS. MÓVIL PARA UNO.', 'UNO.', 'Cena para dos. Móvil para uno.',
      [('ella', '¿Está rico?'), ('el', 'Un segundo…')], [('ella', 'Menudo segundo más largo.')],
      [_p({'dato': {'cifra': '1 móvil', 'texto': 'a la vista sobre la mesa redujo la sensación de cercanía.', 'fuente': 'Przybylski y Weinstein, Universidad de Essex'}}, 4.6), _p('cubierta_h', 2.8)],
      'Imagina una cena con los dos móviles en otra habitación. Solo una. ¿Lo probáis hoy? 👇', 4.6, 4.0),
    I('h23', 'cinco_minutos_y_me_duermo', 'cama', '«CINCO MINUTOS Y ME DUERMO»', 'CINCO', '«Cinco minutos y me duermo»',
      [('el', 'El último vídeo. De verdad.')], [('el', '¿Cómo que ha pasado hora y media?')],
      [_p({'lista': {'items': ['Un libro en la mesilla', 'El cargador, en la cocina'], 'titulo': 'Cambia el entorno'}}, 4.4), _p('cubierta_h', 2.8)],
      'Pongamos el caso: cinco minutos de vídeos que se convierten en hora y media. No es falta de voluntad. El libro propone cambiar el entorno en vez de culparse.'),
    I('h24', 'manana_lo_dejo', 'cama', 'NO TE FALTA VOLUNTAD', 'NO', 'No te falta voluntad: te sobra el móvil en la mesilla',
      [('el', 'Mañana lo dejo.')], [('el', 'Eso mismo dije ayer.')],
      [_p({'lista': {'items': ['Móvil fuera del dormitorio', 'Un despertador de los de siempre', 'La lista de mañana, en papel'], 'titulo': 'Esta noche, prueba'}}, 4.8), _p('cubierta_h', 2.8)],
      'Imagina a alguien que cada noche promete dejar el móvil. No le falta voluntad: tiene el cargador en la mesilla. Tres cambios pequeños para esta noche. ¿Con cuál empiezas? 👇', 4.0, 4.0),
    # Expediente Nosotros (dos personas, sin dar por hecho nada más)
    I('x19', 'antes_de_dormir', 'pareja', 'PREGÚNTASELO ESTA NOCHE', 'NOCHE', 'Pregúntaselo esta noche',
      [('a', '¿Qué fue lo primero que te gustó de mí?')], [('b', 'Que siempre compartías la manta.'), ('a', '¿Y ahora?'), ('b', 'Ahora, la manta.')],
      [_p({'nota': {'lineas': ['Me gustabas entonces.', 'Me gustas más hoy.']}}, 3.8)],
      '¿Qué fue lo primero que te gustó de tu pareja? Seguro que la respuesta tiene su historia.\n\nGuárdalo para esta noche.', 4.4, 5.6),
    I('x20', 'todo_no_vale', 'pareja', 'SI RESPONDE «TODO», HACE TRAMPA', '«TODO»,', 'Si responde «todo», hace trampa',
      [('b', '¿Qué te gusta de mí?'), ('a', 'Todo.')], [('b', '«Todo» no vale.'), ('a', 'Vale. Tu risa los lunes.')],
      [_p({'pregunta': {'texto': '¿Qué te gusta de mí? («Todo» no vale.)'}}, 4.4)],
      'No vale decir «todo». «Todo» es hacer trampa. A ver qué contesta.\n\nEnvíaselo a quien tiene que contestar contigo.', 4.6, 4.8),
    I('x21', 'quien_dijo_te_quiero', 'pareja', '¿QUIÉN DIJO «TE QUIERO» PRIMERO?', 'PRIMERO?', '¿Quién dijo «te quiero» primero?',
      [('a', 'Fui yo.'), ('b', 'Perdona. Fui yo.')], [('a', '¿Lo ponemos por escrito?'), ('b', 'Trae el boli.')],
      [_p('cubierta_n', 3.6, 'Cada uno escribe su parte. Luego se lee en voz alta.', .93)],
      'Dos versiones de la misma historia. En este libro-juego, cada uno escribe la suya y después se comparten.\n\nEtiqueta a la persona con la que lo rellenarías.', 4.6, 4.6),
]


def main():
    ruta = os.path.join(R, 'ideas.json'); v = json.load(open(ruta)); ya = {i['id'] for i in v}; gan = {i['gancho'] for i in v}; n = 0
    for i in L:
        lib = PJ.LIBRO[i['planos'][0]['fondo']['situacion']['escena']]
        if i['id'] in ya: continue
        assert i['gancho'] not in gan, i['gancho']
        ej = next(x for x in v if x.get('libro', 'nadie') == lib); d = {'id': i['id']}
        if lib != 'nadie': d['libro'] = lib
        d.update({k: i[k] for k in ('slug', 'titulo', 'gancho', 'rojo', 'planos', 'portada', 'descripcion')}); d['hashtags'] = ej['hashtags']; d['tags_youtube'] = ej['tags_youtube']; v.append(d); n += 1
    if n: open(ruta, 'w').write(json.dumps(v, ensure_ascii=False, indent=1))
    print('ideas añadidas:', n)


if __name__ == '__main__': main()
