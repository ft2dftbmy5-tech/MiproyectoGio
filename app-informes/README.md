# 📈 App reportes financieros

App web que resume los informes anuales (10-K) de empresas de EE. UU., siguiendo la maqueta de la clase,
con diseño oscuro de reproductor de música (acento verde, una "portada" de color por empresa):

| Zona | Contenido |
|---|---|
| Izquierda | **Listado de las empresas** con su informe (símbolo, sector, año fiscal) |
| Derecha arriba | **Indicadores financieros**: 4 cifras clave y un **gráfico interactivo** (ingresos, beneficio neto, beneficio operativo, flujo de caja, I+D, márgenes), en vista *Evolución* (3 años de la empresa) o *Comparar empresas* (último año de todas) |
| Derecha abajo | **Hechos importantes del negocio**: qué hace, cómo gana dinero, datos destacados, estrategia y principales riesgos |

**Ver la app:** https://claude.ai/artifact/SZvSzzjDo8Hg1H4UjT46ef (página privada en Claude; se puede compartir desde su menú *Compartir*).
También se puede abrir `index.html` en cualquier navegador.

## Empresas

Autodesk (ADSK), Booking Holdings (BKNG), eBay (EBAY), Palo Alto Networks (PANW), Palantir (PLTR), Snowflake (SNOW) y Workday (WDAY).

## Cómo está hecha

| Archivo | Qué es |
|---|---|
| `plantilla.html` | Diseño y funcionamiento de la app (HTML, CSS y JavaScript con Chart.js) |
| `resumenes.json` | Resumen del negocio de cada empresa, escrito en español a partir de las secciones *Item 1 (Business)* e *Item 1A (Risk Factors)* de cada 10-K |
| `datos.json` | Cifras de 3 años de cada empresa, sacadas de `../informes-financieros/informes_financieros.db` |
| `index.html` | La app final (plantilla + datos + resúmenes en un solo archivo) |

Para regenerarla (por ejemplo, después de añadir un informe nuevo a la base de datos y su resumen a `resumenes.json`):

```
python3 scripts/crear_app_informes.py
```
