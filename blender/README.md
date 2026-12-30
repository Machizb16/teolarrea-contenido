# Estilo realista (Blender): estado y pasos

Decisión del autor (28/12/2026): **todos** los vídeos deben llevar este estilo.

## Cómo funciona
- `escena.py`: escena 3D de cada libro (mesa, objetos propios, luz y cubierta real). Cámara `a` = el libro; cámara `b` = detalle de los objetos.
- `render_todo.sh CARPETA [libros...]`: renderiza los 11 fotogramas clave de cada toma. Se salta los que ya existen, así que se puede parar y seguir.
- `montar_toma.py CARPETA LIBRO CAM`: crea `assets/tomas/LIBRO_CAM.mp4` (10 s).
- `src/tomas.py`: usa las tomas en los vídeos (fondos, tarjetas, rótulos, cierre y miniatura). Un libro cambia solo al estilo nuevo cuando existen sus DOS tomas (`_a` y `_b`); mientras tanto sale con el de siempre.
- La tarea diaria NO renderiza nada con Blender: solo reutiliza las tomas.

## Estado
| Libro | a | b |
|---|---|---|
| nosotros, nadie, abras, mires, creas, elijas, leas, hiper, cuenta, tequiero | hecha | hecha |

Terminado el 29/12/2026: las 20 tomas están en `assets/tomas/` y se ha probado un vídeo por libro (las ideas de prueba no se han marcado como usadas).

## Para rehacer una toma (65-75 s por fotograma en `a`, 30-35 s en `b`, con 2 núcleos)
1. `pip install --break-system-packages bpy opencv-python-headless`
2. En segundo plano: `./blender/render_todo.sh /tmp/k LIBRO` (hace la `a` y la `b`).
3. `python3 blender/montar_toma.py /tmp/k LIBRO a` y `... b`.
4. Prueba: `TRABAJO=/tmp/prueba python3 src/diario.py --ids ID`. No generes muchas ideas en la misma orden: con 9 seguidas se agotó la memoria (8 GB); de dos en dos va bien. Para repetir una idea ya generada, añade `FORCE=1`; si no, se reutiliza el vídeo anterior.

## Segunda fase (solo si el autor la pide)
Objetos en movimiento (hilo, foto que cae, vapor, llama), textos en notas de papel dentro de la escena, 4 o 5 planos por vídeo y efectos de sonido. Personas y manos realistas no quedan creíbles en Blender; por eso los personajes son muñecos de estilo stop motion.

## Notas
- `assets/cubiertas/nadie.jpg` está recompuesta con la ilustración original; cámbiala si el autor pasa el archivo de la portada. `hiper.jpg` sale de una captura de 578 px; mejor un original más grande.

## Situaciones con personajes
- `muneco.py`: el muñeco articulado (`Muneco(...)` y `pose(...)`) y la utilería. `escenas.py`: las 11 situaciones, con dos cámaras cada una.
- Prueba rápida: `python3 blender/escenas.py /tmp/p cena a 324 576 10 4,12` (unos 10 s por fotograma).
- Toma completa: `python3 blender/escenas.py /tmp/t cena a 608 1080 12` (20 fotogramas, unos 30 s cada uno con 4 a la vez). Se salta los que ya existen.
- Al terminar: `python3 blender/escenas.py /tmp/t montar` crea `assets/situaciones/<escena>_<cam>.mp4`. Si cambias el encuadre, ajusta `QUIEN` en `src/personajes.py`.
