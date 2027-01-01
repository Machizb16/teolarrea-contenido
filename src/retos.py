"""Retos entre espectadores. Cada vídeo termina con uno, dicho por un muñeco del libro.

Una idea puede traer el suyo (`"reto": "…"`); si no, se usa el siguiente sin gastar de su libro (estado.json, `retos`).
Normas: menos de 90 letras, se contesta en un comentario o etiquetando a alguien, sin premios, sin nada peligroso y sin revelar tramas.
"""
ESCENA = dict(nadie='walter', abras='lector', mires='familia', creas='forastero', elijas='oraculo', leas='carro', hiper='cena', cuenta='autobus', tequiero='ines', nosotros='pareja')
VOZ = dict(nadie='walter.walter', abras='lector.ella', mires='familia.luis', creas='forastero.ines', elijas='oraculo.oraculo', leas='carro.julian', hiper='cena.ella', cuenta='autobus.sara', tequiero='ines.ella', nosotros='pareja.a')
CIERRES = ['Sígueme. Mañana, otro reto.', 'Sígueme y mañana lo intentas otra vez.', 'Te leo en comentarios. Y sígueme, que mañana hay más.']
RETOS = {
    'nadie': ['Mira por la ventana. Escribe el color del primer coche que veas. ¿Cuál se repite más?', 'Escribe tu secreto con tres emojis. El siguiente que pase, que lo adivine.',
              'Etiqueta a quien no sabe guardar un secreto. Tiene un día para defenderse.', '¿Guardarías un secreto toda la vida a cambio de una casa? Sí o no. Convence al de arriba.',
              '¿Qué fue lo último que escribiste a lápiz? A ver quién tiene la respuesta más rara.', 'Deja aquí una frase sin terminar. El siguiente que pase, que la termine.',
              'Reta a alguien: un día entero sin decir una mentira. ¿Quién cae antes?', '¿Qué objeto guardas sin saber por qué? Escríbelo y mira el del siguiente.'],
    'abras': ['Escribe la primera frase de una historia. El siguiente la continúa. Solo una frase.', 'Etiqueta a quien haría justo lo que le prohíben. Que lo niegue, si puede.',
              'Escribe un comentario sin usar la letra A. Si se te escapa, pierdes.', 'Coge el libro que tengas más cerca. Página veinte, primera frase. Escríbela aquí.',
              '¿Abrirías un libro que te pide que no lo abras? Sí o no. Convence al de arriba.', 'Cuenta una historia de miedo en cinco palabras. ¿Quién puede con menos?',
              'Puerta izquierda o puerta derecha. Elige, y que el de abajo diga qué hay detrás.', 'Reta a alguien a no mirar atrás en todo el vídeo. Seguro que pierde.'],
    'mires': ['Abre tu galería, foto número diez. Descríbela con tres emojis. Que otro la adivine.', 'Etiqueta a quien siempre sale con los ojos cerrados en las fotos.',
              '¿Quién hace siempre la foto y nunca sale? Etiquétalo, que hoy le toca.', 'Reta a tu familia a repetir una foto antigua. Mismo sitio y misma postura.',
              '¿Cuántas velas había en la mesa? Contesta sin volver atrás.', 'Describe a tu familia con una sola palabra. El de abajo, que adivine por qué.',
              '¿Qué año volverías a fotografiar? Escríbelo y busca a alguien con el mismo.', 'Mira a tu alrededor diez segundos y cierra los ojos. ¿Cuántos detalles recuerdas?'],
    'creas': ['Escribe dos verdades y una mentira. El siguiente, que encuentre la mentira.', 'Etiqueta a quien se lo cree todo. Con cariño.',
              'Un dato que parezca mentira y sea verdad. Venga, sorpréndeme.', '¿Cuál es la excusa más tonta que te has creído?', 'Responde al comentario de arriba: ¿te lo crees o no te lo crees?',
              'Reta a alguien a decirte tres cosas muy serio. Tú dices cuál es falsa.', '¿Se te nota cuando mientes? Pregúntaselo a alguien y escribe qué te dice.', 'Cuéntame una mentira tan buena que me la crea. Solo tienes una frase.'],
    'elijas': ['Piensa un número del uno al diez y escríbelo. ¿Coincides con el de arriba?', 'Pon dos opciones imposibles. El siguiente tiene que elegir.', 'Etiqueta a quien tarda una hora en elegir qué cenar.',
               'Cara o cruz. Escríbelo antes de pensarlo. El de abajo, lo contrario.', 'Playa o montaña. Solo una palabra. No vale decir las dos.', 'Adivina qué va a contestar el siguiente: sí o no.',
               'Reta a alguien a contestar sin pensar: ¿perro, gato o ninguno?', 'Fresa o limón. Tienes dos segundos. ¿Qué bando gana?'],
    'leas': ['Di tu libro favorito solo con emojis. El siguiente, que lo adivine.', 'Etiqueta a quien tiene un libro tuyo desde hace años. Hoy lo devuelve.', '¿Doblas la esquina o usas marcapáginas? Elige bando y defiéndelo.',
             'Reta a alguien a leer diez páginas hoy. El primero que acabe, que lo escriba aquí.', 'El último libro que dejaste a medias. Confiesa. Aquí nadie juzga.',
             'Recomienda un libro con tres palabras. El de abajo dice si lo leería.', '¿Qué libro salvarías de una biblioteca que cierra? Solo vale uno.', '¿Cuál es el libro más gastado de tu casa? Se admiten manchas de café.'],
    'hiper': ['Mira cuántas veces has desbloqueado hoy el móvil. Escribe el número. Sin trampas.', 'Reta a alguien: una hora sin mirar el móvil. Al volver, contadlo aquí.', 'Etiqueta a la persona con la que cenarías sin móvil. Que elija sitio.',
              'Apaga una notificación ahora mismo. ¿Cuál has quitado?', 'Adivina tu tiempo de pantalla de ayer. Luego míralo. ¿Te has acercado?', '¿Qué harías con una hora más al día? Escríbelo y hazlo hoy diez minutos.',
              'Deja el cargador fuera del dormitorio una noche. Mañana nos cuentas.', 'Reto de esta noche: cena con los móviles en otra habitación. ¿Quién aguanta?'],
    'cuenta': ['Adivina cuánto gastas en cafés al mes. Luego haz la cuenta. ¿Te has acercado?', 'Etiqueta a quien siempre calcula a ojo y nunca acierta.', '¿Reparar o comprar nuevo? Pon un ejemplo y que el siguiente decida.',
               'Di algo que compraste y usaste una sola vez. ¿Quién tiene lo más absurdo?', 'Reta a alguien a calcular sin móvil la cuenta de la próxima cena.', '¿Cuánto pagarías por una hora libre? Escribe la cifra y mira la del siguiente.',
               'Coge el último tique que tengas. ¿Qué no volverías a comprar?', '¿Máster o trabajar ya? Elige y convence al de arriba con una sola frase.'],
    'tequiero': ['¿Qué señal te haría desconfiar? Escríbela. Puede servirle a otra persona.', '¿Enviarías dinero a alguien a quien nunca has visto? Sí o no, y por qué.', 'Habla hoy de esto con alguien de tu familia. Dos minutos. ¿Lo harás?',
                 'Reta a un amigo a decir tres señales de alarma. ¿Cuántas sabe?', 'Etiqueta a quien siempre te dice «ten cuidado». Hoy le das las gracias.', '¿Cuánto tardarías en pedir una videollamada? Un día, una semana, un mes…',
                 '¿Qué es lo primero que le preguntarías a alguien que acabas de conocer?', 'Manda este vídeo a quien esté hablando con alguien que aún no conoce en persona.'],
    'nosotros': ['Contad hasta tres y decid la comida favorita del otro. ¿Habéis acertado?', '¿De qué color tiene los ojos? Sin mirar. Ahora, comprobadlo.', 'Escribid cada uno vuestra primera cita en tres palabras. ¿Son las mismas?',
                 'Reto de esta noche: diez minutos de preguntas sin móvil. ¿Quién empieza?', 'Di una manía de tu pareja con un solo emoji. Que la adivine.', 'Mándaselo a la otra persona. Tiene diez minutos para contestar.',
                 '¿Quién tarda más en arreglarse? Etiqueta. Sin excusas.', '¿Quién dijo «te quiero» primero? Contestad los dos a la vez.'],
}


def reto(idea, estado):
    """El reto de la idea o el siguiente sin gastar de su libro (al acabarse, vuelve a empezar)."""
    if idea.get('reto'): return idea['reto']
    R = RETOS[idea.get('libro', 'nadie')]; g = estado.get('retos', []); return min(R, key=lambda t: (g.count(t), R.index(t)))
