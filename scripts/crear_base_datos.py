"""Crea la base de datos SQLite base-datos/documentos_sec.db.

Lee 5 documentos de la SEC de la carpeta documentos-sec/ y extrae:
  - un catálogo de empresas y documentos
  - todos los datos etiquetados en formato XBRL (cifras financieras y textos)

Uso (desde la raíz del repositorio):
    python3 scripts/crear_base_datos.py
"""

import re
import sqlite3
from pathlib import Path

from lxml import etree

RAIZ = Path(__file__).resolve().parent.parent
SALIDA = RAIZ / "base-datos" / "documentos_sec.db"

EMPRESAS = [
    # (id, nombre, ticker, sector)
    ("WMT", "Walmart Inc.", "WMT", "Comercio minorista"),
    ("JNJ", "Johnson & Johnson", "JNJ", "Salud y farmacéutica"),
    ("SBUX", "Starbucks Corporation", "SBUX", "Restaurantes y cafeterías"),
    ("NVDA", "NVIDIA Corporation", "NVDA", "Tecnología (semiconductores)"),
    ("KO", "The Coca-Cola Company", "KO", "Bebidas"),
]

DOCUMENTOS = [
    # (empresa, tipo, periodo/fecha, ruta, descripción)
    ("WMT", "DEFA14A", "2026-04", "documentos-sec/walmart/2026-04_DEFA14A.html",
     "Aviso de voto para la junta anual de accionistas del 4 de junio de 2026."),
    ("JNJ", "10-Q", "2026-06-28", "documentos-sec/johnson-johnson/2026-06-28_10-Q.html",
     "Informe trimestral: trimestre cerrado el 28 de junio de 2026."),
    ("SBUX", "10-K", "2025-09-28", "documentos-sec/starbucks/2025-09-28_10-K.html",
     "Informe anual: año fiscal cerrado el 28 de septiembre de 2025."),
    ("NVDA", "DEF 14A", "2026", "documentos-sec/nvidia/2026_DEF-14A.html",
     "Proxy de la junta anual de accionistas 2026 (consejeros, sueldos, propuestas)."),
    ("KO", "10-K", "2024-12-31", "documentos-sec/coca-cola/2024-12-31_10-K.html",
     "Informe anual: año fiscal cerrado el 31 de diciembre de 2024."),
]

TIPOS = [
    ("10-K", "Informe anual completo con estados financieros auditados."),
    ("10-Q", "Informe trimestral con resultados financieros sin auditar."),
    ("8-K", "Aviso de un hecho importante."),
    ("DEF 14A", "Proxy statement: documento para la junta anual de accionistas."),
    ("DEFA14A", "Material adicional para la junta anual de accionistas."),
]

ESQUEMA = """
CREATE TABLE tipos_documento (
    tipo        TEXT PRIMARY KEY,
    descripcion TEXT NOT NULL
);
CREATE TABLE empresas (
    id      TEXT PRIMARY KEY,          -- símbolo en bolsa (ticker)
    nombre  TEXT NOT NULL,
    ticker  TEXT NOT NULL,
    cik     TEXT,                      -- identificador de la empresa en la SEC
    sector  TEXT
);
CREATE TABLE documentos (
    id           INTEGER PRIMARY KEY,
    empresa_id   TEXT NOT NULL REFERENCES empresas(id),
    tipo         TEXT NOT NULL REFERENCES tipos_documento(tipo),
    periodo      TEXT,                 -- fecha de cierre del periodo o del documento
    ruta         TEXT NOT NULL,        -- dónde está el archivo en GitHub
    tamano_kb    INTEGER,
    descripcion  TEXT,
    num_datos    INTEGER               -- cuántos datos XBRL se extrajeron
);
CREATE TABLE datos (
    id               INTEGER PRIMARY KEY,
    documento_id     INTEGER NOT NULL REFERENCES documentos(id),
    concepto         TEXT NOT NULL,    -- p. ej. us-gaap:NetIncomeLoss
    nombre_corto     TEXT NOT NULL,    -- p. ej. NetIncomeLoss
    valor            REAL,             -- cifra (ya multiplicada por su escala)
    texto            TEXT,             -- para datos que no son números
    unidad           TEXT,             -- USD, shares, USD/shares, pure...
    fecha_inicio     TEXT,             -- para cifras de un periodo (ingresos del año)
    fecha_fin        TEXT,             -- fin del periodo, o fecha exacta (activos a fecha X)
    es_desglose      INTEGER NOT NULL, -- 1 si es un desglose (por región, segmento...)
    desglose         TEXT              -- detalle del desglose
);
CREATE INDEX idx_datos_concepto ON datos(nombre_corto);
CREATE INDEX idx_datos_documento ON datos(documento_id);

-- Cifras principales de cada informe, sin desgloses.
CREATE VIEW resumen_financiero AS
SELECT e.nombre AS empresa, d.tipo, d.periodo AS periodo_documento,
       x.nombre_corto AS indicador, x.fecha_inicio, x.fecha_fin,
       x.valor, x.unidad
FROM datos x
JOIN documentos d ON d.id = x.documento_id
JOIN empresas e ON e.id = d.empresa_id
WHERE x.es_desglose = 0
  AND x.valor IS NOT NULL
  AND x.nombre_corto IN (
      'Revenues', 'RevenueFromContractWithCustomerExcludingAssessedTax',
      'NetIncomeLoss', 'NetIncomeLossAvailableToCommonStockholdersBasic', 'OperatingIncomeLoss', 'GrossProfit',
      'Assets', 'Liabilities', 'StockholdersEquity',
      'CashAndCashEquivalentsAtCarryingValue',
      'EarningsPerShareBasic', 'EarningsPerShareDiluted');
"""

NS_IX = "http://www.xbrl.org/2013/inlineXBRL"
NS_XBRLI = "http://www.xbrl.org/2003/instance"
NS_XBRLDI = "http://xbrl.org/2006/xbrldi"
MAX_TEXTO = 2000


def leer_xml(ruta):
    parser = etree.XMLParser(recover=True, huge_tree=True)
    return etree.parse(str(ruta), parser).getroot()


def texto_de(elem):
    return re.sub(r"\s+", " ", "".join(elem.itertext())).strip()


def contextos(raiz):
    resultado = {}
    for c in raiz.iter(f"{{{NS_XBRLI}}}context"):
        inicio = c.findtext(f".//{{{NS_XBRLI}}}startDate")
        fin = c.findtext(f".//{{{NS_XBRLI}}}endDate") or c.findtext(f".//{{{NS_XBRLI}}}instant")
        dims = [
            f"{m.get('dimension')}={(m.text or '').strip() or texto_de(m)}"
            for m in c.iter(f"{{{NS_XBRLDI}}}explicitMember", f"{{{NS_XBRLDI}}}typedMember")
        ]
        resultado[c.get("id")] = (inicio, fin, "; ".join(dims))
    return resultado


def unidades(raiz):
    resultado = {}
    for u in raiz.iter(f"{{{NS_XBRLI}}}unit"):
        medidas = [m.text.split(":")[-1] for m in u.iter(f"{{{NS_XBRLI}}}measure") if m.text]
        resultado[u.get("id")] = "/".join(medidas)
    return resultado


def numero(elem):
    fmt = elem.get("format", "")
    crudo = texto_de(elem)
    if "zero" in fmt or crudo in ("", "-", "—", "–"):
        valor = 0.0
    else:
        if "comma-decimal" in fmt or "numcommadecimal" in fmt:
            crudo = crudo.replace(".", "").replace(" ", "").replace(",", ".")
        else:
            crudo = crudo.replace(",", "").replace(" ", "")
        crudo = re.sub(r"[^0-9.]", "", crudo)
        if not crudo:
            return None
        valor = float(crudo)
    valor *= 10 ** int(elem.get("scale", "0") or 0)
    if elem.get("sign") == "-":
        valor = -valor
    return valor


def extraer(ruta):
    raiz = leer_xml(ruta)
    ctx, uds = contextos(raiz), unidades(raiz)
    cik = None
    vistos, datos = set(), []
    for elem in raiz.iter(f"{{{NS_IX}}}nonFraction", f"{{{NS_IX}}}nonNumeric"):
        concepto = elem.get("name")
        inicio, fin, dims = ctx.get(elem.get("contextRef"), (None, None, ""))
        if elem.tag.endswith("nonFraction"):
            valor, texto, unidad = numero(elem), None, uds.get(elem.get("unitRef"))
        else:
            valor, texto, unidad = None, texto_de(elem)[:MAX_TEXTO], None
            if concepto == "dei:EntityCentralIndexKey":
                cik = texto
        clave = (concepto, inicio, fin, dims, valor, texto, unidad)
        if clave in vistos:  # el mismo dato aparece repetido en varias tablas
            continue
        vistos.add(clave)
        datos.append((concepto, concepto.split(":")[-1], valor, texto, unidad,
                      inicio, fin, 1 if dims else 0, dims or None))
    return cik, datos


def main():
    SALIDA.parent.mkdir(exist_ok=True)
    SALIDA.unlink(missing_ok=True)
    con = sqlite3.connect(SALIDA)
    con.executescript(ESQUEMA)
    con.executemany("INSERT INTO tipos_documento VALUES (?, ?)", TIPOS)
    con.executemany("INSERT INTO empresas (id, nombre, ticker, sector) VALUES (?, ?, ?, ?)", EMPRESAS)

    for empresa, tipo, periodo, ruta, descripcion in DOCUMENTOS:
        archivo = RAIZ / ruta
        cik, datos = extraer(archivo)
        if cik:
            con.execute("UPDATE empresas SET cik = ? WHERE id = ?", (cik, empresa))
        cur = con.execute(
            "INSERT INTO documentos (empresa_id, tipo, periodo, ruta, tamano_kb, descripcion, num_datos)"
            " VALUES (?, ?, ?, ?, ?, ?, ?)",
            (empresa, tipo, periodo, ruta, archivo.stat().st_size // 1024, descripcion, len(datos)),
        )
        con.executemany(
            "INSERT INTO datos (documento_id, concepto, nombre_corto, valor, texto, unidad,"
            " fecha_inicio, fecha_fin, es_desglose, desglose) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            [(cur.lastrowid, *d) for d in datos],
        )
        print(f"{empresa:5} {tipo:8} {len(datos):5} datos")

    con.commit()
    con.execute("VACUUM")
    con.close()
    print(f"Base de datos creada: {SALIDA.relative_to(RAIZ)}")


if __name__ == "__main__":
    main()
