"""Banco inicial de ideas de «Cómo sobrevivir emocionalmente a la era de la hiperconexión» (`hiper`).
Solo datos verificados de docs/hiper.md, sin redondear. Añade a ideas.json las que falten."""
import json
from ideas_coleccion import P, IDEAS

L = 'hiper'
HT = '#desconexiondigital #saludmental #ansiedad #bienestaremocional #mindfulness #minimalismodigital #autoayuda #libros #booktok #TeoLarrea'
TAGS = ['desconexión digital', 'salud mental', 'bienestar emocional', 'adicción al móvil', 'mindfulness', 'dormir mejor', 'libros', 'teo larrea']
AYUDA = 'Si estás pasando por un momento muy difícil, busca ayuda profesional. En España puedes llamar al 024 (atención a la conducta suicida, gratuito, 24 h) o al 112 en caso de emergencia.'


def I(id_, slug, titulo, gancho, rojo, planos, portada, descripcion, sensible=False, musica=None):
    d = dict(id=id_, libro=L, slug=slug, titulo=titulo, gancho=gancho, rojo=rojo, planos=planos, portada=portada,
             descripcion=descripcion + ('\n\n' + AYUDA if sensible else ''), hashtags=HT, tags_youtube=TAGS)
    if musica: d['musica'] = musica
    return d


DATO = lambda c, t, f='': {'dato': {'cifra': c, 'texto': t, 'fuente': f}}
LISTA = lambda items, titulo=None: {'lista': {'items': items, 'titulo': titulo}}

IDEAS_H = [
    I('h01', 'no_es_voluntad_es_diseno', 'Revisas el móvil sin notificaciones: no es falta de voluntad, es diseño',
      'REVISAS EL MÓVIL SIN TENER NOTIFICACIONES', ['NOTIFICACIONES'],
      [P('movil', dur=4.0), P('interruptor', 'No es falta de voluntad. Es diseño.', pos=0.86),
       P(DATO('¿Y SI…?', 'Lo que engancha no es la recompensa, sino la expectativa de que quizá llegue.', 'Recompensa variable (B. F. Skinner): el principio de las tragaperras.'), dur=4.5)],
      'movil',
      'Las apps se diseñan para engancharnos: lo que nos atrapa no es la recompensa, sino la expectativa de que quizá llegue (la recompensa variable de Skinner). Entender el mecanismo es el primer paso para recuperar tu atención, sin tener que tirar el móvil.'),
    I('h02', 'veintitres_minutos', 'Tardas más de 23 minutos en volver a concentrarte tras una interrupción',
      'TARDAS 23 MINUTOS EN VOLVER A CONCENTRARTE', ['23'],
      [P('movil', dur=3.5), P(DATO('23 min', 'De media, algo más de 23 minutos para volver a la tarea tras una interrupción.', 'Gloria Mark, Universidad de California en Irvine.'), dur=4.5),
       P('interruptor', 'Prueba hoy: notificaciones en silencio mientras trabajas.', pos=0.86)],
      DATO('23 min', 'para volver a concentrarte'),
      'Según la investigadora Gloria Mark (Universidad de California en Irvine), tras una interrupción tardamos de media algo más de 23 minutos en volver a la tarea original. Acción de hoy: silencia las notificaciones durante tu bloque de trabajo.'),
    I('h03', 'respiracion_478', 'Respiración 4-7-8: cálmate en un minuto',
      'CÁLMATE EN UN MINUTO: RESPIRACIÓN 4-7-8', ['4-7-8'],
      [P('respira', dur=19.0)],
      'respira',
      'Inhala 4 segundos, retén 7 y exhala 8. Repite 4 ciclos. Si notas mareo, acorta los tiempos. Es uno de los 10 ejercicios del «kit de emergencia emocional» del libro.', sensible=True, musica='ambiente'),
    I('h04', 'tecnica_stop', 'La técnica STOP para no contestar ese mensaje en caliente',
      'ANTES DE CONTESTAR ESE MENSAJE EN CALIENTE', ['CALIENTE'],
      [P('movil', dur=3.5), P('stop', dur=4.5), P('interruptor', 'Para, toma aire, observa… y luego prosigue.', pos=0.86)],
      'stop',
      'STOP: Para, Toma aire, Observa, Prosigue. Una pausa de segundos antes de responder a un mensaje que te altera puede ahorrarte una conversación difícil.', sensible=True),
    I('h05', 'procrastinacion_vengativa', 'Si te acuestas tarde para tener tiempo para ti, esto tiene nombre',
      'SI TE ACUESTAS TARDE PARA TENER «TIEMPO PARA TI»…', ['TI»…'],
      [P('noche', dur=4.0), P(DATO('7 h', 'Un adulto necesita al menos 7 horas de sueño.'), dur=4.0),
       P('noche', 'Se llama procrastinación a la hora de dormir: alargar la noche para recuperar el tiempo que el día te quitó.', pos=0.85)],
      'noche',
      'Alargar la noche con el móvil para recuperar el tiempo propio tiene nombre: procrastinación a la hora de dormir. El libro propone una cuenta atrás de 60 minutos antes de acostarte y dejar el móvil fuera del dormitorio.'),
    I('h06', 'lista_para_dormir', 'La lista que te ayuda a dormirte antes',
      'LA LISTA QUE TE AYUDA A DORMIRTE ANTES', ['ANTES'],
      [P('noche', dur=3.5), P(LISTA(['Llamar al banco', 'Enviar el informe', 'Comprar fruta'], 'MAÑANA:'), dur=4.0),
       P(DATO('2018', 'Escribir las tareas pendientes antes de acostarse ayudó a dormirse antes.', 'Universidad de Baylor (Scullin, 2018).'), dur=4.5)],
      'noche',
      'Un estudio de la Universidad de Baylor (Scullin, 2018) mostró que escribir una lista de tareas pendientes antes de acostarse ayudó a dormirse antes. Papel y boli en la mesilla: descarga mental antes de apagar la luz.'),
    I('h07', 'cuello_27_kilos', 'Tu cuello puede cargar unos 27 kilos cuando miras el móvil',
      'TU CUELLO CARGA UNOS 27 KILOS CUANDO MIRAS EL MÓVIL', ['27'],
      [P('cuello', dur=4.5), P(DATO('60°', 'Con la cabeza inclinada 60°, el cuello soporta una carga equivalente a unos 27 kg.', 'Modelo de Hansraj, 2014.'), dur=4.5),
       P('interruptor', 'Sube el móvil a la altura de los ojos.', pos=0.86)],
      'cuello',
      'Según el modelo de Hansraj (2014), con la cabeza inclinada 60° el cuello soporta una carga equivalente a unos 27 kg. Gesto de hoy: sube el móvil a la altura de los ojos y haz una pausa para estirar.'),
    I('h08', 'regla_20_20_20', 'La regla 20-20-20 para tus ojos',
      'LA REGLA 20-20-20 PARA TUS OJOS', ['20-20-20'],
      [P('reloj2020', dur=5.0), P('interruptor', 'Cada 20 minutos, mira a 6 metros durante 20 segundos.', pos=0.86)],
      'reloj2020',
      'Contra la fatiga visual: cada 20 minutos de pantalla, mira algo a 6 metros durante 20 segundos. Pon un recordatorio y verás la diferencia al final del día.'),
    I('h09', 'movil_sobre_la_mesa', 'Basta un móvil sobre la mesa para que la conversación sea menos cercana',
      'BASTA UN MÓVIL SOBRE LA MESA', ['MESA'],
      [P('mesa', dur=4.0), P('mesa', 'Aunque nadie lo toque, reduce la sensación de cercanía en la conversación.', pos=0.82),
       P(DATO('ESSEX', 'Un móvil a la vista sobre la mesa redujo la sensación de cercanía.', 'Przybylski y Weinstein, Universidad de Essex.'), dur=4.0)],
      'mesa',
      'Según Przybylski y Weinstein (Universidad de Essex), basta un móvil a la vista sobre la mesa para reducir la sensación de cercanía en una conversación. Prueba el «cesto de móviles» en la próxima comida.'),
    I('h10', 'pediatras_pantallas', 'Los pediatras españoles: cero pantallas hasta los 6 años',
      'CERO PANTALLAS HASTA LOS 6 AÑOS', ['6'],
      [P(DATO('0 h', 'Cero pantallas hasta los 6 años.', 'Asociación Española de Pediatría, 2024.'), dur=4.0),
       P(DATO('1 h', 'Como máximo una hora al día entre los 6 y los 12 años.', 'Asociación Española de Pediatría, 2024.'), dur=4.0),
       P('mesa', 'El ejemplo pesa más que las normas.', pos=0.82)],
      DATO('0 h', 'hasta los 6 años'),
      'La Asociación Española de Pediatría (2024) recomienda cero pantallas hasta los 6 años y como máximo una hora al día entre los 6 y los 12. El libro incluye un plan digital familiar en cinco pasos y un acuerdo digital para casa.'),
    I('h11', 'phubbing', 'Phubbing: el gesto que puede estar dañando tu relación',
      'PHUBBING: EL GESTO QUE DAÑA TU RELACIÓN', ['PHUBBING:'],
      [P('mesa', dur=4.0), P(DATO('46 %', 'dijo que su pareja le hacía phubbing: ignorarle por mirar el móvil.', 'Universidad de Baylor, 2016.'), dur=4.5),
       P('interruptor', 'Hoy, en la cena: móviles fuera de la mesa.', pos=0.86)],
      DATO('46 %', 'phubbing en pareja'),
      'Phubbing es ignorar a alguien por mirar el móvil. En un estudio de la Universidad de Baylor (2016), el 46 % dijo que su pareja se lo hacía. No se trata de culpas: se trata de acuerdos.'),
    I('h12', 'noticias_falsas', 'Las noticias falsas viajan más lejos y más rápido',
      'LAS NOTICIAS FALSAS VIAJAN MÁS RÁPIDO', ['RÁPIDO'],
      [P('movil', dur=3.5), P(DATO('SCIENCE', 'Las noticias falsas se difundían más lejos y más rápido que las verdaderas en Twitter.', 'Estudio publicado en Science, 2018.'), dur=4.5),
       P(DATO('4 / 10', 'personas evitan las noticias a veces o a menudo (29 % en 2017).', 'Digital News Report 2025, Instituto Reuters.'), dur=4.5)],
      'movil',
      'Antes de compartir, para un segundo. Un estudio en Science (2018) mostró que las noticias falsas se difundían más lejos y más rápido que las verdaderas. El libro propone una «dieta informativa»: calidad, horario y formato.', sensible=True),
    I('h13', 'derecho_desconexion', 'En España tienes derecho a no contestar al jefe fuera de horario',
      'TIENES DERECHO A NO CONTESTAR AL JEFE FUERA DE HORARIO', ['DERECHO'],
      [P('movil', dur=3.5), P(DATO('Art. 88', 'La Ley Orgánica 3/2018 reconoce el derecho a la desconexión digital.'), dur=4.5),
       P('interruptor', 'Ritual de cierre de jornada: apaga el trabajo, no solo la pantalla.', pos=0.86)],
      DATO('Art. 88', 'derecho a la desconexión digital'),
      'El artículo 88 de la Ley Orgánica 3/2018 reconoce en España el derecho a la desconexión digital. El libro propone un horario de respuesta y rituales de cierre de jornada para trabajar sin autoexplotarte.'),
    I('h14', 'ia_y_emociones', 'Antes de contarle a un chatbot cómo te sientes',
      'ANTES DE CONTARLE A UN CHATBOT CÓMO TE SIENTES', ['CHATBOT'],
      [P('movil', dur=3.5), P(DATO('2025', 'Quienes más usaban el chatbot a diario tendían a declarar más soledad y dependencia emocional.', 'OpenAI y MIT Media Lab. Correlación, no causa demostrada.'), dur=5.0),
       P('interruptor', '¿Te ayuda a vivir mejor tu vida, o a no vivirla?', pos=0.86)],
      'movil',
      'Estudios de OpenAI y el MIT Media Lab (2025) vieron que quienes más usaban el chatbot a diario tendían a declarar más soledad y dependencia emocional (es una correlación, no una causa demostrada). La IA no sustituye a un profesional de la salud mental. Pregunta clave: «¿Esta herramienta me ayuda a vivir mejor mi vida, o me está ayudando a no vivirla?».', sensible=True),
    I('h15', 'piloto_automatico', 'El 43 % de lo que haces cada día es piloto automático',
      'EL 43 % DE LO QUE HACES CADA DÍA ES PILOTO AUTOMÁTICO', ['43'],
      [P(DATO('43 %', 'de lo que hacemos cada día son hábitos.', 'Wendy Wood y colegas, 2002.'), dur=4.5),
       P('interruptor', 'Por eso el entorno pesa más que la fuerza de voluntad.', pos=0.86),
       P(LISTA(['Semana 1: observar', 'Semana 2: silenciar', 'Semana 3: proteger espacios', 'Semana 4: ritualizar'], 'EN 4 SEMANAS'), dur=5.0)],
      DATO('43 %', 'piloto automático'),
      'Alrededor del 43 % de lo que hacemos cada día son hábitos (Wendy Wood y colegas, 2002). Por eso el libro propone cambiar el entorno, no tirar de fuerza de voluntad: un método de desconexión progresiva en 4 semanas.'),
    I('h16', 'mini_test', 'Mini test: ¿estás atrapado en la hiperconexión?',
      'MINI TEST: ¿ESTÁS ATRAPADO SIN SABERLO?', ['ATRAPADO'],
      [P('movil', dur=3.0), P(LISTA(['Te inquieta separarte del móvil', 'Lo revisas por reflejo', 'Duermes peor', 'Te sientes «siempre encendido»'], '¿TE PASA?'), dur=6.0),
       P('interruptor', 'No es un fallo personal: es un entorno diseñado para captar tu atención.', pos=0.86)],
      LISTA(['Lo revisas por reflejo', 'Duermes peor'], '¿TE PASA?'),
      '¿Cuántas te has marcado? La saturación no es un fallo personal: es el resultado de un entorno diseñado para captar nuestra atención. El libro explica por qué ocurre y cómo recuperar la calma sin desaparecer del mundo digital.', sensible=True),
    I('h17', 'soledad_conectados', 'Nunca hemos estado tan conectados ni nos hemos sentido tan solos',
      'CONECTADOS TODO EL DÍA… Y MÁS SOLOS QUE NUNCA', ['SOLOS'],
      [P('movil', dur=3.5), P(DATO('1 de 4', 'se siente muy o bastante sola. El grupo más solo: de 19 a 29 años (27 %).', 'Gallup y Meta, 2023, 142 países.'), dur=5.0),
       P('mesa', '«Lo que cura la soledad no es que alguien conteste, sino que alguien esté.»', pos=0.82)],
      DATO('1 de 4', 'se siente sola'),
      'Según Gallup y Meta (2023, 142 países), casi una de cada cuatro personas se siente muy o bastante sola, y el grupo más solo es el de 19 a 29 años (27 %). Acción de hoy: llama en vez de escribir.', sensible=True),
    I('h18', 'diez_minutos_por_red', '10 minutos por red social al día durante 3 semanas',
      '10 MINUTOS POR RED AL DÍA. 3 SEMANAS. ESTO PASÓ.', ['PASÓ.'],
      [P('movil', dur=3.5), P(DATO('10 min', 'por plataforma y día, durante 3 semanas, redujo la soledad y los síntomas depresivos.', 'Universidad de Pensilvania, 2018.'), dur=5.0),
       P('interruptor', 'No hace falta borrarlas. Basta con ponerles límite.', pos=0.86)],
      DATO('10 min', 'por red y día'),
      'En un experimento de la Universidad de Pensilvania (2018), limitar las redes a 10 minutos por plataforma y día durante 3 semanas redujo la soledad y los síntomas depresivos. El libro no te pide borrar las redes: te enseña a usarlas con consciencia.', sensible=True),
    I('h19', 'dos_horas_y_media', 'Más de dos horas y media al día en redes sociales',
      '¿CUÁNTO TIEMPO PASAS EN REDES A LA SEMANA?', ['SEMANA?'],
      [P('movil', dur=3.5), P(DATO('18,5 h', 'a la semana en redes sociales: más de dos horas y media al día.', 'Digital 2026, We Are Social y Meltwater.'), dur=4.5),
       P('interruptor', 'Mira hoy tu tiempo de pantalla. Sin juzgarte: solo observa.', pos=0.86)],
      DATO('18,5 h', 'a la semana en redes'),
      'Según el informe Digital 2026 (We Are Social y Meltwater), dedicamos unas 18 horas y media a la semana a las redes sociales: más de dos horas y media al día. El primer paso del método de 4 semanas es solo observar.'),
    I('h20', 'resistir_es_volver', 'En un mundo que te empuja hacia fuera, resistir es volver a ti',
      'RESISTIR ES VOLVER A UNO MISMO', ['MISMO'],
      [P('interruptor', dur=4.0), P(LISTA(['No responder al instante', 'No opinar sobre todo', 'Cuidar tu atención'], 'RESISTIR ES ELEGIR'), dur=5.0),
       P('noche', '«Detenerse un segundo puede ser el acto más radical.»', pos=0.85)],
      'interruptor',
      '«En un mundo que constantemente nos empuja hacia fuera, resistir es volver a uno mismo.» Resistir no es desaparecer, es elegir. Constancia imperfecta: fallar no es fracasar, se trata de volver a elegir cada día.', musica='piano'),
]


def main():
    ideas = json.load(open(IDEAS)); ya = {i['id'] for i in ideas}
    nuevas = [i for i in IDEAS_H if i['id'] not in ya]
    for i in nuevas: assert len(i['titulo']) <= 90, i['id']
    ideas += nuevas
    json.dump(ideas, open(IDEAS, 'w'), ensure_ascii=False, indent=1)
    print('añadidas', len(nuevas), 'total', len(ideas))


if __name__ == '__main__':
    main()
