"""Catálogo de una base de datos con estilo "lista de canciones" (modo oscuro, acento verde).

Genera un HTML; la imagen PNG se saca después con un navegador (Playwright).
Uso (desde la raíz del repositorio):
    python3 scripts/crear_imagen_catalogo_oscuro.py <base.db> <salida.html> "<título>"
Ejemplo:
    python3 scripts/crear_imagen_catalogo_oscuro.py informes-financieros/informes_financieros.db \
        informes-financieros/catalogo.html "Informes financieros"
"""

import colorsys
import hashlib
import html
import sqlite3
import sys
from pathlib import Path

BD = Path(sys.argv[1])
SALIDA = Path(sys.argv[2])
TITULO = sys.argv[3] if len(sys.argv) > 3 else "Catálogo"

con = sqlite3.connect(BD)
filas = con.execute(
    """SELECT e.nombre, e.ticker, e.sector, d.tipo, d.periodo, d.descripcion, d.tamano_kb, d.num_datos
       FROM documentos d JOIN empresas e ON e.id = d.empresa_id ORDER BY d.num_datos DESC"""
).fetchall()
total_datos = sum(f[7] for f in filas)
total_mb = sum(f[6] for f in filas) / 1024


def miles(n):
    return f"{n:,}".replace(",", ".")


def portada(ticker):
    """Dos colores estables por empresa para su "portada"."""
    h = int(hashlib.md5(ticker.encode()).hexdigest()[:4], 16) / 0xFFFF
    a = colorsys.hls_to_rgb(h, 0.45, 0.65)
    b = colorsys.hls_to_rgb((h + 0.12) % 1, 0.28, 0.55)
    hexa = lambda c: "#" + "".join(f"{int(x * 255):02x}" for x in c)
    return hexa(a), hexa(b)


def nombre_bonito(n):
    return n.title().replace("Inc.", "Inc.").replace(", Inc", ", Inc") if n.isupper() else n


cuerpo = ""
for i, (nombre, ticker, sector, tipo, periodo, desc, kb, n) in enumerate(filas, 1):
    c1, c2 = portada(ticker)
    cuerpo += f"""
    <div class="fila">
      <div class="num">{i}</div>
      <div class="tema">
        <div class="cover" style="background:linear-gradient(135deg,{c1},{c2})">{ticker}</div>
        <div class="texto"><div class="titulo">{html.escape(nombre_bonito(nombre))}</div>
          <div class="artista"><span class="tag">{tipo}</span>{html.escape(sector or "")}</div></div>
      </div>
      <div class="album">Año fiscal hasta {periodo}</div>
      <div class="datos">{miles(n)}</div>
      <div class="dur">{f"{kb / 1024:.1f}".replace(".", ",")} MB</div>
    </div>"""

SALIDA.write_text(f"""<!doctype html><html lang="es"><head><meta charset="utf-8">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Figtree:wght@400;500;700;800&display=swap">
<style>
  :root {{ --bg:#121212; --panel:#181818; --fila:#1f1f1f; --texto:#ffffff; --gris:#a7a7a7; --linea:#2a2a2a; --verde:#1ed760; }}
  body {{ margin:0; background:var(--bg); font-family:Figtree,"Helvetica Neue",Helvetica,Arial,sans-serif; color:var(--texto); }}
  .tarjeta {{ width:1180px; background:var(--bg); overflow:hidden; }}
  .cabecera {{ display:flex; gap:28px; align-items:flex-end; padding:40px 32px 28px;
    background:linear-gradient(180deg,#1c6b45 0%,#164a33 55%,var(--bg) 100%); }}
  .portada-grande {{ width:200px; height:200px; flex:none; border-radius:6px; box-shadow:0 8px 40px rgba(0,0,0,.55);
    display:grid; grid-template-columns:1fr 1fr; overflow:hidden; }}
  .portada-grande div {{ display:grid; place-items:center; font-weight:800; font-size:20px; letter-spacing:.02em; color:rgba(255,255,255,.92); }}
  .etiqueta {{ font-size:14px; font-weight:500; }}
  h1 {{ margin:6px 0 14px; font-size:76px; line-height:1; font-weight:800; letter-spacing:-.04em; }}
  .meta {{ font-size:14px; color:#e6e6e6; }} .meta b {{ color:#fff; }} .meta .punto {{ margin:0 6px; }}
  .acciones {{ display:flex; align-items:center; gap:24px; padding:20px 32px 12px; }}
  .play {{ width:56px; height:56px; border-radius:50%; background:var(--verde); display:grid; place-items:center; }}
  .play svg {{ width:22px; height:22px; margin-left:3px; fill:#000; }}
  .acciones .mas {{ color:var(--gris); font-size:28px; letter-spacing:2px; line-height:1; }}
  .lista {{ padding:0 32px 24px; }}
  .cols, .fila {{ display:grid; grid-template-columns:40px minmax(0,4.2fr) minmax(0,2fr) 110px 90px; align-items:center; gap:16px; }}
  .cols {{ color:var(--gris); font-size:13px; letter-spacing:.06em; text-transform:uppercase; padding:8px 16px;
    border-bottom:1px solid var(--linea); margin-bottom:10px; }}
  .cols .der, .datos, .dur {{ text-align:right; }}
  .fila {{ padding:8px 16px; border-radius:6px; }}
  .fila:nth-child(odd) {{ background:rgba(255,255,255,.025); }}
  .num {{ color:var(--gris); font-size:16px; text-align:right; font-variant-numeric:tabular-nums; }}
  .tema {{ display:flex; align-items:center; gap:14px; min-width:0; }}
  .cover {{ width:48px; height:48px; flex:none; border-radius:4px; display:grid; place-items:center;
    font-size:11px; font-weight:800; letter-spacing:.03em; color:rgba(255,255,255,.95); }}
  .texto {{ min-width:0; }}
  .titulo {{ font-size:17px; font-weight:500; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }}
  .artista {{ font-size:14px; color:var(--gris); margin-top:2px; display:flex; align-items:center; gap:8px;
    white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }}
  .tag {{ background:#3e3e3e; color:#e0e0e0; font-size:10px; font-weight:700; padding:2px 5px; border-radius:3px; }}
  .album {{ color:var(--gris); font-size:14px; }}
  .datos, .dur {{ color:var(--gris); font-size:14px; font-variant-numeric:tabular-nums; }}
  .pie {{ color:#7a7a7a; font-size:12px; padding:14px 48px 26px; border-top:1px solid var(--linea); margin:0 32px; }}
</style></head><body><div class="tarjeta">
  <div class="cabecera">
    <div class="portada-grande">{"".join(f'<div style="background:linear-gradient(135deg,{portada(f[1])[0]},{portada(f[1])[1]})">{f[1]}</div>' for f in filas[:4])}</div>
    <div>
      <div class="etiqueta">Base de datos</div>
      <h1>{html.escape(TITULO)}</h1>
      <div class="meta"><b>{BD.name}</b><span class="punto">•</span>{len(filas)} informes<span class="punto">•</span>{miles(total_datos)} datos extraídos<span class="punto">•</span>{f"{total_mb:.1f}".replace(".", ",")} MB</div>
    </div>
  </div>
  <div class="acciones">
    <div class="play"><svg viewBox="0 0 24 24"><path d="M7 4v16l13-8z"/></svg></div>
    <div class="mas">•••</div>
  </div>
  <div class="lista">
    <div class="cols"><div class="der">#</div><div>Empresa</div><div>Periodo</div><div class="der">Datos</div><div class="der">Tamaño</div></div>
    {cuerpo}
  </div>
  <div class="pie">Ordenado por número de datos extraídos · 10-K = informe anual presentado ante la SEC</div>
</div></body></html>""", encoding="utf-8")
print(f"Creado {SALIDA}")
