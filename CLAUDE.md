# Contenido diario de Teo Larrea: procedimiento

Este repositorio genera cada día **2 piezas de vídeo vertical** para promocionar los libros de Teo Larrea. Cada día se eligen al azar **dos libros distintos** entre diez: «Nadie se va del todo» (`nadie`); los cinco de la colección Libros prohibidos: «No abras este libro» (`abras`), «No mires este libro» (`mires`), «No creas este libro» (`creas`), «No elijas este libro» (`elijas`) y «No leas este libro» (`leas`); el ensayo «Cómo sobrevivir emocionalmente a la era de la hiperconexión» (`hiper`), el práctico «Haz la cuenta» (`cuenta`) el thriller «Te quiero, envíame dinero» (`tequiero`, colección Crímenes de hoy · 1) y el libro-juego para parejas «Expediente Nosotros» (`nosotros`, ya a la venta). Cada pieza se deja como **BORRADOR en Buffer** para TikTok (subido con Zapier) y como **vídeo PRIVADO en YouTube** (subido con Zapier) para YouTube Shorts. **Nunca publiques nada directamente**: el autor revisa y publica a mano.

## Datos fijos
- **Buffer (por Zapier):** organización `6b00e2681362765e2282a51e`, canal TikTok `6b00e2d0ece6dfde5f3c1b2e`. Los borradores no tienen límite mensual.
- **Metricool:** blogId `7495260`, zona horaria `Europe/Madrid`. Solo es la alternativa si fallan Buffer o Zapier.
- **Zapier:** app YouTube (`YouTubeV4CLIAPI`), acción `upload_video`. El plan gratuito permite 5 subidas al día y 100 tareas al mes.
- **Repositorio:** `Machizb16/teolarrea-contenido`. Rama `main` para el código, las ideas y el estado; rama `media` para los vídeos del día, que se sobrescribe en cada ejecución.
- **Fichas y reglas de spoilers:** `docs/libro.md` («Nadie se va del todo») y `docs/coleccion.md` (los de la colección) y `docs/hiper.md` (el ensayo sobre la hiperconexión) y `docs/cuenta.md` («Haz la cuenta») y `docs/tequiero.md` («Te quiero, envíame dinero») y `docs/nosotros.md` («Expediente Nosotros»). Lee la que corresponda antes de crear ideas nuevas y usa SOLO lo que pone en ella.

## Pasos de cada ejecución
1. Ejecuta `bash scripts/setup.sh`.
2. Ejecuta `TRABAJO=/tmp/teolarrea python3 src/diario.py --n 2`. Tarda unos 4 minutos y escribe `/tmp/teolarrea/salida/<fecha>/manifest.json`.
   - Elige solo los libros y las ideas. Al final imprime cuántas ideas quedan sin usar de cada libro.
   - También elige solo la música (`src/musica.py`: cine, piano, pulso, lofi, pizzicato o ambiente) y el formato de cada pieza (gancho en franja oscura, franja roja o palabra a palabra; texto en cursiva, mayúsculas o máquina de escribir; transiciones por fundido, corte o zoom), distintos entre las dos piezas del día. Quedan anotados en el manifest (`musica`, `formato`).
   - La primera vez que sale un libro de la colección, también genera sus escenas de cierre (es normal que tarde algo más).
   - Si responde «NO QUEDAN IDEAS», haz antes el paso 7 y repite este paso.
3. Ejecuta `bash scripts/publicar_media.sh /tmp/teolarrea/salida/<fecha>`. Devuelve `BASE_URL`.
   - Comprueba con `curl -sI` que `BASE_URL/<archivo>.mp4` responde 200.
   - El script también publica `feed.xml` (RSS de los vídeos del día). Ahora no se usa; no hagas nada con él.
4. Por cada pieza del manifest:
   **a) TikTok: BORRADOR en Buffer con Zapier.** Llama a `execute_zapier_write_action` con `selected_api: "BufferCLIAPI"`, `action: "update"` (Add to Queue) y estos `params`:
     - `organizationId: "6b00e2681362765e2282a51e"` · `channelId: "6b00e2d0ece6dfde5f3c1b2e"` (teolarreabooks TikTok)
     - `method: "draft"` (OBLIGATORIO: se guarda como borrador, no se publica) · `attachment: "video"`
     - `text`: el campo `texto` del manifest
     - `dynamic_properties: {"video": "BASE_URL/<id>_<slug>.mp4", "scheduling_type": "direct"}`
   - Si Buffer falla, crea en su lugar un borrador de TikTok en Metricool con `createScheduledPost` y dilo en el resumen:
     - **date / publicationDate:** la primera pieza para mañana a las 13:00 y la segunda a las 20:00, hora de Madrid.
     - **info:** `draft: true` (OBLIGATORIO), `autoPublish: true`, `media: [BASE_URL/<id>_<slug>.mp4]`, `videoThumbnailUrl: BASE_URL/<id>_<slug>.jpg`, `providers: [{"network":"tiktok"}]`, `text`: `texto`, `tiktokData`: `{"privacyOption":"PUBLIC_TO_EVERYONE","commercialContentOwnBrand":true,"commercialContentThirdParty":false,"title":<titulo_tiktok>,"isAigc":true,"autoAddMusic":false,"disableComment":false,"disableDuet":false,"disableStitch":false,"photoCoverIndex":0}` y el resto de campos por defecto (`descendants: []`, `smartLinkData: {"ids": []}`, etc.).

   **b) YouTube Shorts: vídeo PRIVADO con Zapier.** Llama a `execute_zapier_write_action` con `selected_api: "YouTubeV4CLIAPI"`, `action: "upload_video"` y estos `params`:
     - `title`: `titulo_youtube` · `description`: `texto` · `tags`: `tags_youtube`
     - `video`: `BASE_URL/<id>_<slug>.mp4` · `thumbnail`: `BASE_URL/<id>_<slug>.jpg`
     - `privacy_status: "private"` (OBLIGATORIO: el autor lo pasa a público a mano) · `made_for_kids: false` · `notify_subscribers: false`
     - `default_language: "es"` · `default_audio_language: "es"`
     - Apunta el enlace del vídeo que devuelva (`https://youtu.be/<id>`).
   - Si Zapier falla (sin conexión, cuota o error), crea en su lugar un borrador de YouTube en Metricool como en a), con `providers: [{"network":"youtube"}]` y `youtubeData`: `{"title":<titulo_youtube>,"type":"short","privacy":"public","tags":<tags_youtube>,"category":"ENTERTAINMENT","madeForKids":false,"isAiGeneratedContent":true}`, y dilo en el resumen.
   - Si Metricool también da un error, NO publiques nada por otra vía: anótalo en el resumen.
5. Cuando estén creados los borradores y los vídeos privados, ejecuta `python3 src/diario.py --marcar <id1> <id2>`. Después haz commit de `estado.json` en `main` y súbelo con `git push`.
6. **Resumen final** para el autor, en español y breve: el libro, el título y la música de cada pieza, si cada borrador de TikTok quedó en Buffer (o en Metricool, con su `plannerUrl`), el enlace de cada vídeo privado de YouTube e ideas que quedan sin usar de cada libro. Si a algún libro le quedan menos de 4, avisa de que el paso 7 ya se ha hecho o se hará.
7. **Ampliar ideas**, solo para los libros a los que les queden menos de 4 sin usar (el paso 2 los marca con «AMPLIAR»):
   - Añade 10 ideas nuevas de ese libro a `ideas.json`, siguiendo el formato de las existentes del mismo libro y las reglas de su ficha.
   - Ids consecutivos: `nXX` para Nadie, `aXX` para No abras, `mXX` para No mires, `cXX` para No creas, `eXX` para No elijas, `lXX` para No leas, `hXX` para Cómo sobrevivir, `kXX` para Haz la cuenta `tXX` para Te quiero, envíame dinero y `xXX` para Expediente Nosotros. Todas menos las de Nadie llevan el campo `"libro"` (`abras`, `mires`, `creas`, `elijas`, `leas`, `hiper`, `cuenta`, `tequiero` o `nosotros`).
   - No repitas ganchos ya usados y alterna los fondos.
   - Fondos de «Nadie se va del todo»:
     - `walter_front`, `walter_face`, `walter_prof`
     - `garage_shelf`, `garage_window`, `garage_wide`
     - `kenn`, `ghost`, `desert`, `lights`, `headlights`, `dossier`, `radar`, `card`, `hangar_door`
     - `{"clock":[h,m]}`
     - `{"notebook":["línea", ...]}` (máximo 3 líneas cortas)
     - `{"sketch":N, "zoom":[z0,z1], "centro":[[x,y],[x,y]], "luz":[[x,y],[x,y]]}` con N de 0 a 8. Bocetos: 0 calle con coche gris · 1 plano del taller · 2 tira de metal · 3 mapa de Groom Lake · 4 A-12 · 5 hangar 7 y su raíl · 6 luces sobre la sierra · 7 la pieza · 8 calle en 1986. El boceto 9 no está disponible.
   - Fondos de la colección (ver `src/coleccion.py` y los ejemplos de `ideas.json`):
     - No abras: `faro`, `tipos`, `llave_carta`, `{"pagina":{"notas":["nota corta", ...]}}` (máximo 3), `{"numeros":{}}` o `{"numeros":{"resaltar":N,"desde":s}}`, `{"palabras":[12 palabras]}`
     - No mires: `camara`, `{"camara":{"cuenta":10}}`, `telefono`, `cuenta_atras`, `{"foto":{"anio":AAAA}}`, `{"foto":{"anio":AAAA,"cambio":C}}` con C en `estrella`, `lampara`, `cuadro`, `vela` o `cortina`; `{"foto":{"anio":AAAA,"cuenta":10}}`. No uses nunca el año 1996 en una foto.
     - No creas: `sobre`, `pueblo`, `anuncio`, `{"telegrama":["LÍNEA STOP", ...]}`, `{"rayas":N}`, `{"mentirometro":{"frases":[3 frases],"mentira":i,"desde":5.0}}`
     - No elijas: `oraculo`, `paseo`, `contador`, `{"marcador":{"yo":N,"oraculo":N}}`, `{"pantalla":{"lineas":["LÍNEA", ...], "cuenta":10, "y0":0.36}}` (pantalla verde, máximo unas 18 letras por línea), `{"puertas":{"etiquetas":["A","B"]}}`, `{"sobres":{"etiquetas":["A","B","C"]}}` o `{"sobres":{"abrir":"LO SABÍA"}}`. Imágenes del autor, sin texto encima: `{"imagen":"elijas/N"}` con N en `01_arranque`, `02_sobre` (para cerrar un reto), `03_marcador`, `04_tres_preguntas`, `05_dos_puertas`, `06_cuenta_atras`, `07_tres_sobres`, `08_contador`, `09_pregunta_libre` y `10_estrellas`; nunca como primer plano. Texto: unos 0.8 sobre `pantalla`, `marcador` y `contador`; 0.9 sobre `oraculo`; 0.88 sobre `puertas`; 0.82 sobre `paseo`; 0.3 sobre `sobres`. Como portada de la idea usa `pantalla` con `"y0":0.52`.
     - Cómo sobrevivir (`hiper`, colores crema, verde y terracota; ver `src/hiper.py` y `src/ideas_hiper.py`): `interruptor` (pasa de ON a OFF), `movil` (avisos que no paran), `respira` (respiración 4-7-8, 19 s), `stop`, `cuello`, `mesa`, `noche`, `reloj2020`, `cubierta_h`, `{"dato":{"cifra":"23 min","texto":"…","fuente":"…"}}`, `{"lista":{"items":[…],"titulo":"…"}}`. Texto: 0.86 sobre `interruptor`, `dato` y `reloj2020`; 0.82 sobre `mesa`; 0.85 sobre `noche`; 0.25 sobre `movil`, `lista`, `stop` y `cuello`.
     - No leas (`leas`, ver `src/leas.py` y `src/ideas_leas.py`): `carro` (carro de expurgo con 4 libros), `{"ficha":{"titulo":"…","sello":"31 DIC 2026"}}` (ficha de préstamo genérica), `{"voces":{"cuales":[0..3],"ritmo":0.9}}` (las cuatro voces), `{"sello":{"texto":"…"}}`. Texto: 0.3 sobre `carro`, 0.17 sobre `ficha`, 0.85 sobre `voces`, 0.8 sobre `sello`. Nunca dibujes ni nombres pistas del misterio (carné, horas, iniciales, billetes, la carta).
     - Haz la cuenta (`cuenta`, colores crema, azul y mostaza; ver `src/cuenta.py` y `src/ideas_cuenta.py`): `{"servilleta":{"lineas":[…],"circulo":i}}`, `{"calculadora":{"operacion":"…","resultado":"…","unidad":"…"}}`, `{"cifra":{"cifra":"…","texto":"…","nota":"…"}}`, `{"comparar":{"a":[…],"b":[…],"gana":"a"|"b"}}`, `{"lista_k":{"items":[…],"titulo":"…"}}`, `{"tique":{"items":[["…","1,20"]],"total":"…","nota":"…"}}`, `cubierta_k`. Texto: 0.88 sobre `cubierta_k`, 0.15 sobre `tique`; sobre los demás, sin texto o 0.88.
     - Te quiero, envíame dinero (`tequiero`, blanco hueso, carbón y un único rojo; ver `src/tequiero.py` y `src/ideas_tequiero.py`): `{"chat":{"mensajes":[["el"|"yo","texto"], ...],"nombre":"Daniel"}}` (chat genérico; «el» es «Daniel», «yo» es Inés; máximo unos 4 mensajes cortos y NUNCA años), `{"escribiendo":{}}`, `{"alarma":{"numero":N,"titulo":"…","texto":"…"}}`, `{"dato_t":{"cifra":"…","texto":"…","fuente":"…"}}`, `{"lista_t":{"items":[…],"titulo":"…"}}`, `ayuda` (017 del INCIBE), `pantallas` (sala con pantallas, el lado de Álex), `cubierta_t`. Texto: 0.3 sobre `escribiendo`, 0.85 sobre `pantallas` y `lista_t`, 0.9 sobre `cubierta_t`; sobre `chat`, `alarma`, `dato_t` y `ayuda`, sin texto.
     - Expediente Nosotros (`nosotros`, crema, rosa empolvado, kraft y rojo, NUNCA fondos negros; ver `src/nosotros.py` y `src/ideas_nosotros.py`): `{"pregunta":{"texto":"…","numero":N}}` (tarjeta que se escribe a máquina), `{"nota":{"lineas":["…","…"]}}` (nota manuscrita, 2 líneas cortas), `{"polaroids":{"pies":["…","…"],"escenas":["atardecer"|"tazas"|"cielo"|"manos", …]}}` (pies de 3 o 4 palabras), `{"dos":{"a":"…","b":"…","ta":"TÚ","tb":"YO"}}` (cada uno contesta por separado), `{"lista_n":{"items":[…],"titulo":"…","ritmo":0.8}}` (máximo 5), `carpeta`, `sobre_n`, `manta`, `cepillos`, `cubierta_n`. Texto: 0.88 sobre `pregunta`; 0.87 sobre `dos`; 0.86 sobre `carpeta` y `cepillos`; 0.82 sobre `sobre_n`; 0.2 sobre `manta`; 0.14 sobre `polaroids`; 0.93 sobre `cubierta_n` (la cubierta real); sobre `nota` y `lista_n`, sin texto. No uses «…» dentro de `nota`, `dos` ni `polaroids` (la letra manuscrita no lo tiene). Tres de cada cuatro ideas deben valer por sí solas (sin plano de `cubierta_n`); la cuarta puede hablar del libro. Cada descripción termina con UNA de las cuatro llamadas a la acción de la ficha.
     - Comunes: `{"cubierta":"abras"|"mires"|"creas"|"elijas"|"leas"}` (la cubierta real del libro, de `assets/cubiertas/`)
   - Colocación del texto: el gancho va arriba en el primer plano, así que el primer plano no puede ser `mentirometro`, `telegrama` ni `anuncio`. Usa `"pos"` (0 = arriba, 1 = abajo) para que el texto no tape el dibujo: unos 0.86 sobre `foto` y `anuncio`, 0.8 sobre `sobre`, 0.75 sobre `tipos`, 0.85 sobre `llave_carta`, 0.3 sobre `pagina` o `numeros`, 0.35 sobre `rayas` y 0.25 sobre `camara`. Sobre `mentirometro` y `palabras`, sin texto.
   - Mentirómetros: frases propias y comprobadas. La mentira tiene que ser un mito conocido y falso, y la solución va en la descripción.
   - Opcional: una idea puede fijar su música con `"musica": "piano"` (o otro estilo de `src/musica.py`).
   - Haz commit y push de `ideas.json`.

## Estilo realista (Blender)
- Los libros que tienen sus dos tomas en `assets/tomas/` (`<libro>_a.mp4` y `<libro>_b.mp4`) salen con el estilo realista; `src/diario.py` lo hace solo mediante `src/tomas.py`. Los demás salen con los fondos dibujados. Es normal que convivan los dos hasta terminar todas las tomas.
- En la tarea diaria no renderices nada con Blender ni instales `bpy`. Para crear tomas, y solo si el autor lo pide, sigue `blender/README.md`.
- Las ideas nuevas se escriben igual que siempre: los fondos que decoran se sustituyen por la toma y los que llevan contenido se ven como tarjeta.

## Normas
- No cambies el código salvo para corregir un error que impida generar; si lo cambias, explícalo en el resumen.
- Nunca subas manuscritos, capítulos ni detalles de la trama que no estén en las fichas: este repositorio es público.
- Colección Libros prohibidos: no reveles ni insinúes giros o finales; el libro no lee la mente; no uses el miedo como gancho; no inventes reseñas, estudios ni cifras. En «No leas» no digas ni insinúes quién es R., qué dice la carta ni el final.
- Cómo sobrevivir (`hiper`): usa solo los datos de `docs/hiper.md`, tal cual y con su fuente; sin diagnósticos ni promesas médicas; asociación no es causa; los casos son ilustrativos («imagina a…»); nunca culpabilices ni demonices la tecnología. En las ideas sobre ansiedad, soledad o malestar, la descripción termina con el aviso del 024 (en `src/ideas_hiper.py`, `sensible=True`).
- Haz la cuenta (`cuenta`): usa solo las cifras y ejemplos de `docs/cuenta.md`, tal cual; no es asesoramiento financiero (la descripción lo dice); los personajes son ficticios y no se cuenta qué deciden; ni precio ni reseñas inventadas.
- Te quiero, envíame dinero (`tequiero`): usa solo los datos de `docs/tequiero.md`, tal cual y con su fuente; nunca ridiculices a las víctimas ni expliques cómo estafar (solo cómo reconocerlo); es ficción con un mecanismo real; sin personas, empresas ni casos reales; sin promesas de recuperar dinero ni asesoramiento. Respeta su sección NO REVELAR: las historias de Inés y de Álex se tratan por separado y sin fechas. La descripción termina con el aviso del 017 (en `src/ideas_tequiero.py`).
- Expediente Nosotros (`nosotros`): usa solo lo que pone `docs/nosotros.md`. Ya está a la venta (desde el 28/12/2026): «Lo tienes en Amazon», nunca «Muy pronto»; solo tapa blanda: nunca Kindle, eBook ni Kindle Unlimited. No pongas «de Teo Larrea» ni ningún nombre de autor, precios, plazos, reseñas ni cifras. Lenguaje inclusivo («tu pareja», «la otra persona», «los dos»), tuteo de España, sin tópicos («media naranja») ni nada sexual; nada de tono policial ni de misterio (crímenes, sospechosos, detectives). Sin spoilers: ni el final, ni los capítulos, ni que hay un truco o sorpresa; si preguntan por el final: «El final no te lo cuento. Se descubre entre dos.» Sin San Valentín ni otras fechas. No promete arreglar ninguna relación y no presenta historias inventadas como reales.
- Hashtags: solo los fijos de cada libro (5; 3 en Expediente Nosotros, como pide su ficha), que pone `src/diario.py` (`hashtags()`); no añadas más.
