"""Banco inicial de ideas de «Haz la cuenta» (`cuenta`). Solo las cifras y ejemplos de docs/cuenta.md, tal cual.
Sin desenlaces de los personajes ni soluciones de ejercicios. Añade a ideas.json las que falten."""
import json
from ideas_coleccion import P, IDEAS

L = 'cuenta'
HT = '#finanzaspersonales #ahorro #librosrecomendados #booktokespaña #libros'
TAGS = ['haz la cuenta', 'finanzas personales', 'ahorro', 'tomar decisiones', 'libros', 'teo larrea']
AVISO = 'Cifras ilustrativas del libro. No es asesoramiento financiero.'
COV = 'cubierta_k'
SERV = lambda lineas, c=-1: {'servilleta': {'lineas': lineas, 'circulo': c}}
CIFRA = lambda c, t, n='': {'cifra': {'cifra': c, 'texto': t, 'nota': n}}
LISTA = lambda items, titulo=None, ritmo=0.7: {'lista_k': {'items': items, 'titulo': titulo, 'ritmo': ritmo}}
COMP = lambda a, b, gana=None: {'comparar': {'a': a, 'b': b, 'gana': gana}}


def I(id_, slug, titulo, gancho, rojo, planos, portada, descripcion, musica=None):
    d = dict(id=id_, libro=L, slug=slug, titulo=titulo, gancho=gancho, rojo=rojo, planos=planos, portada=portada,
             descripcion=descripcion + '\n\n' + AVISO, hashtags=HT, tags_youtube=TAGS)
    if musica: d['musica'] = musica
    return d


IDEAS_K = [
    I('k01', 'cafe_de_cada_dia', '¿Cuánto te cuesta de verdad el café de cada día?', '¿CUÁNTO TE CUESTA EL CAFÉ DE CADA DÍA?', ['CAFÉ'],
      [P(SERV(['1,80 € × 220 días', '= 396 € al año'], 1), dur=4.6), P(CIFRA('396 €', 'al año, solo los días laborables'), dur=4.0),
       P(COV, 'No se trata de dejarlo. Se trata de saber cuánto pagas.', pos=0.88)],
      SERV(['1,80 € × 220 días', '= 396 € al año'], 1),
      '1,80 € cada día laborable × 220 días = 396 € al año. No se trata de dejar el café, sino de saber cuánto pagas y decidir si lo vale. Es una de las cuentas de bolsillo de «Haz la cuenta». ¿Cuál es tu gasto pequeño de cada día? 👇'),
    I('k02', 'tu_hora_real', '¿Cuánto ganas de verdad por hora?', '¿CUÁNTO GANAS DE VERDAD POR HORA?', ['HORA?'],
      [P({'calculadora': {'operacion': '1.600 ÷ 195', 'resultado': '8,20', 'unidad': '€ la hora real'}}, dur=5.0),
       P(CIFRA('110 h', 'de trabajo cuesta un móvil de 900 €', 'Con desplazamientos incluidos.'), dur=4.2),
       P(COV, 'Tu hora real cambia cómo miras cada compra.', pos=0.88)],
      {'calculadora': {'operacion': '1.600 ÷ 195', 'resultado': '8,20', 'unidad': '€ la hora real'}},
      '1.600 € al mes entre 195 horas reales (con desplazamientos) = 8,20 € la hora. Con ese número, un móvil de 900 € son unas 110 horas de trabajo. ¿Has calculado alguna vez tu hora real? 👇'),
    I('k03', 'coste_por_uso', 'Lo caro puede salir barato (si de verdad dura)', 'LO CARO PUEDE SALIR BARATO', ['BARATO'],
      [P(COMP(['Abrigo de 60 €', 'Dura un invierno'], ['Abrigo de 240 €', 'Dura cinco inviernos']), dur=4.2),
       P(COMP(['Abrigo de 60 €', '1 € por uso'], ['Abrigo de 240 €', '0,80 € por uso'], 'b'), dur=4.4),
       P(COV, '…si de verdad dura. Se llama coste por uso.', pos=0.88)],
      COMP(['Abrigo de 60 €', '1 € por uso'], ['Abrigo de 240 €', '0,80 € por uso'], 'b'),
      'Un abrigo de 60 € que dura un invierno sale a 1 € por uso; uno de 240 € que dura cinco inviernos sale a 0,80 €. Lo caro puede salir barato… si de verdad dura. Es el coste por uso, una de las 12 cuentas de bolsillo de «Haz la cuenta».'),
    I('k04', 'garantia_extendida', '¿Te compensa la garantía extendida? Haz la cuenta', '¿PAGAS LA GARANTÍA EXTENDIDA?', ['GARANTÍA'],
      [P(SERV(['10 % × 250 €', '= 25 € de media'], 1), dur=4.6), P(CIFRA('79 €', 'te cobran por la protección', 'Y de media vale 25 €.'), dur=4.2),
       P(COV, 'Antes de pagar, haz la cuenta.', pos=0.88)],
      SERV(['10 % × 250 €', '= 25 € de media'], 1),
      'Si una avería tiene un 10 % de probabilidad y repararla cuesta 250 €, la protección vale de media 25 €. Si te la cobran a 79 €, haz la cuenta. Es el valor esperado, explicado sin fórmulas en «Haz la cuenta».'),
    I('k05', 'horas_en_el_autobus', '147 horas al año en el autobús: casi cuatro semanas de trabajo', '147 HORAS AL AÑO EN EL AUTOBÚS', ['147'],
      [P(CIFRA('147 h', 'al año en el autobús de la facultad', 'Casi cuatro semanas laborales.'), dur=4.6),
       P(LISTA(['Sara, 21 años, Sevilla', 'Termina ADE', '¿Máster de 9.000 € o trabajar ya?']), dur=4.4),
       P(COV, 'El libro hace la cuenta con ella.', pos=0.88)],
      CIFRA('147 h', 'al año en el autobús'),
      'Sara calcula que pasa unas 147 horas al año en el autobús de la facultad, casi cuatro semanas laborales. Es uno de los cuatro personajes de «Haz la cuenta» (ficticios, cifras ilustrativas). ¿Cuántas horas pasas tú en el transporte? 👇'),
    I('k06', 'merece_una_cuenta', '3 preguntas para saber si una decisión merece una cuenta', '¿TU DECISIÓN MERECE UNA CUENTA?', ['CUENTA?'],
      [P(LISTA(['¿Es cara?', '¿Es difícil de deshacer?', '¿Se repite?'], '3 PREGUNTAS'), dur=5.0),
       P(SERV(['Si dices sí a una,', 'haz la cuenta.'], 1), dur=4.0), P(COV, 'Un lápiz, el reverso de un tique y cinco minutos.', pos=0.88)],
      LISTA(['¿Es cara?', '¿Es difícil de deshacer?', '¿Se repite?'], '3 PREGUNTAS'),
      'Tres preguntas para saber si una decisión merece una cuenta: ¿es cara?, ¿es difícil de deshacer?, ¿se repite? Si la respuesta es sí, saca el lápiz. «Haz la cuenta», de Teo Larrea.'),
    I('k07', 'metodo_cuenta', 'El método CUENTA: seis pasos para cualquier decisión', 'SEIS PASOS PARA CUALQUIER DECISIÓN', ['SEIS'],
      [P(LISTA(['Concreta', 'Une opciones', 'Estima', 'Numera', 'Trampas', 'Actúa'], 'MÉTODO CUENTA', 0.5), dur=5.5),
       P(COV, 'Basta con sumar, restar, multiplicar y un porcentaje.', pos=0.88)],
      LISTA(['Concreta', 'Une opciones', 'Estima', 'Numera', 'Trampas', 'Actúa'], 'MÉTODO CUENTA', 0.5),
      'Concreta, Une opciones, Estima, Numera, Trampas, Actúa. El método CUENTA convierte cualquier decisión en números aproximados y te enseña también lo que el número no ve. ¿Qué decisión llevas semanas dándole vueltas? 👇'),
    I('k08', 'alquilar_es_tirar_dinero', '«Alquilar es tirar el dinero». ¿Seguro?', '«ALQUILAR ES TIRAR EL DINERO». ¿SEGURO?', ['¿SEGURO?'],
      [P(COMP(['Comprar', 'Lo que todos dicen'], ['Seguir de alquiler', 'Lo que dicen los números']), dur=4.6),
       P(LISTA(['Javier y Nuria, Zaragoza', 'Dos hijos, de alquiler', '80.000 € ahorrados']), dur=4.4),
       P(COV, 'El libro hace la cuenta con ellos. Sin prejuicios.', pos=0.88)],
      COMP(['Comprar', 'Lo que todos dicen'], ['Seguir de alquiler', 'Lo que dicen los números']),
      'Javier y Nuria tienen dos hijos, viven de alquiler y han ahorrado 80.000 €. Todo el mundo les dice que alquilar es tirar el dinero. En «Haz la cuenta» lo comparan con números sencillos (personajes ficticios, cifras ilustrativas). ¿Tú qué harías? 👇'),
    I('k09', 'dos_ofertas', 'Dos ofertas de trabajo: una paga más, la otra te da tiempo', 'UNA PAGA MÁS. LA OTRA TE DA TIEMPO.', ['TIEMPO.'],
      [P(COMP(['Oferta A', 'Paga más'], ['Oferta B', 'Más tiempo libre']), dur=4.6),
       P(SERV(['¿Cuánto vale', 'tu tiempo libre?'], 1), dur=4.0),
       P(COV, 'Irene tiene una semana para contestar.', pos=0.88)],
      COMP(['Oferta A', 'Paga más'], ['Oferta B', 'Más tiempo libre']),
      'Irene, 29 años, tiene dos ofertas de trabajo: una paga más y la otra le da más tiempo. ¿Cómo se compara dinero con tiempo? «Haz la cuenta» lo resuelve paso a paso (personaje ficticio). ¿Cuál elegirías tú? 👇'),
    I('k10', 'no_decide_por_ti', 'La cuenta no decide por ti', 'LA CUENTA NO DECIDE POR TI', ['TI'],
      [P(SERV(['Lo que el número', 'no ve'], 1), dur=4.2), P(COV, 'Te enseña qué es lo que te cuesta decidir.', pos=0.88)],
      SERV(['Lo que el número', 'no ve'], 1),
      '«La cuenta no decide por ti: te enseña qué es lo que te cuesta decidir.» Cada capítulo de «Haz la cuenta» termina con «Lo que el número no ve»: la parte de la decisión que no cabe en un número.', musica='piano'),
    I('k11', 'lapiz_tique_cinco_minutos', 'Un lápiz, el reverso de un tique y cinco minutos', 'UN LÁPIZ, UN TIQUE Y 5 MINUTOS', ['5'],
      [P({'tique': {'items': [['Pan', '1,20'], ['Café', '1,80'], ['Fruta', '3,40']], 'total': '6,40', 'nota': 'haz la cuenta'}}, 'Así se toman mejor las decisiones grandes.', pos=0.15, dur=4.6),
       P(COV, 'Deja de decidir a ojo.', pos=0.88)],
      {'tique': {'items': [['Pan', '1,20'], ['Café', '1,80'], ['Fruta', '3,40']], 'total': '6,40'}},
      'No hace falta saber matemáticas: con un lápiz, el reverso de un tique y cinco minutos, cualquier decisión importante se ve de otra manera. «Haz la cuenta»: 29 capítulos, 87 ejercicios con solución y plantillas.'),
    I('k12', 'cuentas_de_bolsillo', '12 cuentas de bolsillo para la calculadora del móvil', '12 CUENTAS PARA LA CALCULADORA DEL MÓVIL', ['12'],
      [P(LISTA(['El coste por uso', 'Tu hora real', 'El valor esperado', 'La regla del 72', 'El coste total de una deuda', 'La matriz de decisión'], 'CUENTAS DE BOLSILLO', 0.55), dur=5.5),
       P(COV, 'Y seis más, en el libro.', pos=0.88)],
      LISTA(['El coste por uso', 'Tu hora real', 'El valor esperado'], 'CUENTAS DE BOLSILLO'),
      'El coste por uso, tu hora real, el valor esperado, la regla del 72, el coste total de una deuda, la matriz de decisión… 12 cuentas que se hacen con la calculadora del móvil. ¿Cuál te haría falta hoy? 👇'),
]


def main():
    ideas = json.load(open(IDEAS)); ya = {i['id'] for i in ideas}
    nuevas = [i for i in IDEAS_K if i['id'] not in ya]
    for i in nuevas: assert len(i['titulo']) <= 90, i['id']
    ideas += nuevas
    json.dump(ideas, open(IDEAS, 'w'), ensure_ascii=False, indent=1)
    print('añadidas', len(nuevas), 'total', len(ideas))


if __name__ == '__main__':
    main()
