# Base de datos de documentos de la SEC

Archivo: **`documentos_sec.db`** (formato SQLite)

![Catálogo de la base de datos](catalogo.png)

Contiene la información de **5 documentos** de la SEC y **6.744 datos** extraídos de ellos.

| Empresa | Documento | Datos extraídos |
|---|---|---|
| Walmart | DEFA14A (aviso de voto, 2026) | 0 (es una imagen, no trae datos etiquetados) |
| Johnson & Johnson | 10-Q (trimestre hasta 28 jun 2026) | 2.235 |
| Starbucks | 10-K (año fiscal hasta 28 sep 2025) | 1.885 |
| Nvidia | DEF 14A (junta de accionistas 2026) | 76 |
| Coca-Cola | 10-K (año 2024) | 2.548 |

## De dónde salen los datos

Las empresas publican sus informes en formato **XBRL**: cada cifra del documento (ingresos, beneficios, activos…)
lleva una "etiqueta" oculta que dice qué es, en qué unidad está y a qué fechas corresponde.
El programa `scripts/crear_base_datos.py` lee esas etiquetas y las guarda en la base de datos.

## Tablas

| Tabla | Qué contiene |
|---|---|
| `empresas` | Una fila por empresa: nombre, símbolo en bolsa (ticker), identificador en la SEC (CIK) y sector. |
| `documentos` | Una fila por documento: empresa, tipo, periodo, ruta del archivo, tamaño y nº de datos. |
| `tipos_documento` | Qué significa cada tipo de documento (10-K, 10-Q, DEF 14A…). |
| `datos` | Todas las cifras y textos etiquetados de cada documento. |
| `resumen_financiero` | *(vista)* Solo las cifras principales: ingresos, beneficio, activos, beneficio por acción… |

### Columnas de la tabla `datos`

| Columna | Significado |
|---|---|
| `concepto` / `nombre_corto` | Qué es el dato. Ej.: `NetIncomeLoss` = beneficio neto. |
| `valor` | La cifra, ya completa (ej.: `10631000000` = 10.631 millones). |
| `texto` | Para datos que no son números (nombres, notas…). |
| `unidad` | `USD` = dólares, `shares` = acciones, `USD/shares` = dólares por acción. |
| `fecha_inicio`, `fecha_fin` | Periodo del dato. Si solo hay `fecha_fin`, es el valor en esa fecha (ej.: activos). |
| `es_desglose` | `0` = cifra total de la empresa; `1` = parte de un desglose (por país, producto…). |
| `desglose` | Detalle del desglose. |

### Conceptos útiles

| Concepto | En español |
|---|---|
| `Revenues` / `RevenueFromContractWithCustomerExcludingAssessedTax` | Ingresos (ventas) |
| `NetIncomeLoss` | Beneficio neto |
| `OperatingIncomeLoss` | Beneficio de explotación |
| `Assets` | Activos totales |
| `Liabilities` | Pasivos (deudas) |
| `StockholdersEquity` | Patrimonio de los accionistas |
| `EarningsPerShareDiluted` | Beneficio por acción |

## Consultas de ejemplo (SQL)

Ingresos y beneficio de cada empresa:

```sql
SELECT empresa, indicador, fecha_inicio, fecha_fin, valor / 1e6 AS millones_usd
FROM resumen_financiero
WHERE indicador IN ('Revenues', 'RevenueFromContractWithCustomerExcludingAssessedTax', 'NetIncomeLoss')
ORDER BY empresa, indicador, fecha_fin DESC;
```

Cuántos datos tiene cada documento:

```sql
SELECT e.nombre, d.tipo, d.periodo, d.num_datos
FROM documentos d JOIN empresas e ON e.id = d.empresa_id;
```

Buscar un concepto:

```sql
SELECT nombre_corto, fecha_fin, valor, unidad
FROM datos
WHERE nombre_corto LIKE '%Cash%' AND es_desglose = 0;
```

## Cómo volver a crear la base de datos

Desde la raíz del repositorio:

```
python3 scripts/crear_base_datos.py
python3 scripts/crear_imagen_catalogo.py   # crea catalogo.html; la imagen catalogo.png se saca con un navegador
```
