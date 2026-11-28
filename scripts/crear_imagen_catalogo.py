"""Genera base-datos/catalogo.html con el catálogo de la base de datos.

Después se convierte en imagen (base-datos/catalogo.png) con un navegador.
Uso (desde la raíz del repositorio):
    python3 scripts/crear_imagen_catalogo.py                       # base-datos/documentos_sec.db
    python3 scripts/crear_imagen_catalogo.py <base.db> <salida.html>  # otra base de datos
"""

import html
import sqlite3
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
BD = Path(sys.argv[1]).resolve() if len(sys.argv) > 2 else RAIZ / "base-datos" / "documentos_sec.db"
SALIDA = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else RAIZ / "base-datos" / "catalogo.html"

COLOR_TIPO = {"10-K": "#2563eb", "10-Q": "#0891b2", "DEF 14A": "#7c3aed", "DEFA14A": "#a855f7", "8-K": "#ea580c"}

con = sqlite3.connect(BD)
filas = con.execute(
    """SELECT e.nombre, e.ticker, e.sector, d.tipo, d.periodo, d.descripcion, d.tamano_kb, d.num_datos
       FROM documentos d JOIN empresas e ON e.id = d.empresa_id ORDER BY d.id"""
).fetchall()
total_datos = sum(f[7] for f in filas)

cuerpo = ""
for nombre, ticker, sector, tipo, periodo, desc, kb, n in filas:
    tam = f"{kb / 1024:.1f} MB" if kb >= 1024 else f"{kb} KB"
    datos = f"{n:,}".replace(",", ".") if n else '<span class="nulo">Sin datos (imagen)</span>'
    cuerpo += f"""
    <tr>
      <td><div class="emp"><span class="ticker">{ticker}</span><div><b>{html.escape(nombre)}</b>
          <div class="sector">{html.escape(sector)}</div></div></div></td>
      <td><span class="tipo" style="background:{COLOR_TIPO.get(tipo, '#64748b')}">{tipo}</span></td>
      <td class="mono">{periodo}</td>
      <td class="desc">{html.escape(desc)}</td>
      <td class="num">{tam}</td>
      <td class="num">{datos}</td>
    </tr>"""

SALIDA.write_text(f"""<!doctype html><html lang="es"><head><meta charset="utf-8">
<style>
  body {{ margin:0; background:#f1f5f9; font-family:-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif; color:#0f172a; }}
  .tarjeta {{ width:1180px; margin:32px; background:#fff; border-radius:16px; box-shadow:0 2px 12px rgba(0,0,0,.08); overflow:hidden; }}
  header {{ padding:28px 32px 20px; border-bottom:1px solid #e2e8f0; }}
  h1 {{ margin:0 0 6px; font-size:26px; }}
  .sub {{ color:#64748b; font-size:15px; }}
  .kpis {{ display:flex; gap:16px; margin-top:18px; }}
  .kpi {{ background:#f8fafc; border:1px solid #e2e8f0; border-radius:10px; padding:10px 16px; }}
  .kpi b {{ display:block; font-size:22px; }} .kpi span {{ color:#64748b; font-size:13px; }}
  table {{ width:100%; border-collapse:collapse; font-size:14px; }}
  th {{ text-align:left; background:#f8fafc; color:#475569; font-size:12px; text-transform:uppercase; letter-spacing:.04em; padding:12px 16px; }}
  td {{ padding:14px 16px; border-top:1px solid #f1f5f9; vertical-align:middle; }}
  .emp {{ display:flex; align-items:center; gap:12px; }}
  .ticker {{ background:#0f172a; color:#fff; font-weight:700; font-size:12px; border-radius:6px; padding:6px 8px; min-width:40px; text-align:center; }}
  .sector {{ color:#64748b; font-size:12px; margin-top:2px; }}
  .tipo {{ color:#fff; font-weight:600; font-size:12px; border-radius:999px; padding:4px 10px; white-space:nowrap; }}
  .mono {{ font-family:ui-monospace,Menlo,monospace; white-space:nowrap; }}
  .desc {{ color:#334155; max-width:380px; }}
  .num {{ text-align:right; white-space:nowrap; font-variant-numeric:tabular-nums; }}
  .nulo {{ color:#94a3b8; font-style:italic; }}
  footer {{ padding:14px 32px; color:#64748b; font-size:12px; border-top:1px solid #e2e8f0; }}
</style></head><body><div class="tarjeta">
  <header>
    <h1>Catálogo de la base de datos</h1>
    <div class="sub">Documentos de la SEC incluidos en <b>{BD.name}</b></div>
    <div class="kpis">
      <div class="kpi"><b>{len(filas)}</b><span>documentos</span></div>
      <div class="kpi"><b>{len({f[1] for f in filas})}</b><span>empresas</span></div>
      <div class="kpi"><b>{f"{total_datos:,}".replace(",", ".")}</b><span>datos extraídos</span></div>
    </div>
  </header>
  <table>
    <thead><tr><th>Empresa</th><th>Tipo</th><th>Periodo</th><th>Descripción</th>
      <th style="text-align:right">Tamaño</th><th style="text-align:right">Datos</th></tr></thead>
    <tbody>{cuerpo}
    </tbody>
  </table>
  <footer>10-K = informe anual · 10-Q = informe trimestral · DEF 14A = documento de la junta de accionistas ·
    DEFA14A = material adicional para la junta</footer>
</div></body></html>""", encoding="utf-8")
print(f"Creado {SALIDA.relative_to(RAIZ)}")
