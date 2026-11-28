# 📈 App reportes financieros

App web que resume los informes anuales (10-K) de empresas de EE. UU., siguiendo la maqueta de la clase,
con diseño oscuro de reproductor de música (acento verde, una "portada" de color por empresa):

| Zona | Contenido |
|---|---|
| Izquierda | **Listado de las empresas** con su informe (símbolo, sector, año fiscal) |
| Derecha arriba | **Indicadores financieros**: 4 cifras clave y un **gráfico interactivo** (ingresos, beneficio neto, beneficio operativo, flujo de caja, I+D, márgenes), en vista *Evolución* (3 años de la empresa) o *Comparar empresas* (último año de todas) |
| Derecha abajo | **Hechos importantes del negocio**: qué hace, cómo gana dinero, datos destacados, estrategia y principales riesgos |

| Zona | Contenido |
|---|---|
| Abajo | **Pregúntale a la IA**: chat sobre la estrategia, las cifras y el estado de resultados de cada empresa (OpenAI, modelo `gpt-6-luna`) |

**Ver la app:**
- 🌐 **Versión web (con chat):** https://ft2dftbmy5-tech.github.io/MiproyectoGio/app-informes/ (requiere GitHub Pages activado)
- 🔒 **Versión en Claude (sin chat):** https://claude.ai/artifact/SZvSzzjDo8Hg1H4UjT46ef (privada; las páginas de Claude no pueden conectarse a OpenAI)

### El chat y la clave de OpenAI
Cada persona que use el chat escribe **su propia clave de API de OpenAI** en la página (botón *Clave de OpenAI*).
La clave se guarda solo en su navegador y nunca en este repositorio; las preguntas se envían directamente a OpenAI
y se cobran en su cuenta. La IA recibe las cifras de las 7 empresas y el resumen de la empresa elegida, y tiene
instrucciones de responder en español y solo con esos datos.

## Empresas

Autodesk (ADSK), Booking Holdings (BKNG), eBay (EBAY), Palo Alto Networks (PANW), Palantir (PLTR), Snowflake (SNOW) y Workday (WDAY).

## Cómo está hecha

| Archivo | Qué es |
|---|---|
| `plantilla.html` | Diseño y funcionamiento de la app (HTML, CSS y JavaScript con Chart.js) |
| `resumenes.json` | Resumen del negocio de cada empresa, escrito en español a partir de las secciones *Item 1 (Business)* e *Item 1A (Risk Factors)* de cada 10-K |
| `datos.json` | Cifras de 3 años de cada empresa, sacadas de `../informes-financieros/informes_financieros.db` |
| `index.html` | La app final para la web / GitHub Pages (plantilla + datos + resúmenes en un solo archivo) |
| `artifact.html` | La misma app, en el formato que se publica en Claude |

Para regenerarla (por ejemplo, después de añadir un informe nuevo a la base de datos y su resumen a `resumenes.json`):

```
python3 scripts/crear_app_informes.py
```
