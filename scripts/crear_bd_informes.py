"""Crea la base de datos informes-financieros/informes_financieros.db.

Lee todos los informes anuales (10-K) de informes-financieros/10-K/ y guarda:
  - un catálogo de empresas y documentos
  - todos los datos etiquetados en formato XBRL (cifras financieras y textos)

Usa la misma estructura (tablas y vista resumen_financiero) que base-datos/documentos_sec.db.
Para añadir un informe nuevo, copia el archivo a informes-financieros/10-K/ con el nombre
<TICKER>_10-K_<fecha de presentación>.html, añade su sector abajo y vuelve a ejecutar:
    python3 scripts/crear_bd_informes.py
"""

import sqlite3
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from crear_base_datos import ESQUEMA, TIPOS, extraer  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
CARPETA = RAIZ / "informes-financieros" / "10-K"
SALIDA = RAIZ / "informes-financieros" / "informes_financieros.db"

SECTORES = {
    "PLTR": "Software de análisis de datos e IA",
    "WDAY": "Software de recursos humanos y finanzas",
    "SNOW": "Plataforma de datos en la nube",
    "BKNG": "Reservas de viajes en línea",
    "ADSK": "Software de diseño (arquitectura, ingeniería)",
    "EBAY": "Comercio electrónico (marketplace)",
    "PANW": "Ciberseguridad",
}


def dato(datos, concepto):
    for d in datos:
        if d[0] == concepto:
            return d[3]
    return None


def fecha_iso(texto):
    texto = (texto or "").replace("\xa0", " ").strip()
    for fmt in ("%B %d, %Y", "%B %d,%Y", "%Y-%m-%d"):
        try:
            return datetime.strptime(texto, fmt).date().isoformat()
        except ValueError:
            pass
    return texto or None


def main():
    SALIDA.unlink(missing_ok=True)
    con = sqlite3.connect(SALIDA)
    con.executescript(ESQUEMA)
    con.executemany("INSERT INTO tipos_documento VALUES (?, ?)", TIPOS)

    for archivo in sorted(CARPETA.glob("*.html")):
        ticker, tipo, presentado = archivo.stem.split("_")
        cik, datos = extraer(archivo)
        nombre = dato(datos, "dei:EntityRegistrantName")
        cierre = fecha_iso(dato(datos, "dei:DocumentPeriodEndDate"))
        anio_fiscal = dato(datos, "dei:DocumentFiscalYearFocus")
        con.execute(
            "INSERT INTO empresas (id, nombre, ticker, cik, sector) VALUES (?, ?, ?, ?, ?)",
            (ticker, nombre, ticker, cik, SECTORES.get(ticker)),
        )
        cur = con.execute(
            "INSERT INTO documentos (empresa_id, tipo, periodo, ruta, tamano_kb, descripcion, num_datos)"
            " VALUES (?, ?, ?, ?, ?, ?, ?)",
            (ticker, tipo, cierre, str(archivo.relative_to(RAIZ)), archivo.stat().st_size // 1024,
             f"Informe anual del año fiscal {anio_fiscal} (cierre {cierre}), presentado el {presentado}.",
             len(datos)),
        )
        con.executemany(
            "INSERT INTO datos (documento_id, concepto, nombre_corto, valor, texto, unidad,"
            " fecha_inicio, fecha_fin, es_desglose, desglose) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            [(cur.lastrowid, *d) for d in datos],
        )
        print(f"{ticker:5} {nombre:30} cierre {cierre}  {len(datos):5} datos")

    con.commit()
    con.execute("VACUUM")
    con.close()
    print(f"Base de datos creada: {SALIDA.relative_to(RAIZ)}")


if __name__ == "__main__":
    main()
