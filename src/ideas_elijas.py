"""Banco inicial de ideas de «No elijas este libro» (Libros prohibidos n.º 4).
Solo usa la parte pública de docs/coleccion.md. Añade a ideas.json las que falten."""
import os, json
from ideas_coleccion import P, I, HT, TAGS, IDEAS

L = 'elijas'
HT[L] = '#NoElijasEsteLibro #LibrosProhibidos #TeoLarrea #NovelaInteractiva #ThrillerPsicológico #Booktok #LibrosRecomendados'
TAGS[L] = ['no elijas este libro', 'libros prohibidos', 'teo larrea', 'novela interactiva', 'booktok', 'psicologia de las decisiones']
PANT = lambda *l, **k: {'pantalla': dict(lineas=list(l), **k)}

IDEAS_E = [
    I('e01', L, 'ya_se_lo_que_vas_a_elegir', 'Este libro sabe lo que vas a elegir (y aun así te deja elegir)',
      'ESTE LIBRO YA SABE LO QUE VAS A ELEGIR', ['ELEGIR'],
      [P(PANT('YA SÉ LO QUE VAS', 'A ELEGIR.', '', 'ELIGE IGUALMENTE.'), dur=4.4),
       P('oraculo', 'Lo cuenta ORÁCULO, una máquina recreativa de 1989.', pos=0.9),
       P({'marcador': {'yo': 0, 'oraculo': 1}}, 'Tú contra la máquina. Ella lleva la cuenta.', pos=0.78)],
      PANT('YA SÉ LO QUE VAS', 'A ELEGIR.', '', 'ELIGE IGUALMENTE.'),
      '«YA SÉ LO QUE VAS A ELEGIR. ELIGE IGUALMENTE.» ORÁCULO no lee la mente: calcula. Y al final te enseña cómo acierta. ¿Le ganarías? 👇'),
    I('e02', L, 'dos_puertas_iguales', 'Dos puertas iguales. ¿Por qué eliges una?',
      'ESTAS DOS PUERTAS SON LA MISMA. ¿CUÁL CRUZAS?', ['MISMA.'],
      [P(PANT('ELIGE UNA PUERTA', '', 'A  ó  B'), dur=3.0),
       P({'puertas': {'etiquetas': ['SALVAS A 200 DE 600', 'PIERDES A 400 DE 600']}}, 'Dicen lo mismo. Pero no suenan igual.', pos=0.88),
       P(PANT('LAS PALABRAS', 'SON LA MITAD', 'DE LA RESPUESTA.'), 'Se llama efecto marco (Tversky y Kahneman, 1981).', pos=0.8)],
      {'puertas': {'etiquetas': ['SALVAS A 200 DE 600', 'PIERDES A 400 DE 600']}},
      'Contar lo mismo como algo que ganas o algo que pierdes cambia lo que elige la gente (Tversky y Kahneman, 1981). En «No elijas este libro», ORÁCULO te lo hace a ti. ¿Cuál cruzaste? 👇'),
    I('e03', L, 'mas_o_menos_de_300', '¿Más o menos de 300 personas? (cuidado con el número)',
      '¿HABÍA MÁS O MENOS DE 300 PERSONAS EN LA COLA?', ['300'],
      [P('paseo', dur=3.8), P(PANT('¿MÁS O MENOS', 'DE 300?', '', 'AHORA DI UNA CIFRA.'), dur=4.2),
       P(PANT('TU CIFRA', 'SE PARECE A 300.', '', 'VERDAD?'), 'Ese primer número te ancla (Tversky y Kahneman, 1974).', pos=0.8)],
      'paseo',
      'Te dan un número antes de preguntarte y tu respuesta se le pega. Es el anclaje (Tversky y Kahneman, 1974). ¿Qué cifra dijiste? 👇 «No elijas este libro», de Teo Larrea.'),
    I('e04', L, 'tres_vacaciones', 'Tres viajes: uno está puesto solo para engañarte',
      'TRES VIAJES. UNO ESTÁ AHÍ SOLO PARA QUE ELIJAS OTRO', ['OTRO'],
      [P('paseo', dur=3.0),
       P({'sobres': {'etiquetas': ['PARÍS\nCON\nDESAYUNO', 'PARÍS\nSIN\nDESAYUNO', 'ROMA\nCON\nDESAYUNO']}}, 'Elige uno. Rápido.', pos=0.3),
       P({'sobres': {'etiquetas': ['PARÍS\nCON\nDESAYUNO', 'PARÍS\nSIN\nDESAYUNO', 'ROMA\nCON\nDESAYUNO']}}, '«París sin desayuno» está ahí para que «París con desayuno» brille. Es el señuelo.', pos=0.3)],
      {'sobres': {'etiquetas': ['PARÍS\nCON\nDESAYUNO', 'PARÍS\nSIN\nDESAYUNO', 'ROMA\nCON\nDESAYUNO']}},
      'Una opción peor al lado de otra la hace parecer mejor: es el efecto señuelo (Huber, Payne y Puto, 1982), aunque con productos reales funciona menos. ¿Cuál elegiste? 👇'),
    I('e05', L, 'diez_segundos', 'Si no pulsas en 10 segundos, la máquina elige por ti',
      'SI NO ELIGES EN 10 SEGUNDOS, ELIJO YO', ['YO'],
      [P(PANT('SI NO PULSAS', 'EN 10 SEG.,', 'ELIJO: B', cuenta=10), dur=10.0),
       P('oraculo', 'No pulsar también es elegir.', pos=0.9),
       P(PANT('LO QUE VIENE', 'MARCADO', 'SE QUEDA.'), 'Es la opción por defecto (Johnson y Goldstein, 2003).', pos=0.8)],
      PANT('SI NO PULSAS', 'EN 10 SEG.,', 'ELIJO: B'),
      'Lo que viene marcado de serie es lo que acaba eligiendo la mayoría (Johnson y Goldstein, 2003). ORÁCULO lo sabía en 1989. ¿Pulsaste a tiempo? 👇'),
    I('e06', L, 'elegiste_la_otra', 'Te digo que elegiste la otra… y me explicas por qué',
      'TE VOY A DECIR QUE ELEGISTE LA OTRA', ['OTRA'],
      [P(PANT('HAS ELEGIDO', 'LA B.', '', '¿POR QUÉ?'), dur=4.0),
       P('oraculo', 'Tú elegiste la A. Y aun así se te ocurre un motivo.', pos=0.9),
       P(PANT('CEGUERA', 'A LA ELECCIÓN'), 'Johansson, Hall, Sikström y Olsson, 2005.', pos=0.8)],
      PANT('HAS ELEGIDO', 'LA B.', '', '¿POR QUÉ?'),
      'En los experimentos de ceguera a la elección, mucha gente defendió una opción que no había elegido (Johansson y otros, 2005). ORÁCULO te lo hace a ti en el libro. ¿Te darías cuenta? 👇'),
    I('e07', L, 'tres_preguntas_tontas', 'Tres preguntas tontas antes de la seria',
      'PRIMERO TRES PREGUNTAS TONTAS. LUEGO, LA SERIA.', ['SERIA.'],
      [P(PANT('¿TU NOMBRE?', '¿UN COLOR?', '¿UN NÚMERO?'), dur=4.5),
       P(PANT('AHORA,', 'LA CUARTA.'), 'Después de tres síes fáciles, el cuarto sale solo.', pos=0.8),
       P('oraculo', 'Es el compromiso previo (Freedman y Fraser, 1966).', pos=0.9)],
      PANT('¿TU NOMBRE?', '¿UN COLOR?', '¿UN NÚMERO?'),
      'Contestar a cosas fáciles te prepara para contestar a la difícil. ORÁCULO lo hacía antes de cada elección. «No elijas este libro», novela interactiva de Teo Larrea.'),
    I('e08', L, 'si_hay_cola', 'Si hay cola, debe de ser bueno… ¿no?',
      'HABÍA COLA HASTA LA TIENDA DE FLOTADORES', ['COLA'],
      [P('paseo', dur=4.0), P('oraculo', 'Cinco duros por pregunta. Y la gente esperaba.', pos=0.9),
       P(PANT('SI LOS DEMÁS', 'LO HACEN...'), 'Es la prueba social (Cialdini, 1984).', pos=0.8)],
      'paseo',
      'Verano de 1989, paseo marítimo de Puertolargo: una máquina que adivina lo que vas a elegir y una cola que no se acaba. «No elijas este libro», de Teo Larrea.'),
    I('e09', L, 'salon_neptuno_1989', 'Verano de 1989: una máquina recreativa que adivinaba',
      'VERANO DE 1989. UNA MÁQUINA QUE ADIVINABA TU ELECCIÓN', ['1989.'],
      [P('paseo', dur=4.0), P('oraculo', 'Un duro por pregunta. Cara o cruz, fresa o limón.', pos=0.9),
       P({'sobres': {'abrir': 'LO SABÍA'}}, 'Y acertaba casi siempre.', pos=0.86)],
      'oraculo',
      'El Salón Neptuno, un mueble azul con estrellas pintadas a mano y una pantalla verde que te decía lo que ibas a elegir antes de que eligieras. «No elijas este libro».'),
    I('e10', L, 'la_finta', 'Intenta ganarle a la máquina cambiando de botón',
      'INTENTA GANARLE: CAMBIA DE BOTÓN EN EL ÚLTIMO SEGUNDO', ['GANARLE:'],
      [P('oraculo', dur=4.0), P(PANT('A  ó  B', '', '¿SEGURO?'), 'Los críos del paseo lo llamaban «la finta».', pos=0.8),
       P({'marcador': {'yo': 0, 'oraculo': 3}}, 'Solo le ganaba una moneda lanzada al aire.', pos=0.78)],
      'oraculo',
      'Los críos del paseo intentaban ganarle a ORÁCULO cambiando de botón en el último segundo. Spoiler: no funcionaba. ¿Tú qué harías? 👇'),
    I('e11', L, 'no_adivina_decide', '«Esa máquina no adivina. Esa máquina decide»',
      'ESA MÁQUINA NO ADIVINA. ESA MÁQUINA DECIDE.', ['DECIDE.'],
      [P('oraculo', dur=4.0), P('paseo', '«Esa máquina no adivina, sobrino. Esa máquina decide.»', pos=0.82),
       P(PANT('YO NO ADIVINO.', 'CALCULO.'), 'Que desde fuera parezca lo mismo no es culpa suya.', pos=0.8)],
      'oraculo',
      'Ramón, el dueño del salón, lo vio antes que nadie. «No elijas este libro» va de cuánto de lo que elegimos es de verdad elección nuestra.'),
    I('e12', L, 'venian_a_descansar', 'La gente no venía a saber. Venía a descansar.',
      'LA GENTE NO VENÍA A SABER. VENÍA A DESCANSAR.', ['DESCANSAR.'],
      [P('contador', dur=4.5), P('paseo', 'Preguntaban si operarse, si perdonar, si vender el piso.', pos=0.82),
       P('oraculo', 'Una señora pagó cinco preguntas solo para que alguien decidiera por ella una tarde.', pos=0.9)],
      'contador',
      '1.213 sesiones y un 94,1 % de aciertos en la temporada del 89. Pero ORÁCULO descubrió algo más: la gente no venía a saber. Venía a descansar.'),
    I('e13', L, 'el_orden_importa', 'El orden de las opciones cambia lo que eliges',
      '¿EL PRIMERO O EL ÚLTIMO? EL ORDEN TAMBIÉN ELIGE POR TI', ['ORDEN'],
      [P(PANT('A, B, C o D', '', 'ELIGE UNO.'), dur=3.5),
       P(PANT('¿Y SI TE LOS', 'DOY EN OTRO', 'ORDEN?'), 'En una cata, el orden cambió cuál preferían (Mantonakis y otros, 2009).', pos=0.8),
       P('oraculo', 'ORÁCULO sabe en qué orden preguntarte.', pos=0.9)],
      PANT('A, B, C o D', '', 'ELIGE UNO.'),
      'Hasta el orden en que te dan las opciones influye en lo que eliges (Mantonakis y otros, 2009). «No elijas este libro» acaba con consejos prácticos para que no decidan por ti.'),
    I('e14', L, 'yo_no_pregunto_a_maquinas', '«Yo no le pregunto a las máquinas»',
      'EN TODO EL SALÓN, SOLO UNA PERSONA NO LE PREGUNTABA NADA', ['NADA'],
      [P('paseo', dur=4.0), P('oraculo', 'Marta, la de la cabina de cambio. Se sabía las mareas de memoria.', pos=0.9),
       P(PANT('«YO NO LE', 'PREGUNTO A', 'LAS MÁQUINAS.»'), dur=3.6)],
      'paseo',
      'Marta, 18 años, la cabina de cambio del Salón Neptuno y una frase: «Yo no le pregunto a las máquinas». ¿Tú le preguntarías? 👇 «No elijas este libro».'),
    I('e15', L, 'quien_escribe_opciones', 'Antes de elegir, pregúntate quién escribió las opciones',
      'ANTES DE ELEGIR, PREGÚNTATE QUIÉN ESCRIBIÓ LAS OPCIONES', ['OPCIONES'],
      [P(PANT('¿QUIÉN ESCRIBIÓ', 'LAS OPCIONES?', '¿EN QUÉ ORDEN?', '¿CON QUÉ PALABRAS?'), dur=5.0),
       P(PANT('¿QUÉ PASA SI', 'NO HACES NADA?', '¿HAY PRISA?'), dur=4.0),
       P('oraculo', 'El libro acaba con estos consejos y los estudios reales que hay detrás.', pos=0.9)],
      PANT('¿QUIÉN ESCRIBIÓ', 'LAS OPCIONES?'),
      '«Tú no sabes lo que va a elegir la gente. Tú sabes cómo se lo has preguntado.» Una novela interactiva y, al final, un apéndice con los estudios y consejos para que no elijan por ti.'),
]


def main():
    ideas = json.load(open(IDEAS)); ya = {i['id'] for i in ideas}
    nuevas = [i for i in IDEAS_E if i['id'] not in ya]
    for i in nuevas: assert len(i['titulo']) <= 90, i['id']
    ideas += nuevas
    json.dump(ideas, open(IDEAS, 'w'), ensure_ascii=False, indent=1)
    print('añadidas', len(nuevas), 'total', len(ideas))


if __name__ == '__main__':
    main()
