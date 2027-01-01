"""Ideas con personajes: gancho, situación con diálogo, reacción y libro (ver personajes.py). Añade a ideas.json las que falten:  python3 src/ideas_situaciones.py"""
import json, os
import personajes as PJ
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIC = 'Las historias y los personajes son ficción.'
T017 = 'Obra de ficción; el mecanismo de la estafa es real. Si tienes dudas, llama al 017 del INCIBE (gratuito y confidencial).'
CUE = 'Personaje ficticio y cifras ilustrativas del libro. No es asesoramiento financiero.'


def _s(esc, cam, dice, dur): return {'fondo': {'situacion': {'escena': esc, 'cam': cam, 'dice': [list(d) for d in dice]}}, 'dur': dur, 'texto': None}
def _p(fondo, dur, texto=None, pos=None): return {'fondo': fondo, 'dur': dur, 'texto': texto, **({'pos': pos} if pos is not None else {})}


def I(id, slug, esc, gancho, rojo, titulo, a, b, resto, desc, da=4.4, db=4.4, reto=None):
    return dict(id=id, reto=reto, slug=slug, titulo=titulo, gancho=gancho, rojo=rojo.split(), planos=[_s(esc, 'a', a, da), _s(esc, 'b', b, db)] + resto, portada=resto[0]['fondo'], descripcion=desc)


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
    # Segunda tanda (01/01/2027): cada una trae su reto entre espectadores
    I('n63', 'nombre_prohibido', 'walter', 'HAY UN NOMBRE QUE NO VA A ESCRIBIR', 'NOMBRE', 'El nombre que Walter no quiere escribir',
      [('walter', 'Tu nombre no lo pongo.')], [('walter', 'Es lo primero que leerían.')],
      [_p({'notebook': ['Mi nieto.', 'El chico.', 'Tú.']}, 4.0, 'Walter escribe para alguien. Pero nunca dice su nombre.')],
      'Walter Hayes escribe a lápiz y a escondidas. Y hay un nombre que no piensa poner en el papel.', 4.2, 4.2, 'Describe a alguien sin decir su nombre. El de abajo, que adivine quién es.'),
    I('n64', 'ocho_lapices', 'walter', 'LE QUEDAN OCHO LÁPICES', 'OCHO', 'Le quedan ocho lápices y mucho que contar',
      [('walter', 'Ocho. Tienen que bastar.')], [('walter', 'Nada de máquinas. Hacen ruido.')],
      [_p('garage_shelf', 3.8, 'No puede comprar más sin que lo vean.')],
      'Ocho lápices, un cuaderno y un secreto de 1963. Walter Hayes tiene 87 años y no puede comprar más sin que lo vean.', 4.2, 4.2, 'Resume tu vida en ocho palabras. Ni una más. A ver quién puede.'),
    I('a28', 'elige_un_numero', 'lector', 'PIENSA UN NÚMERO DEL 0 AL 9', 'NÚMERO', 'Piensa un número del 0 al 9',
      [('libro', 'Piénsalo. No me lo digas.')], [('ella', '¿Hay truco?'), ('libro', 'Claro. Y luego te lo explico.')],
      [_p({'numeros': {'resaltar': 7, 'desde': 2.0}}, 4.4, 'Casi todo el mundo elige el mismo (Kubovy y Psotka, 1976).', .3)],
      'El libro no te lee la mente: juega con cartas marcadas y después te enseña el truco. ¿Qué número has pensado tú? 👇\n\n' + FIC, 4.4, 4.6, 'Escribe el número que has pensado. ¿Cuántos han puesto el mismo?'),
    I('a29', 'siete_reglas', 'lector', '¿ACEPTARÍAS SIETE REGLAS SIN LEERLAS?', 'SIETE', '¿Aceptarías siete reglas sin leerlas?',
      [('ella', 'Acepto. ¿Qué he aceptado?')], [('libro', 'Siete reglas. Algo extrañas.'), ('ella', 'Empezamos bien.')],
      [_p({'cubierta': 'abras'}, 3.6, 'Un tahúr no miente. Elige qué carta enseña.')],
      'En esta novela interactiva hay siete reglas extrañas, una lista de doce palabras y un libro que te habla. Tú decides si juegas.\n\n' + FIC, 4.4, 4.6, 'Inventa una regla absurda. El siguiente tiene que cumplirla al comentar.'),
    I('m28', 'diez_segundos', 'familia', 'TIENES DIEZ SEGUNDOS PARA MIRAR ESTA FOTO', 'DIEZ', 'Tienes diez segundos para mirar esta foto',
      [('tomas', '¡Diez segundos! ¡Quietos!')], [('luis', 'Papá, que me pica la nariz.'), ('tomas', 'Pues que te pique quieto.')],
      [_p({'foto': {'anio': 1991, 'cuenta': 10}}, 4.4, 'Mírala. Y no vuelvas atrás.', .86)],
      'Cada Nochebuena, la misma foto: mismo salón, mismo encuadre y diez segundos de disparador. Parecen iguales. No lo son.\n\n' + FIC, 4.4, 4.8, 'Sin volver atrás: ¿de qué color es la corbata de Tomás?'),
    I('m29', 'quien_hace_la_foto', 'familia', 'TODAS LAS FAMILIAS TIENEN UN FOTÓGRAFO PESADO', 'PESADO', 'Todas las familias tienen un fotógrafo pesado',
      [('tomas', '¡A las nueve en punto!')], [('luis', 'Son las nueve y un minuto.'), ('tomas', 'Entonces ya llegamos tarde.')],
      [_p({'foto': {'anio': 1998}}, 3.8, 'Doce Nochebuenas. Doce fotos casi idénticas.', .86)],
      'Tomás Arranz es relojero y puntual hasta la manía. Cada Nochebuena, a las nueve, la misma foto. ¿Quién es así en tu casa? 👇\n\n' + FIC, 4.4, 4.8, 'Etiqueta al fotógrafo pesado de tu familia. Hoy le toca salir a él.'),
    I('c28', 'favor_pequeno', 'forastero', 'CUIDADO CON EL FAVOR QUE NO HAS PEDIDO', 'FAVOR', 'Cuidado con el favor que no has pedido',
      [('julian', 'Invito yo. No me debes nada.')], [('ines', 'Entonces, ¿por qué me lo dice?')],
      [_p('sobre', 3.8, 'Un favor obliga. Y Julián lo sabe.', .8)],
      'Julián Ferrer, timador retirado, te enseña cada truco de persuasión mientras lo usa contigo. El favor que obliga es uno de ellos.\n\n' + FIC, 4.4, 4.2, 'Cuenta un favor que te salió caro. Solo una frase. ¿Quién gana?'),
    I('c29', 'todos_lo_hacen', 'forastero', '«TODO EL PUEBLO YA HA FIRMADO»', 'TODO', '«Todo el pueblo ya ha firmado»',
      [('julian', 'Ya han firmado casi todos.')], [('ines', '«Casi todos» no es un nombre.')],
      [_p('pueblo', 3.8, 'Se llama prueba social. Funciona hasta que preguntas quién.', .86)],
      'Inés tiene 12 años y no se cree nada. Es la mejor defensa contra un forastero de traje gris.\n\n' + FIC, 4.4, 4.2, '¿Qué hiciste solo porque lo hacían todos? Confiesa. Que levante la mano el siguiente.'),
    I('e18', 'diez_segundos_oraculo', 'oraculo', 'SI NO ELIGES TÚ, ELIGE LA MÁQUINA', 'TÚ,', 'Si no eliges tú, elige la máquina',
      [('oraculo', 'Diez segundos. O elijo yo.')], [('oraculo', 'No jugar también es elegir.'), ('marta', 'Pues no pulso.')],
      [_p({'pantalla': {'lineas': ['A O B', '', 'SI NO PULSAS,', 'ELIJO YO.'], 'cuenta': 10, 'y0': .36}}, 4.6, 'Se llama opción por defecto.', .8)],
      'No hacer nada también es una decisión: la que alguien ha dejado puesta por ti (Johnson y Goldstein, 2003).\n\n' + FIC, 4.4, 4.6, 'A o B. Sin saber qué son. Elige, y que el de abajo decida qué te ha tocado.'),
    I('e19', 'vende_la_barca', 'oraculo', '¿LE PREGUNTARÍAS A UNA MÁQUINA SI CASARTE?', 'CASARTE?', '¿Le preguntarías a una máquina si casarte?',
      [('elias', 'Pregúntale lo que quieras.')], [('oraculo', 'Te toca preguntar.'), ('marta', '¿A una máquina? Ni hablar.')],
      [_p('paseo', 4.0, 'Verano de 1989. Un duro por pregunta. Y cola.', .82)],
      'Lucía y Toni querían saber si casarse en octubre. Andrés, si aceptar el traslado. ¿Qué le preguntarías tú a ORÁCULO? 👇\n\n' + FIC, 4.4, 4.8, 'Escribe una duda tonta. El siguiente es la máquina: contesta sí o no.'),
    I('l15', 'quien_miente', 'carro', 'UNO DE ESTOS LIBROS VA A MENTIR ESTA NOCHE', 'MENTIR', 'Uno de estos libros va a mentir esta noche',
      [('camara', 'Que levante la tapa.')], [('julian', 'Yo aviso. Es un detalle.'), ('primero', 'Un tahúr nunca avisa.')],
      [_p({'voces': {'cuales': [0, 1, 2, 3], 'ritmo': .8}}, 4.6, 'Cuatro voces. ¿A cuál crees?', .85)],
      'Nochevieja, una biblioteca que cierra y cuatro libros que hablan juntos por primera vez. Uno avisa de que va a mentir una vez.\n\n' + FIC, 4.4, 4.8, '¿A quién crees: al tahúr, a la cámara, al timador o a la máquina? Defiéndelo.'),
    I('l16', 'nos_han_leido', 'carro', '¿QUÉ DIRÍAN DE TI TUS LIBROS?', 'TI', '¿Qué dirían de ti tus libros?',
      [('primero', 'Dobla las esquinas.')], [('camara', 'Y deja aros de café.'), ('oraculo', 'Volverá a hacerlo.')],
      [_p({'sello': {'texto': 'LEÍDO'}}, 3.8, 'Nadie es una sola historia.', .8)],
      'Esquinas dobladas, subrayados y un aro de café. Cuatro libros intentan hacer el retrato de quien los leyó. Ninguno coincide.\n\n' + FIC, 4.4, 4.6, 'Di tres libros de tu casa. El siguiente, que adivine cómo eres.'),
    I('k15', 'hora_de_autobus', 'autobus', '¿CUÁNTAS HORAS AL AÑO PASAS EN EL AUTOBÚS?', 'HORAS', '147 horas al año en el autobús',
      [('sara', 'Ciento cuarenta y siete horas.')], [('sara', '¡Casi cuatro semanas de trabajo!')],
      [_p({'cifra': {'cifra': '147 h', 'texto': 'al año en el autobús de la facultad', 'nota': 'Casi cuatro semanas laborales.'}}, 4.4), _p('cubierta_k', 2.8)],
      'Sara, 21 años, ha hecho la cuenta de sus trayectos a la facultad. ¿Cuántas horas al año te salen a ti? 👇\n\n' + CUE, 4.2, 4.0, 'Multiplica tus minutos de trayecto por los días del año. ¿Quién gana? O pierde.'),
    I('k16', 'cafe_del_dia', 'autobus', '¿CUÁNTO CUESTA TU CAFÉ AL AÑO?', 'CAFÉ', '¿Cuánto cuesta tu café al año?',
      [('sara', 'Solo es un café…')], [('sara', '¿Trescientos noventa y seis euros?')],
      [_p({'servilleta': {'lineas': ['1,80 € × 220 días', '= 396 € al año'], 'circulo': 1}}, 4.6), _p('cubierta_k', 2.8)],
      'No se trata de dejarlo, sino de saber cuánto pagas y decidir si lo vale. ¿Lo vale? 👇\n\n' + CUE, 4.0, 4.0, 'Di tu capricho diario y cuánto cuesta. El siguiente te calcula el año.'),
    I('h25', 'te_estoy_escuchando', 'cena', '«SÍ, SÍ, TE ESTOY ESCUCHANDO»', 'ESCUCHANDO»', '«Sí, sí, te estoy escuchando»',
      [('ella', '¿Qué acabo de decir?'), ('el', 'Eh… ¿que sí?')], [('ella', 'Que se te enfría la cena.')],
      [_p({'dato': {'cifra': '46 %', 'texto': 'dijo que su pareja le ignoraba por mirar el móvil.', 'fuente': 'Universidad de Baylor, 2016'}}, 4.6), _p('cubierta_h', 2.8)],
      'Tiene nombre: phubbing, ignorar a alguien por mirar el móvil. No es mala idea, es un móvil muy bien diseñado. ¿Os ha pasado? 👇', 4.8, 4.0, 'Etiqueta a quien dice «te estoy escuchando» mirando el móvil. Con cariño.'),
    I('h26', 'solo_uno_mas', 'cama', '¿QUIÉN DIJO «SOLO CINCO MINUTOS»?', 'CINCO', '¿Quién dijo «solo cinco minutos»?',
      [('el', 'Cinco minutos y duermo.')], [('el', '¿Ya están cantando los pájaros?')],
      [_p({'lista': {'items': ['Móvil fuera del dormitorio', 'Un despertador de los de siempre', 'La lista de mañana, en papel'], 'titulo': 'Esta noche, prueba'}}, 4.8), _p('cubierta_h', 2.8)],
      'No te falta voluntad: el entorno pesa más. Esta noche, prueba a dejar el móvil en otra habitación. ¿Te atreves? 👇', 4.2, 4.2, '¿A qué hora soltaste anoche el móvil? Escríbela. Aquí nadie juzga.'),
    I('t16', 'otra_app', 'ines', 'SI TE PIDE CAMBIAR DE APLICACIÓN, PARA', 'PARA', 'Si te pide cambiar de aplicación, para',
      [('movil', '¿Hablamos por otro sitio?')], [('ella', '¿Por qué? Aquí estamos bien.'), ('movil', 'Es más privado, cariño.')],
      [_p({'alarma': {'numero': 3, 'titulo': 'Te pide cambiar de app', 'texto': 'Y a menudo, que no se lo cuentes a nadie.'}}, 4.4), _p('cubierta_t', 2.8)],
      'Cambiar de aplicación y guardar el secreto son dos señales de alarma. Le puede pasar a cualquiera, y se puede reconocer.\n\n' + T017, 4.4, 4.8, '¿Qué contestarías tú a ese mensaje? Escribe tu respuesta. La mejor, arriba.'),
    I('t17', 'nuestro_secreto', 'ines', '«NO SE LO CUENTES A NADIE TODAVÍA»', 'NADIE', '«No se lo cuentes a nadie todavía»',
      [('movil', 'Esto es solo nuestro.')], [('ella', 'Se lo he contado a una amiga.'), ('movil', '¿Y qué te ha dicho?')],
      [_p({'alarma': {'numero': 4, 'titulo': 'Hay prisa o secreto', 'texto': 'Lo urgente y lo secreto juntos son la señal más clara.'}}, 4.4), _p('cubierta_t', 2.8)],
      'Cuéntaselo a alguien. Siempre. Hablar con una persona de confianza a tiempo ayuda a ver lo que a solas cuesta ver.\n\n' + T017, 4.4, 4.8, '¿A quién se lo contarías primero? Etiqueta a esa persona y dale las gracias.'),
    I('x22', 'quien_cede', 'pareja', '¿QUIÉN PIDE PERDÓN ANTES?', 'PERDÓN', '¿Quién pide perdón antes?',
      [('a', 'Yo. Siempre yo.'), ('b', '¿Siempre?')], [('a', 'Vale. Casi siempre.'), ('b', 'Perdona. Tienes razón.'), ('a', '¿Ves?')],
      [_p({'pregunta': {'texto': '¿Quién cede antes y cómo se nota?', 'numero': None}}, 4.6, None)],
      'Contestad por separado y comparad. Lo bueno empieza cuando las respuestas no coinciden.\n\nEtiqueta a la persona con la que lo rellenarías.', 4.8, 5.4, '¿Quién pide perdón antes? Contestad los dos a la vez. Sin mirar.'),
    I('x23', 'mania_secreta', 'pareja', 'TODOS TENEMOS UNA MANÍA QUE YA ES DE LOS DOS', 'MANÍA', 'Una manía que ya es de los dos',
      [('b', 'Tú hablas en sueños.')], [('a', '¿Y qué digo?'), ('b', 'Que bajes la persiana.'), ('a', 'Pues bájala.')],
      [_p('cubierta_n', 3.6, 'Las manías también son parte del encanto.', .93)],
      'Un libro-juego para escribir a dos lo que nadie más sabe de vosotros: manías incluidas.\n\nEtiqueta a la persona con la que lo rellenarías.', 4.4, 5.4, 'Cuenta la manía más rara de tu pareja. La otra persona puede defenderse.'),
]


def main():
    ruta = os.path.join(R, 'ideas.json'); v = json.load(open(ruta)); ya = {i['id'] for i in v}; gan = {i['gancho'] for i in v}; n = 0
    for i in L:
        lib = PJ.LIBRO[i['planos'][0]['fondo']['situacion']['escena']]
        if i['id'] in ya: continue
        assert i['gancho'] not in gan, i['gancho']
        ej = next(x for x in v if x.get('libro', 'nadie') == lib); d = {'id': i['id']}
        if lib != 'nadie': d['libro'] = lib
        d.update({k: i[k] for k in ('slug', 'titulo', 'gancho', 'rojo', 'planos', 'portada', 'descripcion')}); d['hashtags'] = ej['hashtags']; d['tags_youtube'] = ej['tags_youtube']
        if i['reto']: assert len(i['reto']) <= 90, i['id']; d['reto'] = i['reto']
        v.append(d); n += 1
    if n: open(ruta, 'w').write(json.dumps(v, ensure_ascii=False, indent=1))
    print('ideas añadidas:', n)


if __name__ == '__main__': main()
