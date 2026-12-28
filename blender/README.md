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
| nosotros | hecha | hecha |
| nadie | hecha | falta |
| abras, mires, creas, elijas, leas, hiper, cuenta, tequiero | falta | falta |

## Para terminar (unas 2,5 h de render con 2 núcleos: 65-75 s por fotograma en `a`, 30-35 s en `b`)
1. `pip install --break-system-packages bpy opencv-python-headless`
2. Lanza en segundo plano `./blender/render_todo.sh /tmp/k abras mires creas elijas leas hiper cuenta tequiero` y, para `nadie`, solo la b:
   `python3 blender/escena.py nadie b 810 1440 14 0,12,24,36,48,60,72,84,96,108,120 /tmp/k/nadie_b_`
   Espera con `sleep` largos, mirando poco, para gastar menos. No hace falta tocar las escenas: ya están revisadas en baja calidad.
3. `python3 blender/montar_toma.py /tmp/k LIBRO a` y `... b` por cada libro.
4. Genera una idea de prueba por libro con `TRABAJO=/tmp/prueba python3 src/diario.py --ids ...`, mira una hoja de fotogramas y corrige solo lo que esté mal.
5. Actualiza esta tabla, haz commit y push. No marques las ideas de prueba como usadas.

## Segunda fase (solo si el autor la pide)
Objetos en movimiento (hilo, foto que cae, vapor, llama), textos en notas de papel dentro de la escena, 4 o 5 planos por vídeo y efectos de sonido. Personas y manos no quedan creíbles en Blender.

## Notas
- `assets/cubiertas/nadie.jpg` está recompuesta con la ilustración original; cámbiala si el autor pasa el archivo de la portada. `hiper.jpg` sale de una captura de 578 px; mejor un original más grande.
