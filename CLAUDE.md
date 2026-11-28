# Memoria del proyecto MiproyectoGio

Este archivo guarda el contexto de las sesiones anteriores con Claude Code.
Claude lo lee al empezar cada sesión con este repositorio. **Mantenlo actualizado.**

## Sobre el usuario y cómo trabajar con él

- Trabaja desde un **iPad** (Safari, Chrome y la app de GitHub). No tiene ordenador a mano.
- Escribe y prefiere respuestas en **español**.
- Está **empezando con GitHub y la programación**: explica paso a paso, en lenguaje sencillo y sin tecnicismos.
- Suele mandar **capturas de pantalla** para pedir orientación. Describe qué botón tocar y dónde está en su pantalla.
- Antes de construir algo grande, explica primero el plan y espera su visto bueno si lo pide.

## Configuración (hecha el 28 nov 2026)

- Repositorio: `ft2dftbmy5-tech/MiproyectoGio`, **público**, descripción "clase de Gio". Rama: `main`.
- La app de Claude está instalada en su cuenta de GitHub con acceso a **todos** sus repositorios.
- Claude puede leer y subir cambios (push) a este repositorio. Probado y funcionando.

## Historial de lo que hicimos

### Sesión 1 (28 nov 2026)
1. Explicamos qué es Claude Code y qué puede hacer.
2. El usuario creó el repositorio en GitHub con ayuda paso a paso y lo conectamos a la sesión.
3. Claude creó el `README.md` inicial.
4. El usuario mandó por el chat **14 documentos de la SEC** (formato HTML). Claude los organizó en
   `documentos-sec/<empresa>/<fecha>_<tipo>.html` y escribió `documentos-sec/README.md`
   con la explicación de cada tipo de documento y una tabla con todos los archivos:
   - Alphabet: 10-Q (jun 2026), 8-K (ago 2026)
   - Amazon: DEFA14A (2026, presentación sobre propuestas de accionistas)
   - Apple: 10-Q (jun 2026)
   - Coca-Cola: 10-K (2024), DEFA14A (2026)
   - JPMorgan Chase: 10-K (2025)
   - McDonald's: DEFA14A (2026), 8-K (sep 2026, objetivos de la estrategia "NEXT")
   - Microsoft: DEFA14A (nov 2025, comunicado a empleados sobre la propuesta 9)
   - Nike: 10-K (año fiscal hasta may 2025), DEF 14A (2026)
   - Tesla: DEF 14A (2025)
   - Walmart: DEFA14A (2026)
5. Hablamos de por qué conviene **trabajar en el chat de Claude** (donde se hace el trabajo)
   y **guardar en GitHub** (donde queda guardado de forma permanente y se puede compartir).
6. Se creó este archivo de memoria.
7. El usuario aprendió a subir archivos desde la web de GitHub (botón "+" junto al botón verde
   "Code" → "Upload files" → "choose your files" → "Commit changes").
   Un intento falló con "file is too large": la web de GitHub solo acepta archivos de hasta 25 MB.
   Para archivos más grandes (hasta 100 MB), que los mande por el chat y Claude los sube.
8. Mandó 5 archivos más por el chat. 2 eran duplicados (Walmart DEFA14A y Coca-Cola 10-K) y no se
   subieron otra vez. Se añadieron 3 nuevos:
   - Johnson & Johnson: 10-Q (jun 2026)
   - Starbucks: 10-K (año fiscal hasta sep 2025)
   - Nvidia: DEF 14A (2026)
9. Se creó una **base de datos SQLite** (`base-datos/documentos_sec.db`) con los últimos 5 archivos que
   mandó (Walmart DEFA14A, J&J 10-Q, Starbucks 10-K, Nvidia DEF 14A, Coca-Cola 10-K).
   - Tablas: `empresas`, `documentos`, `tipos_documento`, `datos` (6.744 datos XBRL) y la vista
     `resumen_financiero` (ingresos, beneficio, activos, beneficio por acción…).
   - Se genera con `python3 scripts/crear_base_datos.py`. Explicación y consultas en `base-datos/README.md`.
   - El Walmart DEFA14A no tiene datos XBRL (es una imagen): solo aparece en el catálogo.
   - El usuario no puede abrir el .db en el iPad fácilmente: ofrécele hacer las consultas por él.
10. Se creó una **imagen del catálogo** (`base-datos/catalogo.png`, generada desde `catalogo.html` con
    `scripts/crear_imagen_catalogo.py` + captura con Playwright). Aparece en `base-datos/README.md`.
    Al usuario le gusta ver los resultados como imagen: es lo más cómodo en el iPad.
11. Mandó `tmdb_2020s.xlsx` (100 películas de 2021-2026, datos de TMDB: título, año, géneros, director,
    actor, presupuesto, recaudación, valoración, sinopsis, URL del póster…). Se guardó en
    `peliculas/tmdb_2020s.xlsx` y se creó el **catálogo con pósters** `peliculas/README.md`
    (galería de 4 por fila + ficha de cada película), generado con `scripts/crear_catalogo_peliculas.py`.
    - Los pósters NO se descargan: la red de este entorno bloquea image.tmdb.org. Se enlazan por URL y
      GitHub/el iPad los cargan al ver la página. Por eso no se puede hacer un PNG con los pósters
      salvo que se permita image.tmdb.org en la red del entorno.

### Proyecto de clase 2: Informes financieros (28 nov 2026)
12. El usuario mandó 7 informes anuales **10-K** (Palantir, Workday, Snowflake, Booking, Autodesk, eBay,
    Palo Alto Networks) y pidió un proyecto nuevo. Eligió **carpeta dentro de MiproyectoGio**
    (`informes-financieros/`) y solo **base de datos** como entregable.
    - Informes en `informes-financieros/10-K/<TICKER>_10-K_<fecha presentación>.html`.
    - Base de datos `informes-financieros/informes_financieros.db` (10.868 datos XBRL, mismas tablas que
      `base-datos/documentos_sec.db`), generada con `scripts/crear_bd_informes.py` (reutiliza
      `scripts/crear_base_datos.py`; lee nombre, CIK y fecha de cierre del propio informe).
    - Imagen del catálogo `informes-financieros/catalogo.png`; `crear_imagen_catalogo.py` ahora acepta
      `<base.db> <salida.html>` como argumentos.
    - La vista `resumen_financiero` incluye ahora `NetIncomeLossAvailableToCommonStockholdersBasic`
      (Booking etiqueta así su beneficio).
    - README con tabla de cifras clave (ingresos, beneficio, activos) y consultas de ejemplo.

13. **App web "App reportes financieros"** (`app-informes/`), según una maqueta que mandó el usuario
    (título; listado de empresas a la izquierda; gráfico de indicadores arriba a la derecha; hechos del
    negocio en textos abajo). Usa las 7 empresas de `informes-financieros/`.
    - Publicada como artifact privado: https://claude.ai/artifact/SZvSzzjDo8Hg1H4UjT46ef
      (para actualizarla, republicar `app-informes/index.html` con esa URL).
    - Se genera con `python3 scripts/crear_app_informes.py`: junta `plantilla.html` + cifras de la base de
      datos (3 años) + `resumenes.json` (qué hace, cómo gana dinero, estrategia, riesgos, hechos; escritos
      en español leyendo Item 1 e Item 1A de cada 10-K).
    - Gráfico con Chart.js 4.4.1 desde cdnjs. Este entorno no puede cargar cdnjs: para probar la app en
      local, servir chart.js desde npm con Playwright (`route`).
    - Para añadir una empresa: añadir su 10-K a la base de datos, su resumen a `resumenes.json` y regenerar.

14. El usuario pidió un **diseño "tipo Spotify"** para el catálogo de informes financieros (eligió solo esa
    tabla, no la app ni el catálogo de `base-datos/`). Nuevo script `scripts/crear_imagen_catalogo_oscuro.py`
    (fondo oscuro, acento verde, cabecera tipo playlist con portada de 4 tickers, filas numeradas tipo lista
    de canciones con "portada" de color por empresa). Regenera `informes-financieros/catalogo.png`.

15. Se aplicó el **mismo estilo oscuro tipo Spotify a la app** (`app-informes/plantilla.html`, versión 2 del
    artifact, mismo enlace): solo modo oscuro (elegido a propósito), acento verde #1ed760, fuente Figtree,
    "Tu biblioteca" con portada de color por empresa (colores calculados en `crear_app_informes.py` con la
    misma función que el catálogo), cabecera tipo playlist con el color de la empresa, chips y botones
    redondeados, barras del gráfico en verde (año/empresa resaltada) y gris.
    El catálogo de `base-datos/` sigue con el estilo claro original.

16. **Chat con IA en la app** (sección "Pregúntale a la IA", debajo de los hechos del negocio). El usuario eligió
    **OpenAI, modelo `gpt-6-luna`** (comprobado en la documentación de OpenAI) en vez de Claude integrado.
    - Llama a `https://api.openai.com/v1/responses` desde el navegador (`reasoning.effort: low`), con
      instrucciones en español que incluyen las cifras de las 7 empresas y el resumen de la elegida.
      Una conversación por empresa, preguntas sugeridas, modelo editable.
    - La **clave de OpenAI la escribe el usuario en la página** y se guarda solo en localStorage de su navegador.
      NUNCA guardar una clave en el repositorio (es público).
    - El artifact de Claude **no puede llamar a OpenAI** (CSP): muestra un aviso con el enlace a la versión web.
    - `crear_app_informes.py` genera ahora **dos archivos**: `app-informes/artifact.html` (para publicar en Claude,
      con `url` del artifact) y `app-informes/index.html` (página completa para **GitHub Pages**).
    - GitHub Pages lo tiene que activar el usuario (Settings → Pages → Deploy from a branch → main / root);
      Claude no tiene permiso. Web: https://ft2dftbmy5-tech.github.io/MiproyectoGio/app-informes/
      Se añadió `.nojekyll` en la raíz.

### Consejos que le di al usuario
- Este chat **es** Claude Code (no hay otro "Claude Code" aparte): la diferencia es con el chat normal
  de Claude, que no tiene ordenador ni conexión con GitHub.
- Claude Code no cuesta aparte en la suscripción, pero gasta el límite de uso más rápido (archivos
  grandes, capturas, tareas de varios pasos). Recomendación: una sesión nueva por tarea grande.
- Este entorno no puede abrir enlaces de Google Drive (red bloqueada): que descargue los archivos
  y los adjunte en el chat, o que conecte Google Drive en Configuración → Conectores.

## Pendiente

- [ ] ¿Quiere gráficos comparativos, fichas por empresa o Excel de los informes financieros?
      (al crear el proyecto solo pidió la base de datos).
- [ ] Comprobar que el usuario activó GitHub Pages y que el chat funciona con su clave y `gpt-6-luna`.
- [ ] ¿Quiere añadir más empresas a la app (p. ej. los 10-K de Coca-Cola, JPMorgan, Nike y Starbucks de `documentos-sec/`)?
- [ ] Preguntar **qué tiene que hacer en su clase** con los documentos de la SEC
      (resúmenes, comparación financiera, gráficos, preguntas…).
- [ ] ¿Quiere ampliar la base de datos a los 17 documentos o exportarla a Excel/CSV?
- [ ] Decidir si quiere que el repositorio pase a ser **privado** (Settings → Change visibility).

## Reglas para Claude

- Al terminar un trabajo, **guárdalo siempre en GitHub** (commit + push a `main`).
  El entorno de Claude es temporal: lo que no se sube se pierde.
- **Actualiza este archivo** cuando hagamos algo importante: añade una entrada al historial
  y actualiza la lista de pendientes.
- **No incluyas datos personales** (correo, etc.) en el repositorio: es público.
