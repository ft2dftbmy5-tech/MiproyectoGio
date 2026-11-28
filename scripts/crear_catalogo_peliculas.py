"""Crea peliculas/README.md: catálogo con pósters de las películas de peliculas/tmdb_2020s.xlsx.

Las imágenes no se descargan: se enlazan desde el servidor de TMDB y GitHub las muestra.
Uso (desde la raíz del repositorio):
    python3 scripts/crear_catalogo_peliculas.py
"""

import html
from pathlib import Path

import openpyxl

RAIZ = Path(__file__).resolve().parent.parent
EXCEL = RAIZ / "peliculas" / "tmdb_2020s.xlsx"
SALIDA = RAIZ / "peliculas" / "README.md"
COLUMNAS = 4  # pósters por fila en la galería


def leer():
    hoja = openpyxl.load_workbook(EXCEL, read_only=True).active
    filas = list(hoja.iter_rows(values_only=True))
    cabecera = filas[0]
    return [dict(zip(cabecera, f)) for f in filas[1:] if f[0] is not None]


def millones(v):
    try:
        v = float(v)
    except (TypeError, ValueError):
        return "—"
    if v <= 0:
        return "—"
    return f"{v / 1e6:,.0f} M$".replace(",", ".")


def num(v, dec=1):
    try:
        return f"{float(v):.{dec}f}".replace(".", ",")
    except (TypeError, ValueError):
        return "—"


def esc(v):
    return html.escape(str(v or ""))


def galeria(pelis):
    out = ["<table>"]
    for i in range(0, len(pelis), COLUMNAS):
        out.append("<tr>")
        for p in pelis[i:i + COLUMNAS]:
            n = pelis.index(p) + 1
            genero = esc(str(p["generos"] or "").split(",")[0])
            out.append(
                f'<td align="center" valign="top" width="{100 // COLUMNAS}%">'
                f'<a href="#p{n}"><img src="{esc(p["poster_url"])}" width="160" alt="{esc(p["titulo"])}"></a><br>'
                f'<b>{n}. {esc(p["titulo"])}</b><br>'
                f'<sub>{esc(p["anio"])} · ⭐ {num(p["rating_promedio"])} · {genero}</sub></td>'
            )
        out.append("</tr>")
    out.append("</table>")
    return "\n".join(out)


def fichas(pelis):
    out = []
    for n, p in enumerate(pelis, 1):
        original = f" <i>({esc(p['titulo_original'])})</i>" if p["titulo_original"] != p["titulo"] else ""
        estado = "" if p["estado"] == "Released" else " · 🚧 En postproducción"
        out.append(f"""<a name="p{n}"></a>
<table><tr>
<td valign="top" width="180"><img src="{esc(p['poster_url'])}" width="170" alt="{esc(p['titulo'])}"></td>
<td valign="top">

### {n}. {esc(p['titulo'])}{original}

**{esc(p['anio'])}** · {esc(p['duracion_min'])} min · {esc(p['generos'])}{estado}

🎬 **Director:** {esc(p['director'])} &nbsp; 🎭 **Protagonista:** {esc(p['actor_principal'])}<br>
🌍 **País:** {esc(p['pais_origen'])} &nbsp; 🗣️ **Idioma original:** {esc(p['idioma_original'])}<br>
⭐ **Valoración:** {num(p['rating_promedio'])}/10 ({esc(p['num_votos'])} votos) &nbsp; 🔥 **Popularidad:** {num(p['popularidad'], 0)}<br>
💰 **Presupuesto:** {millones(p['presupuesto_usd'])} &nbsp; 🎟️ **Recaudación:** {millones(p['recaudacion_usd'])} &nbsp; 📈 **ROI:** {num(p['roi'], 2)}

{esc(p['sinopsis'])}

</td></tr></table>
""")
    return "\n".join(out)


def main():
    pelis = leer()
    anios = sorted({p["anio"] for p in pelis})
    texto = f"""# 🎬 Catálogo de películas (2020-2026)

**{len(pelis)} películas** de los años {anios[0]} a {anios[-1]}, ordenadas por **popularidad** (de más a menos).
Datos de TMDB (The Movie Database), del archivo [`tmdb_2020s.xlsx`](tmdb_2020s.xlsx).

👉 Toca un póster para ver la ficha completa de la película.

## Galería

{galeria(pelis)}

## Fichas

{fichas(pelis)}

---
*Catálogo generado con `python3 scripts/crear_catalogo_peliculas.py`. Pósters: TMDB.*
"""
    SALIDA.write_text(texto, encoding="utf-8")
    print(f"Creado {SALIDA.relative_to(RAIZ)} con {len(pelis)} películas")


if __name__ == "__main__":
    main()
