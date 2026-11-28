# 📊 Proyecto de clase: Informes financieros

Base de datos con los **informes anuales (10-K)** de 7 empresas tecnológicas y de internet.

![Catálogo de la base de datos](catalogo.png)

## Contenido de la carpeta

| Archivo | Qué es |
|---|---|
| `10-K/` | Los 7 informes anuales originales (`<TICKER>_10-K_<fecha de presentación>.html`) |
| `informes_financieros.db` | **Base de datos SQLite** con **10.868 datos** sacados de los informes |
| `catalogo.png` | Imagen del catálogo (la de arriba) |

## Cifras clave (último año fiscal de cada empresa)

En millones de dólares, ordenadas por ingresos.

| Empresa | Cierre del año fiscal | Ingresos | Beneficio neto | Activos totales |
|---|---|---:|---:|---:|
| Booking Holdings (BKNG) | 31 dic 2025 | 26.917 | 5.404 | 29.264 |
| Palo Alto Networks (PANW) | 31 jul 2026 | 11.480 | 307 | 48.460 |
| eBay (EBAY) | 31 dic 2025 | 11.100 | 2.031 | 17.610 |
| Workday (WDAY) | 31 ene 2026 | 9.552 | 693 | 18.074 |
| Autodesk (ADSK) | 31 ene 2026 | 7.206 | 1.124 | 12.467 |
| Snowflake (SNOW) | 31 ene 2026 | 4.684 | **−1.332** (pérdida) | 9.132 |
| Palantir (PLTR) | 31 dic 2025 | 4.475 | 1.625 | 8.900 |

⚠️ Cada empresa cierra su año fiscal en una fecha distinta, así que los periodos no coinciden exactamente.
En Booking, el beneficio es el "disponible para accionistas comunes" (así lo etiqueta la empresa).

## Estructura de la base de datos

Tiene las mismas tablas que la base de datos de documentos de la SEC
(ver la explicación completa en [`../base-datos/README.md`](../base-datos/README.md)):

| Tabla | Qué contiene |
|---|---|
| `empresas` | Nombre, símbolo en bolsa, código CIK de la SEC y sector |
| `documentos` | Un informe por empresa: periodo, fecha de presentación, ruta del archivo, nº de datos |
| `tipos_documento` | Qué significa cada tipo de documento |
| `datos` | Todas las cifras y textos etiquetados (XBRL) de los informes |
| `resumen_financiero` | *(vista)* Ingresos, beneficio, activos, pasivos, caja, beneficio por acción… |

## Consultas de ejemplo (SQL)

Ingresos y beneficio de cada empresa en su último año fiscal:

```sql
SELECT r.empresa, r.indicador, r.valor / 1e6 AS millones_usd
FROM resumen_financiero r
WHERE r.fecha_fin = r.periodo_documento
  AND r.fecha_inicio < date(r.periodo_documento, '-300 days')
  AND r.indicador IN ('Revenues', 'RevenueFromContractWithCustomerExcludingAssessedTax',
                      'NetIncomeLoss', 'NetIncomeLossAvailableToCommonStockholdersBasic')
ORDER BY r.empresa;
```

Evolución de los ingresos de Palantir (el informe incluye los últimos 3 años):

```sql
SELECT fecha_inicio, fecha_fin, valor / 1e6 AS millones_usd
FROM resumen_financiero
WHERE empresa LIKE 'Palantir%' AND indicador = 'RevenueFromContractWithCustomerExcludingAssessedTax'
ORDER BY fecha_fin;
```

## Cómo añadir más informes

1. Copia el 10-K a `10-K/` con el nombre `<TICKER>_10-K_<fecha de presentación>.html`.
2. Añade el sector de la empresa en `scripts/crear_bd_informes.py` (diccionario `SECTORES`).
3. Ejecuta desde la raíz del repositorio:

```
python3 scripts/crear_bd_informes.py
python3 scripts/crear_imagen_catalogo_oscuro.py informes-financieros/informes_financieros.db informes-financieros/catalogo.html "Informes financieros"
```

(La imagen `catalogo.png` se saca de `catalogo.html` con un navegador.)
