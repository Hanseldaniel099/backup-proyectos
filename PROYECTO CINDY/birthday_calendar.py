"""
=============================================================
  Calendario de Cumpleaños - Hiberus Colombia
  Genera un PDF con 12 páginas (una por mes) con los
  cumpleaños del equipo, en estilo corporativo Hiberus.

  - Si existe el Excel, lo lee automáticamente.
  - Si no, usa los datos hardcodeados de respaldo.
=============================================================
"""

import datetime
from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

# ── Configuración ─────────────────────────────────────────────────────────────

EXCEL_PATH  = "Listado_para_cumpleaños_Tech_Colombia-Hiberus_abril_2026.xlsx"
OUTPUT_PATH = "Hiberus_Calendario_Cumpleanos_2026.pdf"

# Columnas (0-based) del Excel
COL_NOMBRE = 6
COL_FECHA  = 7

# ── Colores corporativos Hiberus ──────────────────────────────────────────────

HIBERUS_BLUE = HexColor("#003087")
HIBERUS_CYAN = HexColor("#00AEEF")
WHITE        = HexColor("#FFFFFF")
LIGHT_GRAY   = HexColor("#F4F6F9")
MID_GRAY     = HexColor("#D0D8E4")
TEXT_DARK    = HexColor("#1A1A2E")
ROW_ALT      = HexColor("#EBF4FB")

# ── Nombres de meses ──────────────────────────────────────────────────────────

MONTH_NAMES = {
    1: "ENERO",    2: "FEBRERO",   3: "MARZO",
    4: "ABRIL",    5: "MAYO",      6: "JUNIO",
    7: "JULIO",    8: "AGOSTO",    9: "SEPTIEMBRE",
    10: "OCTUBRE", 11: "NOVIEMBRE",12: "DICIEMBRE",
}

# ── Datos de respaldo (hardcoded) ─────────────────────────────────────────────

BIRTHDAYS_FALLBACK = {
    1:  [(14,"CESAR IVAN RODRIGUEZ SANCHEZ"),(21,"SEBASTIAN TABARQUINO NOREÑA"),
         (23,"LEONARDO ENRIQUE CASALLAS RODRIGUEZ"),(27,"WILLIAM ORLANDO RODRIGUEZ AMEZQUITA"),
         (28,"JUAN FELIPE CRUZ SANCHEZ"),(29,"BRAYAN SNEIDER CARANTON CASTIBLANCO")],
    2:  [(4,"LIBARDO BARBOSA VARGAS"),(7,"JUAN CARLOS CADAVID DIAZ"),
         (10,"JOSE RODOLFO GOMEZ GONZALEZ")],
    3:  [(3,"YOHANA MARITZA DAZA GUTIERREZ"),(9,"ANGELA LILIANA ANGARITA MARTINEZ"),
         (13,"CARLOS ANDRES PUERTO TALERO"),(15,"CRISTIAN ANDRES GRANADOS ACUÑA"),
         (15,"JESUS DAVID MONSALVE SILVA"),(16,"DIDIER DAVID SANTAMARIA BENITEZ"),
         (16,"EDWIN LEONARDO SARMIENTO LOPEZ"),(23,"CAMILO ANDRES ORJUELA DIAZ"),
         (23,"FRANCISCO TORRES ROMERO"),(30,"ANAIS GUERRERO DURAN")],
    4:  [(2,"EDWIN ENRIQUE RINCON FUENTES"),(7,"CARLOS ALBERTO RAMIREZ GUZMAN"),
         (14,"FERNANDO VLADIMIR CORTES GARCIA"),(24,"ALEJANDRO MARTINEZ GUTIERREZ"),
         (25,"HAROLD ENRIQUE CARRETERO GALE"),(25,"WILSON CORREDOR ESPITIA"),
         (30,"DIEGO LAUREANO GOMEZ HERRERA")],
    5:  [(9,"ALEX ALBERTO MONTAÑA GARCIA"),(9,"JENNIFER ASHLEY SUAREZ POSADA"),
         (18,"MAURICIO MANRIQUE BAIN"),(20,"GELVIS GIANCARLO MORALES GARCIA"),
         (24,"CARLOS ALFONSO GOMEZ CHAVES"),(25,"CARLOS ANDRES AMOROCHO AMOROCHO"),
         (29,"CLAUDIA MILENA CARDENAS MARTINEZ")],
    6:  [(14,"BRAYAN STIVEN HILARION TORRES"),(24,"ANDRES FELIPE SAMANIEGO PEREZ"),
         (24,"MAIRA ALEJANDRA OLAYA ROJAS"),(29,"CINDY ANDREINA CARRILLO GUERRERO")],
    7:  [(7,"SEBASTIAN ESTIVEN HERNANDEZ MOYANO"),(15,"CRISTIAN DANIEL ORTIZ CARABALLO"),
         (16,"MARIA ANDREA PINEDA FONSECA"),(16,"VICTOR MANUEL SICACHA CARDENAS"),
         (27,"YURALI ALEXANDRA CASTILLO MANSO"),(28,"JEAN CARLOS MONROY ARANDA"),
         (29,"GUSTAVO ROGER MORAN LASSO"),(30,"EDGAR CAMILO CASTAÑEDA AGUIRRE")],
    8:  [(1,"GABRIEL ANDRES CASTILLO GARCIA"),(2,"EDDIE ENRIQUE LEUDO ASPRILLA"),
         (6,"EDWIN GIOVANNY DIAZ RODRIGUEZ"),(8,"ALEXANDER ESCOBAR VELASQUEZ"),
         (13,"ALEXANDER MOLINA SANCHEZ"),(15,"WILLIAM PARRA MEDINA")],
    9:  [(2,"THOMAS DAVID GRACIA MEDINA"),(5,"FREDDY JAVIER CASTRO MARTINEZ"),
         (9,"EXELL ENRIQUE FRANKLIN JIMENEZ"),(10,"LUZ DARY DIAZ SOLANO"),
         (14,"JULIO CESAR PACHECO ACOSTA"),(14,"NELSON GUIOVANNI VARGAS OTALORA"),
         (16,"ANDRES FELIPE ZAPATA ROZO"),(22,"FAUSTO DAMIAN CADENA RODRIGUEZ"),
         (28,"ANDRES QUIJANO DIAZ"),(28,"JOSUE URAN MADRIGAL"),
         (28,"NICOLE VALENTINA ROMERO POLO"),(29,"DUMAR YESID BALANTA VIAFARA")],
    10: [(3,"NATALIA ANDREA RUIZ LARA"),(8,"MARIA FERNANDA SOLORZANO CARDENAS"),
         (10,"FREDY ALEJANDRO QUEVEDO HIGUERA"),(14,"CAMILO ALBERTO RIVERA CHARRY"),
         (14,"JESSICA NATALY PARRA CIFUENTES"),(15,"ANDRES MAURICIO RIVERA BARRETO"),
         (24,"SANDRO ESTEBAN MONGUI BUITRAGO"),(24,"SERGIO OTONIEL CELIS ROJAS"),
         (29,"JUAN DAVID HERNANDEZ RAMIREZ")],
    11: [(6,"IVAN DIEGO HERREÑO GONZALEZ"),(12,"DIEGO FELIPE PEREZ MONTAÑA"),
         (13,"ALEJANDRO MONTOYA QUINTERO"),(22,"MOISES DE JESUS DE LA HOZ GONZALEZ")],
    12: [(1,"JULIAN DAVID SANCHEZ GIRALDO"),(2,"ARMIN FUQUEN PICO"),
         (5,"HANSEL DANIEL BERNAL ARISTIZABAL"),(6,"CAMILO ANDRES LOPEZ SARMIENTO"),
         (8,"AMAURY FELIPE QUIÑONEZ SANDOVAL"),(11,"CAMILO ANDRES VARGAS TRIANA"),
         (17,"GABRIEL JESUS OZUNA JULIO"),(17,"SANTIAGO PACHON MORENO"),
         (27,"DIEGO SAMUEL ESPITIA MONTENEGRO")],
}

# ── Leer Excel (opcional) ─────────────────────────────────────────────────────

def leer_cumpleanos_excel(excel_path: str) -> dict:
    """Lee el Excel y devuelve {mes: [(dia, nombre), ...]} ordenado por día."""
    from openpyxl import load_workbook
    wb = load_workbook(excel_path, read_only=True)
    ws = wb.active
    birthdays = {m: [] for m in range(1, 13)}
    for i, row in enumerate(ws.iter_rows(values_only=True)):
        if i == 0:
            continue
        fecha  = row[COL_FECHA]
        nombre = row[COL_NOMBRE]
        if isinstance(fecha, datetime.datetime) and nombre:
            birthdays[fecha.month].append((fecha.day, str(nombre).strip()))
    for mes in birthdays:
        birthdays[mes].sort()
    return birthdays


def cargar_datos(excel_path: str) -> dict:
    """Intenta leer el Excel; si no existe o falla, usa datos de respaldo."""
    if Path(excel_path).exists():
        try:
            datos = leer_cumpleanos_excel(excel_path)
            total = sum(len(v) for v in datos.values())
            if total > 0:
                print(f"  Excel cargado: {total} personas encontradas.")
                return datos
            else:
                print("  Excel vacío. Usando datos de respaldo.")
        except Exception as e:
            print(f"  Error leyendo Excel ({e}). Usando datos de respaldo.")
    else:
        print(f"  Excel no encontrado: '{excel_path}'. Usando datos de respaldo.")
    return BIRTHDAYS_FALLBACK


# ── Dibujar una página ────────────────────────────────────────────────────────

def draw_page(c: canvas.Canvas, month_num: int, people: list):
    W, H = A4

    # Fondo blanco
    c.setFillColor(WHITE)
    c.rect(0, 0, W, H, fill=1, stroke=0)

    # ── Cabecera azul ─────────────────────────────────────────────────────────
    header_h = 200
    c.setFillColor(HIBERUS_BLUE)
    c.rect(0, H - header_h, W, header_h, fill=1, stroke=0)

    # Franja cyan inferior de la cabecera
    c.setFillColor(HIBERUS_CYAN)
    c.rect(0, H - header_h - 6, W, 6, fill=1, stroke=0)

    # Puntos decorativos top-right
    for (x, y, r) in [(W - 40, H - 30, 8), (W - 65, H - 50, 5), (W - 25, H - 70, 4)]:
        c.setFillColor(HIBERUS_CYAN)
        c.circle(x, y, r, fill=1, stroke=0)

    # Texto cabecera: empresa
    c.setFillColor(WHITE)
    c.setFont("Helvetica-Bold", 13)
    c.drawString(40, H - 45, "Hiberus")

    # Título
    c.setFont("Helvetica-Bold", 28)
    c.drawCentredString(W / 2, H - 90, "¡FELIZ CUMPLEANOS!")

    # Mes
    c.setFillColor(HIBERUS_CYAN)
    c.setFont("Helvetica-Bold", 52)
    c.drawCentredString(W / 2, H - 150, MONTH_NAMES[month_num])

    # Subtítulo
    c.setFillColor(WHITE)
    c.setFont("Helvetica", 11)
    c.drawCentredString(W / 2, H - 178, "Desde Hiberus te acompanamos en tu dia")

    # ── Tabla de cumpleaños ───────────────────────────────────────────────────
    top_table   = H - header_h - 6 - 20
    bottom_area = 85
    available_h = top_table - bottom_area

    row_h = min(28, available_h / max(len(people), 1))
    row_h = max(row_h, 22)

    y = top_table - 10

    for i, (day, name) in enumerate(people):
        bg = ROW_ALT if i % 2 == 0 else WHITE
        c.setFillColor(bg)
        c.rect(30, y - row_h + 4, W - 60, row_h, fill=1, stroke=0)

        # Pastilla de día
        c.setFillColor(HIBERUS_CYAN)
        c.roundRect(36, y - row_h + 8, 38, row_h - 10, 4, fill=1, stroke=0)

        c.setFillColor(WHITE)
        c.setFont("Helvetica-Bold", 12)
        c.drawCentredString(55, y - row_h + 15, str(day))

        # Separador vertical sutil
        c.setStrokeColor(MID_GRAY)
        c.setLineWidth(0.5)
        c.line(84, y - row_h / 2 + 4, 86, y - row_h / 2 + 4)

        # Nombre
        c.setFillColor(TEXT_DARK)
        c.setFont("Helvetica", 10.5)
        c.drawString(92, y - row_h + 15, name)

        y -= row_h

    # Línea divisora footer
    c.setStrokeColor(HIBERUS_CYAN)
    c.setLineWidth(1.5)
    c.line(30, bottom_area - 5, W - 30, bottom_area - 5)

    # ── Footer ────────────────────────────────────────────────────────────────
    c.setFillColor(HIBERUS_BLUE)
    c.setFont("Helvetica-Bold", 9)
    c.drawCentredString(W / 2, bottom_area - 22, "¡Recuerda solicitar el beneficio 'Mi Cumple'!")

    c.setFillColor(HIBERUS_CYAN)
    c.setFont("Helvetica-Bold", 9)
    c.drawCentredString(W / 2, bottom_area - 36, "Equipo People . Hiberus Colombia")

    # Badge de número de mes
    c.setFillColor(HIBERUS_BLUE)
    c.circle(W - 30, 28, 14, fill=1, stroke=0)
    c.setFillColor(WHITE)
    c.setFont("Helvetica-Bold", 9)
    c.drawCentredString(W - 30, 24, str(month_num))


# ── Generar PDF ───────────────────────────────────────────────────────────────

def generar_pdf(excel_path: str, output_path: str):
    print(f"\n📖 Cargando datos...")
    birthdays = cargar_datos(excel_path)

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)

    print(f"📄 Generando PDF: {output_path}")
    c = canvas.Canvas(output_path, pagesize=A4)
    c.setTitle("Calendario de Cumpleanos 2026 - Hiberus Colombia")
    c.setAuthor("Hiberus Colombia - People")

    for month in range(1, 13):
        people = birthdays.get(month, [])
        draw_page(c, month, people)
        c.showPage()
        print(f"  ✅ {MONTH_NAMES[month]:<12} ({len(people)} cumpleanos)")

    c.save()
    print(f"\n🎉 PDF generado: {Path(output_path).resolve()}")


# ── Punto de entrada ──────────────────────────────────────────────────────────

if __name__ == "__main__":
    generar_pdf(EXCEL_PATH, OUTPUT_PATH)