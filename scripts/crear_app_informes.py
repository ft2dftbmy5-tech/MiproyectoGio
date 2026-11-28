"""Crea la app web (app-informes/index.html para la web y app-informes/artifact.html para Claude) a partir de:
  - informes-financieros/informes_financieros.db  (cifras de los informes 10-K)
  - app-informes/resumenes.json                   (resumen del negocio de cada empresa, en español)
  - app-informes/plantilla.html                   (diseño de la app)

Uso (desde la raíz del repositorio):
    python3 scripts/crear_app_informes.py
"""

import colorsys
import hashlib
import json
import sqlite3
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
BD = RAIZ / "informes-financieros" / "informes_financieros.db"
CARPETA = RAIZ / "app-informes"

# indicador: lista de conceptos XBRL posibles (se usa el primero que tenga datos)
INDICADORES = {
    "ingresos": ["Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax"],
    "beneficio_bruto": ["GrossProfit"],
    "beneficio_operativo": ["OperatingIncomeLoss"],
    "beneficio_neto": ["NetIncomeLoss", "NetIncomeLossAvailableToCommonStockholdersBasic"],
    "flujo_caja_operativo": ["NetCashProvidedByUsedInOperatingActivities"],
    "id": ["ResearchAndDevelopmentExpense", "ResearchAndDevelopmentExpenseExcludingAcquiredInProcessCost"],
    "activos": ["Assets"],
    "pasivos": ["Liabilities"],
    "patrimonio": ["StockholdersEquity"],
    "caja": ["CashAndCashEquivalentsAtCarryingValue"],
}
DE_BALANCE = {"activos", "pasivos", "patrimonio", "caja"}  # valor a una fecha, no de un periodo


def portada(ticker):
    """Dos colores estables por empresa (los mismos que en scripts/crear_imagen_catalogo_oscuro.py)."""
    h = int(hashlib.md5(ticker.encode()).hexdigest()[:4], 16) / 0xFFFF
    a = colorsys.hls_to_rgb(h, 0.45, 0.65)
    b = colorsys.hls_to_rgb((h + 0.12) % 1, 0.28, 0.55)
    hexa = lambda c: "#" + "".join(f"{int(x * 255):02x}" for x in c)
    return [hexa(a), hexa(b)]


def dias(a, b):
    return (date.fromisoformat(b) - date.fromisoformat(a)).days


def serie(con, doc_id, conceptos, balance):
    for concepto in conceptos:
        filas = con.execute(
            "SELECT fecha_inicio, fecha_fin, valor FROM datos WHERE documento_id = ? AND nombre_corto = ?"
            " AND es_desglose = 0 AND valor IS NOT NULL",
            (doc_id, concepto),
        ).fetchall()
        valores = {}
        for inicio, fin, valor in filas:
            if balance and inicio is None:
                valores[fin] = valor
            elif not balance and inicio and 350 <= dias(inicio, fin) <= 380:
                valores.setdefault(fin, valor)
        if valores:
            return {"concepto": concepto, "valores": dict(sorted(valores.items()))}
    return None


def main():
    con = sqlite3.connect(BD)
    resumenes = json.loads((CARPETA / "resumenes.json").read_text(encoding="utf-8"))
    empresas = []
    for doc_id, ticker, nombre, sector, cierre, ruta, presentado in con.execute(
        "SELECT d.id, e.ticker, e.nombre, e.sector, d.periodo, d.ruta, d.descripcion"
        " FROM documentos d JOIN empresas e ON e.id = d.empresa_id ORDER BY e.ticker"
    ).fetchall():
        datos = {}
        for clave, conceptos in INDICADORES.items():
            s = serie(con, doc_id, conceptos, clave in DE_BALANCE)
            if s:
                datos[clave] = s
        empresas.append({
            "ticker": ticker,
            "nombre": resumenes.get(ticker, {}).get("nombre", nombre),
            "sector": sector,
            "colores": portada(ticker),
            "cierre": cierre,
            "presentado": ruta.split("_")[-1].removesuffix(".html"),
            "archivo": ruta,
            "datos": datos,
            "resumen": resumenes.get(ticker),
        })
        print(f"{ticker:5} " + ", ".join(f"{k}:{len(v['valores'])}" for k, v in datos.items()))

    plantilla = (CARPETA / "plantilla.html").read_text(encoding="utf-8")
    datos_json = json.dumps(empresas, ensure_ascii=False, separators=(",", ":"))
    pagina = plantilla.replace("/*__DATOS__*/[]", datos_json.replace("<", "\\u003c"))
    # Versión para Claude (artifact): solo el contenido; Claude añade el resto de la página al publicar.
    (CARPETA / "artifact.html").write_text(pagina, encoding="utf-8")
    # Versión web (GitHub Pages): página HTML completa.
    cabeza, cuerpo = pagina.split('<div class="app">', 1)
    (CARPETA / "index.html").write_text(
        '<!doctype html>\n<html lang="es">\n<head>\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
        + cabeza + '</head>\n<body>\n<div class="app">' + cuerpo + '\n</body>\n</html>\n',
        encoding="utf-8")
    (CARPETA / "datos.json").write_text(json.dumps(empresas, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Creada {CARPETA.relative_to(RAIZ)}/index.html con {len(empresas)} empresas")


if __name__ == "__main__":
    main()
