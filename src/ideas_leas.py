"""Banco inicial de ideas de «No leas este libro» (`leas`). Solo usa la sección 5 de docs/coleccion.md:
nada de pistas del misterio (quién es R., horas, iniciales, la carta ni el final). Añade a ideas.json las que falten."""
import json
from ideas_coleccion import P, IDEAS

L = 'leas'
HT = '#booktok #booktokespaña #librosrecomendados #thrillerpsicologico #libros'
TAGS = ['no leas este libro', 'libros prohibidos', 'teo larrea', 'novela interactiva', 'booktok', 'thriller psicologico']
COV = {'cubierta': 'leas'}
VOZ = lambda *i: {'voces': {'cuales': list(i), 'ritmo': 0.9}}
SELLO = lambda t: {'sello': {'texto': t}}


def I(id_, slug, titulo, gancho, rojo, planos, portada, descripcion, musica=None):
    d = dict(id=id_, libro=L, slug=slug, titulo=titulo, gancho=gancho, rojo=rojo, planos=planos, portada=portada,
             descripcion=descripcion, hashtags=HT, tags_youtube=TAGS)
    if musica: d['musica'] = musica
    return d


IDEAS_L = [
    I('l01', 'no_nos_leas', 'No nos leas. Ya nos han leído.', 'NO NOS LEAS. YA NOS HAN LEÍDO.', ['LEÍDO.'],
      [P('carro', dur=4.0), P('voces', dur=5.5), P(COV, 'Libros prohibidos n.º 5. El último de la colección.', pos=0.9)],
      'carro',
      'Nochevieja de 2026. Una biblioteca cierra para siempre y, en el carro de los libros que se van a tirar, cuatro ejemplares gastados empiezan a hablar. «No leas este libro», de Teo Larrea: el cierre de la colección Libros prohibidos.'),
    I('l02', 'cuatro_narradores', 'Los cuatro narradores de Libros prohibidos hablan juntos por primera vez',
      'LOS 4 NARRADORES HABLAN JUNTOS POR PRIMERA VEZ', ['4'],
      [P('carro', dur=3.5), P('voces', dur=6.0), P('carro', 'Y no se ponen de acuerdo en nada.', pos=0.3)],
      'voces',
      'Un libro que lo recuerda todo, una cámara que fija lo que ve, un timador retirado y una máquina que calcula. En «No leas este libro» hablan juntos por primera vez. Se lee por separado y no destripa los anteriores. ¿Con cuál te quedas? 👇'),
    I('l03', 'las_razones_salen_solas', '¿Por qué elegiste eso? Tu respuesta llegó demasiado rápido',
      '¿POR QUÉ ELEGISTE ESO? RESPONDE RÁPIDO.', ['RÁPIDO.'],
      [P('ficha', dur=3.6), P('carro', 'Cuatro pares de medias idénticos. La gente elegía las de la derecha… y daba razones de calidad.', pos=0.3, dur=4.6),
       P(VOZ(3), 'Las razones salen solas. Ese es el problema.', pos=0.85, dur=4.0)],
      'ficha',
      'En el experimento de las medias (Nisbett y Wilson, 1977), la gente explicaba su elección con razones de calidad, aunque los pares eran idénticos y casi nadie mencionó la posición. En «No leas este libro» te pedimos tus razones… y luego hablamos de ellas.'),
    I('l04', 'diez_anios', '¿Cuánto has cambiado en 10 años? ¿Y cuánto cambiarás?',
      '¿CUÁNTO HAS CAMBIADO EN 10 AÑOS?', ['10'],
      [P(SELLO('2016'), 'Del 0 al 10: ¿cuánto has cambiado desde entonces?', pos=0.8, dur=4.0),
       P(SELLO('2036'), 'Y de aquí a diez años, ¿cuánto cambiarás? Casi todo el mundo pone un número más bajo.', pos=0.8, dur=4.5),
       P('carro', 'Se llama ilusión del fin de la historia (Quoidbach, Gilbert y Wilson, 2013).', pos=0.3)],
      SELLO('2016'),
      'En un estudio con más de 19.000 personas de 18 a 68 años, la gente predecía para los diez años siguientes menos cambio del que contaban haber vivido las personas una década mayores (Quoidbach, Gilbert y Wilson, 2013). ¿Qué dos números has puesto? 👇'),
    I('l05', 'efecto_foco', '¿Cuánta gente crees que se fijó en tu mancha?', '¿CUÁNTA GENTE SE FIJÓ EN TU MANCHA?', ['MANCHA?'],
      [P('carro', dur=3.6), P(VOZ(1), 'Creían que se fijaría la mitad de la sala. Se fijó una cuarta parte.', pos=0.85, dur=4.6),
       P(COV, 'Se llama efecto foco. Y en este libro importa mucho.', pos=0.9)],
      'carro',
      'En el experimento de la camiseta (Gilovich, Medvec y Savitsky, 2000), quienes la llevaban creían que se fijaría más o menos la mitad de la sala; se fijó una cuarta parte. Casi nadie te mira tanto como crees. ¿Y tú cuánto habrías dicho? 👇'),
    I('l06', 'hasta_ahora', 'Termina la frase: «Yo no sirvo para…»', 'TERMINA LA FRASE: «YO NO SIRVO PARA…»', ['SIRVO'],
      [P('ficha', 'Piensa en tu frase de siempre.', pos=0.17, dur=3.8), P(SELLO('HASTA AHORA'), 'Ahora ponle delante dos palabras.', pos=0.8, dur=4.0),
       P(COV, 'Deja de ser un retrato. Vuelve a ser un capítulo.', pos=0.9)],
      'ficha',
      'Hay frases sobre nosotros que repetimos tanto que parecen la hora. El psicólogo Dan McAdams lo llama identidad narrativa (2001): construimos por dentro una historia de quiénes somos. Prueba a ponerle «hasta ahora» delante. ¿Cuál es la tuya? 👇', musica='piano'),
    I('l07', 'mentira_una_vez', 'Esta noche voy a mentir una vez. ¿Me pillarás?', 'ESTA NOCHE VOY A MENTIR UNA VEZ', ['UNA'],
      [P(VOZ(2), dur=4.0), P('carro', 'Lo dice Julián, uno de los cuatro narradores.', pos=0.3), P(COV, 'Una sola vez. ¿La pillarías?', pos=0.9)],
      VOZ(2),
      'Julián, el timador retirado de «No creas este libro», avisa: esta noche mentirá una vez. Solo una. En «No leas este libro» los cuatro narradores de la colección hablan juntos y tú decides a quién crees. 👇'),
    I('l08', 'nochevieja_biblioteca', 'Nochevieja. Una biblioteca cierra para siempre.', 'NOCHEVIEJA. UNA BIBLIOTECA CIERRA PARA SIEMPRE.', ['SIEMPRE.'],
      [P('carro', dur=4.0), P(SELLO('31 DIC 2026'), 'Las estanterías ya están vacías.', pos=0.8),
       P('ficha', 'Solo quedan cuatro libros en el carro. Y una ficha por libro.', pos=0.17), P(COV, dur=3.0)],
      'carro',
      'La Biblioteca Municipal de Valdecierva (ciudad inventada) cierra en Nochevieja. En el carro de expurgo quedan cuatro libros gastados, con esquinas dobladas y un aro de café. Tú tienes las fichas. «No leas este libro», de Teo Larrea.', musica='ambiente'),
    I('l09', 'mismo_ultimo_lector', 'Cuatro libros. Un mismo último lector.', 'CUATRO LIBROS. UN MISMO ÚLTIMO LECTOR.', ['LECTOR.'],
      [P('carro', dur=3.8), P('ficha', 'El socio 0417. Lo llaman «R.».', pos=0.17), P('voces', 'Cada voz hace su retrato. Ninguno coincide.', pos=0.85, dur=5.0),
       P(COV, '¿A quién creerías tú?', pos=0.9)],
      'ficha',
      'Los cuatro libros del carro tuvieron el mismo último lector, el socio 0417. Se los llevó uno detrás de otro y dejó dentro del último una carta sin enviar. Cada narrador tiene su retrato de quién era. Tú tienes las fichas. 👇'),
    I('l10', 'retrato_pintor', 'Un retrato siempre se parece un poco al pintor', 'UN RETRATO SIEMPRE SE PARECE AL PINTOR', ['PINTOR'],
      [P('voces', dur=5.5), P('carro', 'Con muy pocas pistas, cada uno ve en los demás su propio oficio.', pos=0.3),
       P(COV, '«Nadie es una sola historia.»', pos=0.9)],
      'voces',
      'Un libro sobre la memoria ve olvidos. Una cámara ve miradas. Un timador ve mentiras. Una máquina de elegir ve indecisión. ¿Y tú qué ves en los demás? «No leas este libro», de Teo Larrea.'),
    I('l11', 'donde_lo_abren', 'Un libro siempre está donde lo abren', 'UN LIBRO SIEMPRE ESTÁ DONDE LO ABREN', ['ABREN'],
      [P('ficha', dur=3.8), P('carro', 'No te ven. No te oyen. Pero te hablan.', pos=0.3), P(COV, 'Funciona igual en papel y en Kindle.', pos=0.9)],
      'ficha',
      'Novela interactiva en segunda persona: 125 fragmentos numerados, decisiones y un libro que recuerda lo que eliges. No hace falta escribir nada. Libros prohibidos n.º 5.'),
    I('l12', 'coleccion_completa', '5 libros que te prohíben algo', '5 LIBROS QUE TE PROHÍBEN ALGO', ['5'],
      [P({'cubierta': 'abras'}, 'Abrir', pos=0.9, dur=2.2), P({'cubierta': 'mires'}, 'Mirar', pos=0.9, dur=2.2),
       P({'cubierta': 'creas'}, 'Creer', pos=0.9, dur=2.2), P({'cubierta': 'elijas'}, 'Elegir', pos=0.9, dur=2.2),
       P(COV, 'Y leer.', pos=0.9, dur=2.6)],
      COV,
      'La colección Libros prohibidos ya está completa: «No abras», «No mires», «No creas», «No elijas» y «No leas este libro». Novelas interactivas que se leen por separado. ¿Cuál desobedeces primero? 👇'),
]


def main():
    ideas = json.load(open(IDEAS)); ya = {i['id'] for i in ideas}
    nuevas = [i for i in IDEAS_L if i['id'] not in ya]
    for i in nuevas: assert len(i['titulo']) <= 90, i['id']
    ideas += nuevas
    json.dump(ideas, open(IDEAS, 'w'), ensure_ascii=False, indent=1)
    print('añadidas', len(nuevas), 'total', len(ideas))


if __name__ == '__main__':
    main()
