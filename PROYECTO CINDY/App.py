"""
Servidor Flask - Calendario de Cumpleaños Hiberus Colombia
Ejecutar: python app.py
Luego abrir: http://localhost:5000
"""

import datetime
import json
import os
from pathlib import Path

from flask import Flask, jsonify, request, send_file, send_from_directory

app = Flask(__name__, static_folder="static")

# ── Archivos de datos ─────────────────────────────────────────────────────────
DATA_FILE    = "cumpleanos_data.json"
HISTORY_FILE = "historial_cambios.json"
PDF_OUTPUT   = "Hiberus_Calendario_Cumpleanos_2026.pdf"
EXCEL_PATH   = "Listado_para_cumpleaños_Tech_Colombia-Hiberus_abril_2026.xlsx"
LOGO_PATH    = os.path.join(os.getcwd(), "static", "logo_hiberus.jpg")

MONTH_NAMES = {
    1:"Enero",2:"Febrero",3:"Marzo",4:"Abril",5:"Mayo",6:"Junio",
    7:"Julio",8:"Agosto",9:"Septiembre",10:"Octubre",11:"Noviembre",12:"Diciembre"
}

# ── Datos de respaldo ─────────────────────────────────────────────────────────
BIRTHDAYS_FALLBACK = [
    {"id":1,"nombre":"CARLOS ANDRES AMOROCHO AMOROCHO","dia":25,"mes":5},
    {"id":2,"nombre":"ANGELA LILIANA ANGARITA MARTINEZ","dia":9,"mes":3},
    {"id":3,"nombre":"DUMAR YESID BALANTA VIAFARA","dia":29,"mes":9},
    {"id":4,"nombre":"LIBARDO BARBOSA VARGAS","dia":4,"mes":2},
    {"id":5,"nombre":"HANSEL DANIEL BERNAL ARISTIZABAL","dia":5,"mes":12},
    {"id":6,"nombre":"JUAN CARLOS CADAVID DIAZ","dia":7,"mes":2},
    {"id":7,"nombre":"FAUSTO DAMIAN CADENA RODRIGUEZ","dia":22,"mes":9},
    {"id":8,"nombre":"CLAUDIA MILENA CARDENAS MARTINEZ","dia":29,"mes":5},
    {"id":9,"nombre":"HAROLD ENRIQUE CARRETERO GALE","dia":25,"mes":4},
    {"id":10,"nombre":"BRAYAN SNEIDER CARANTON CASTIBLANCO","dia":29,"mes":1},
    {"id":11,"nombre":"CINDY ANDREINA CARRILLO GUERRERO","dia":29,"mes":6},
    {"id":12,"nombre":"EDGAR CAMILO CASTAÑEDA AGUIRRE","dia":30,"mes":7},
    {"id":13,"nombre":"GABRIEL ANDRES CASTILLO GARCIA","dia":1,"mes":8},
    {"id":14,"nombre":"YURALI ALEXANDRA CASTILLO MANSO","dia":27,"mes":7},
    {"id":15,"nombre":"SERGIO OTONIEL CELIS ROJAS","dia":24,"mes":10},
    {"id":16,"nombre":"WILSON CORREDOR ESPITIA","dia":25,"mes":4},
    {"id":17,"nombre":"FERNANDO VLADIMIR CORTES GARCIA","dia":14,"mes":4},
    {"id":18,"nombre":"JUAN FELIPE CRUZ SANCHEZ","dia":28,"mes":1},
    {"id":19,"nombre":"YOHANA MARITZA DAZA GUTIERREZ","dia":3,"mes":3},
    {"id":20,"nombre":"LUZ DARY DIAZ SOLANO","dia":10,"mes":9},
    {"id":21,"nombre":"EDWIN GIOVANNY DIAZ RODRIGUEZ","dia":6,"mes":8},
    {"id":22,"nombre":"MOISES DE JESUS DE LA HOZ GONZALEZ","dia":22,"mes":11},
    {"id":23,"nombre":"DIEGO SAMUEL ESPITIA MONTENEGRO","dia":27,"mes":12},
    {"id":24,"nombre":"ALEXANDER ESCOBAR VELASQUEZ","dia":8,"mes":8},
    {"id":25,"nombre":"EXELL ENRIQUE FRANKLIN JIMENEZ","dia":9,"mes":9},
    {"id":26,"nombre":"ARMIN FUQUEN PICO","dia":2,"mes":12},
    {"id":27,"nombre":"CARLOS ALFONSO GOMEZ CHAVES","dia":24,"mes":5},
    {"id":28,"nombre":"DIEGO LAUREANO GOMEZ HERRERA","dia":30,"mes":4},
    {"id":29,"nombre":"JOSE RODOLFO GOMEZ GONZALEZ","dia":10,"mes":2},
    {"id":30,"nombre":"THOMAS DAVID GRACIA MEDINA","dia":2,"mes":9},
    {"id":31,"nombre":"CRISTIAN ANDRES GRANADOS ACUÑA","dia":15,"mes":3},
    {"id":32,"nombre":"ANAIS GUERRERO DURAN","dia":30,"mes":3},
    {"id":33,"nombre":"JUAN DAVID HERNANDEZ RAMIREZ","dia":29,"mes":10},
    {"id":34,"nombre":"SEBASTIAN ESTIVEN HERNANDEZ MOYANO","dia":7,"mes":7},
    {"id":35,"nombre":"IVAN DIEGO HERREÑO GONZALEZ","dia":6,"mes":11},
    {"id":36,"nombre":"BRAYAN STIVEN HILARION TORRES","dia":14,"mes":6},
    {"id":37,"nombre":"EDDIE ENRIQUE LEUDO ASPRILLA","dia":2,"mes":8},
    {"id":38,"nombre":"CAMILO ANDRES LOPEZ SARMIENTO","dia":6,"mes":12},
    {"id":39,"nombre":"MAURICIO MANRIQUE BAIN","dia":18,"mes":5},
    {"id":40,"nombre":"ALEJANDRO MARTINEZ GUTIERREZ","dia":24,"mes":4},
    {"id":41,"nombre":"ALEJANDRO MONTOYA QUINTERO","dia":13,"mes":11},
    {"id":42,"nombre":"ALEX ALBERTO MONTAÑA GARCIA","dia":9,"mes":5},
    {"id":43,"nombre":"GELVIS GIANCARLO MORALES GARCIA","dia":20,"mes":5},
    {"id":44,"nombre":"JEAN CARLOS MONROY ARANDA","dia":28,"mes":7},
    {"id":45,"nombre":"ALEXANDER MOLINA SANCHEZ","dia":13,"mes":8},
    {"id":46,"nombre":"SANDRO ESTEBAN MONGUI BUITRAGO","dia":24,"mes":10},
    {"id":47,"nombre":"GUSTAVO ROGER MORAN LASSO","dia":29,"mes":7},
    {"id":48,"nombre":"JESUS DAVID MONSALVE SILVA","dia":15,"mes":3},
    {"id":49,"nombre":"FREDDY JAVIER CASTRO MARTINEZ","dia":5,"mes":9},
    {"id":50,"nombre":"JULIO CESAR PACHECO ACOSTA","dia":14,"mes":9},
    {"id":51,"nombre":"SANTIAGO PACHON MORENO","dia":17,"mes":12},
    {"id":52,"nombre":"WILLIAM PARRA MEDINA","dia":15,"mes":8},
    {"id":53,"nombre":"JESSICA NATALY PARRA CIFUENTES","dia":14,"mes":10},
    {"id":54,"nombre":"MARIA ANDREA PINEDA FONSECA","dia":16,"mes":7},
    {"id":55,"nombre":"CARLOS ANDRES PUERTO TALERO","dia":13,"mes":3},
    {"id":56,"nombre":"FREDY ALEJANDRO QUEVEDO HIGUERA","dia":10,"mes":10},
    {"id":57,"nombre":"ANDRES QUIJANO DIAZ","dia":28,"mes":9},
    {"id":58,"nombre":"AMAURY FELIPE QUIÑONEZ SANDOVAL","dia":8,"mes":12},
    {"id":59,"nombre":"CARLOS ALBERTO RAMIREZ GUZMAN","dia":7,"mes":4},
    {"id":60,"nombre":"EDWIN ENRIQUE RINCON FUENTES","dia":2,"mes":4},
    {"id":61,"nombre":"ANDRES MAURICIO RIVERA BARRETO","dia":15,"mes":10},
    {"id":62,"nombre":"CAMILO ALBERTO RIVERA CHARRY","dia":14,"mes":10},
    {"id":63,"nombre":"CESAR IVAN RODRIGUEZ SANCHEZ","dia":14,"mes":1},
    {"id":64,"nombre":"WILLIAM ORLANDO RODRIGUEZ AMEZQUITA","dia":27,"mes":1},
    {"id":65,"nombre":"NICOLE VALENTINA ROMERO POLO","dia":28,"mes":9},
    {"id":66,"nombre":"NATALIA ANDREA RUIZ LARA","dia":3,"mes":10},
    {"id":67,"nombre":"ANDRES FELIPE SAMANIEGO PEREZ","dia":24,"mes":6},
    {"id":68,"nombre":"JULIAN DAVID SANCHEZ GIRALDO","dia":1,"mes":12},
    {"id":69,"nombre":"DIDIER DAVID SANTAMARIA BENITEZ","dia":16,"mes":3},
    {"id":70,"nombre":"EDWIN LEONARDO SARMIENTO LOPEZ","dia":16,"mes":3},
    {"id":71,"nombre":"VICTOR MANUEL SICACHA CARDENAS","dia":16,"mes":7},
    {"id":72,"nombre":"MARIA FERNANDA SOLORZANO CARDENAS","dia":8,"mes":10},
    {"id":73,"nombre":"JENNIFER ASHLEY SUAREZ POSADA","dia":9,"mes":5},
    {"id":74,"nombre":"SEBASTIAN TABARQUINO NOREÑA","dia":21,"mes":1},
    {"id":75,"nombre":"FRANCISCO TORRES ROMERO","dia":23,"mes":3},
    {"id":76,"nombre":"JOSUE URAN MADRIGAL","dia":28,"mes":9},
    {"id":77,"nombre":"CAMILO ANDRES VARGAS TRIANA","dia":11,"mes":12},
    {"id":78,"nombre":"NELSON GUIOVANNI VARGAS OTALORA","dia":14,"mes":9},
    {"id":79,"nombre":"ANDRES FELIPE ZAPATA ROZO","dia":16,"mes":9},
    {"id":80,"nombre":"LEONARDO ENRIQUE CASALLAS RODRIGUEZ","dia":23,"mes":1},
    {"id":81,"nombre":"MAIRA ALEJANDRA OLAYA ROJAS","dia":24,"mes":6},
    {"id":82,"nombre":"CAMILO ANDRES ORJUELA DIAZ","dia":23,"mes":3},
    {"id":83,"nombre":"CRISTIAN DANIEL ORTIZ CARABALLO","dia":15,"mes":7},
    {"id":84,"nombre":"GABRIEL JESUS OZUNA JULIO","dia":17,"mes":12},
    # ← id 85 eliminado (William Parra duplicado)
]

# ── Helpers de datos ──────────────────────────────────────────────────────────

def load_data():
    if Path(DATA_FILE).exists():
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    try:
        import datetime as dt
        from openpyxl import load_workbook
        wb = load_workbook(EXCEL_PATH, read_only=True)
        ws = wb.active
        records = []
        idx = 1
        for i, row in enumerate(ws.iter_rows(values_only=True)):
            if i == 0: continue
            fecha  = row[7]
            nombre = row[6]
            if isinstance(fecha, dt.datetime) and nombre:
                records.append({"id": idx, "nombre": str(nombre).strip(),
                                 "dia": fecha.day, "mes": fecha.month})
                idx += 1
        if records:
            save_data(records)
            return records
    except Exception:
        pass
    save_data(BIRTHDAYS_FALLBACK)
    return BIRTHDAYS_FALLBACK

def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def load_history():
    if Path(HISTORY_FILE).exists():
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

def add_history(accion, detalle, usuario="Admin"):
    history = load_history()
    history.insert(0, {
        "fecha": datetime.datetime.now().strftime("%d/%m/%Y %H:%M:%S"),
        "accion": accion,
        "detalle": detalle,
        "usuario": usuario
    })
    history = history[:100]
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(history, f, ensure_ascii=False, indent=2)

def next_id(data):
    return max((r["id"] for r in data), default=0) + 1

# ── Rutas API ─────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    return send_from_directory("static", "index.html")

@app.route("/api/personas", methods=["GET"])
def get_personas():
    data = load_data()
    mes = request.args.get("mes", type=int)
    search = request.args.get("q", "").upper()
    if mes:
        data = [r for r in data if r["mes"] == mes]
    if search:
        data = [r for r in data if search in r["nombre"].upper()]
    data = sorted(data, key=lambda x: (x["mes"], x["dia"]))
    return jsonify(data)

@app.route("/api/personas", methods=["POST"])
def create_persona():
    data = load_data()
    body = request.json
    nueva = {
        "id": next_id(data),
        "nombre": body["nombre"].upper().strip(),
        "dia": int(body["dia"]),
        "mes": int(body["mes"])
    }
    data.append(nueva)
    save_data(data)
    add_history("➕ Agregado", f"{nueva['nombre']} — {nueva['dia']} de {MONTH_NAMES[nueva['mes']]}")
    return jsonify(nueva), 201

@app.route("/api/personas/<int:pid>", methods=["PUT"])
def update_persona(pid):
    data = load_data()
    body = request.json
    body = request.json
    for r in data:
        if r["id"] == pid:
            old = f"{r['nombre']} — {r['dia']} de {MONTH_NAMES[r['mes']]}"
            r["nombre"] = body["nombre"].upper().strip()
            r["dia"]    = int(body["dia"])
            r["mes"]    = int(body["mes"])
            new = f"{r['nombre']} — {r['dia']} de {MONTH_NAMES[r['mes']]}"
            save_data(data)
            add_history("✏️ Editado", f"{old}  →  {new}")
            return jsonify(r)
    return jsonify({"error": "No encontrado"}), 404

@app.route("/api/personas/<int:pid>", methods=["DELETE"])
def delete_persona(pid):
    data = load_data()
    for i, r in enumerate(data):
        if r["id"] == pid:
            removed = data.pop(i)
            save_data(data)
            add_history("🗑️ Eliminado", f"{removed['nombre']} — {removed['dia']} de {MONTH_NAMES[removed['mes']]}")
            return jsonify({"ok": True})
    return jsonify({"error": "No encontrado"}), 404

@app.route("/api/historial", methods=["GET"])
def get_historial():
    return jsonify(load_history())

@app.route("/api/generar-pdf", methods=["POST"])
def generar_pdf():
    try:
        from birthday_calendar import generar_pdf as gen
        gen(EXCEL_PATH, PDF_OUTPUT)
        add_history("📄 PDF Generado", "Calendario 2026 regenerado exitosamente")
        return jsonify({"ok": True})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/descargar-pdf", methods=["GET"])
def descargar_pdf():
    if not Path(PDF_OUTPUT).exists():
        try:
            data = load_data()
            _generar_pdf_desde_datos(data)
        except Exception as e:
            return jsonify({"error": "PDF no encontrado. Genéralo primero."}), 404
    return send_file(PDF_OUTPUT, as_attachment=True,
                     download_name="Hiberus_Calendario_Cumpleanos_2026.pdf")

def _generar_pdf_desde_datos(data):
    from fpdf import FPDF

    FONT_DIR   = os.path.join(os.getcwd(), "static", "fonts")
    LOGO_PATH_ = os.path.join(os.getcwd(), "static", "logo_hiberus.jpg")
    logo_disponible = Path(LOGO_PATH_).exists()

    birthdays = {m: [] for m in range(1, 13)}
    for r in data:
        birthdays[r["mes"]].append((r["dia"], r["nombre"], r.get("cargo", "")))
    for m in birthdays:
        birthdays[m].sort()

    W, H = 210, 297

    pdf = FPDF(orientation="P", unit="mm", format="A4")
    pdf.set_auto_page_break(auto=False)

    pdf.add_font("Regular", "", os.path.join(FONT_DIR, "DejaVuSans.ttf"))
    pdf.add_font("Bold",    "", os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf"))
    pdf.add_font("Emoji",   "", os.path.join(FONT_DIR, "NotoColorEmoji.ttf"))

    def hex_to_rgb(h):
        h = h.lstrip("#")
        return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))

    BLUE       = "#003087"
    CYAN       = "#00AEEF"
    CYAN_LIGHT = "#EBF4FB"
    CYAN_MID   = "#B5D4F4"
    WHITE      = "#FFFFFF"
    GRAY_LIGHT = "#D0D8E4"
    GOLD       = "#FFD700"
    PINK_DOT   = "#FF6B9D"

    def fill(color):
        r, g, b = hex_to_rgb(color)
        pdf.set_fill_color(r, g, b)

    def stroke(color):
        r, g, b = hex_to_rgb(color)
        pdf.set_draw_color(r, g, b)

    def text_color(color):
        r, g, b = hex_to_rgb(color)
        pdf.set_text_color(r, g, b)

    def rounded_rect(x, y, w, h, r, fill_color, stroke_color=None):
        fill(fill_color)
        if stroke_color:
            stroke(stroke_color)
            pdf.set_line_width(0.2)
            style = "FD"
        else:
            stroke(fill_color)
            pdf.set_line_width(0)
            style = "F"
        pdf.rect(x, y, w, h, style=style)

    def circle_dec(x, y, r, color, alpha):
        fill(color)
        with pdf.local_context(fill_opacity=alpha):
            pdf.ellipse(x - r, y - r, r*2, r*2, style="F")

    HEADER_H = 72

    for month in range(1, 13):
        people = birthdays[month]
        pdf.add_page()

        # ── Fondo blanco ──────────────────────────────────────────
        fill(WHITE)
        pdf.rect(0, 0, W, H, style="F")

        # ── Header azul ───────────────────────────────────────────
        fill(BLUE)
        pdf.rect(0, 0, W, HEADER_H, style="F")

        # Círculos decorativos header
        circle_dec(W-14, 10,  9, CYAN, 0.18)
        circle_dec(W-6,  18,  5, CYAN, 0.25)
        circle_dec(W-20, 20,  3, CYAN, 0.15)
        circle_dec(20,    8,  6, CYAN, 0.12)
        circle_dec(12,   17,  3, CYAN, 0.18)

        # Dots confetti
        dots = [
            (33,  17, 1.3, CYAN,     0.6),
            (60,  22, 1.0, GOLD,     0.7),
            (W/2,  9, 1.2, PINK_DOT, 0.6),
            (W-33,17, 1.3, CYAN,     0.5),
            (W-18,12, 1.0, GOLD,     0.6),
        ]
        for dx, dy, dr, dcol, dalpha in dots:
            fill(dcol)
            with pdf.local_context(fill_opacity=dalpha):
                pdf.ellipse(dx-dr, dy-dr, dr*2, dr*2, style="F")

        # Logo
        if logo_disponible:
            pdf.image(LOGO_PATH_, x=5, y=5, w=40, h=40)

        # Número de página
        fill(CYAN)
        pdf.ellipse(W-12, 6, 10, 10, style="F")
        text_color(WHITE)
        pdf.set_font("Bold", size=8)
        pdf.set_xy(W-17, 8)
        pdf.cell(10, 5, str(month), align="C")

        # Título
        text_color(WHITE)
        pdf.set_font("Bold", size=14)
        pdf.set_xy(0, 28)
        pdf.cell(W, 7, "¡FELIZ CUMPLEAÑOS!", align="C")

        # Mes grande
        text_color(CYAN)
        pdf.set_font("Bold", size=36)
        pdf.set_xy(0, 36)
        pdf.cell(W, 18, MONTH_NAMES[month], align="C")

        # Subtítulo
        text_color(CYAN_MID)
        pdf.set_font("Regular", size=8)
        pdf.set_xy(0, 56)
        pdf.cell(W, 5, "Desde Hiberus te acompañamos en tu día especial", align="C")

        # Barra cyan divisora
        fill(CYAN)
        pdf.rect(0, HEADER_H, W, 1.5, style="F")

        # ── Subheader ─────────────────────────────────────────────
        fill(CYAN_LIGHT)
        pdf.rect(8, HEADER_H+4, 12, 12, style="F")

        pdf.set_font("Emoji", size=10)
        text_color(CYAN)
        pdf.set_xy(8, HEADER_H+5)
        pdf.cell(12, 8, "🎂", align="C")

        text_color(BLUE)
        pdf.set_font("Bold", size=10)
        pdf.set_xy(22, HEADER_H+5)
        pdf.cell(80, 5, "Cumpleaños del mes")

        text_color(CYAN)
        pdf.set_font("Regular", size=8)
        total_txt = f"{len(people)} persona{'s' if len(people)!=1 else ''} celebra{'n' if len(people)!=1 else ''} este mes"
        pdf.set_xy(22, HEADER_H+11)
        pdf.cell(80, 4, total_txt)

        # ── Tabla ─────────────────────────────────────────────────
        MARGIN    = 8
        TABLE_W   = W - 2*MARGIN
        TOP_TABLE = HEADER_H + 20
        BOTTOM_END= H - 22
        AVAILABLE = BOTTOM_END - TOP_TABLE

        ROW_H = max(10, min(16, AVAILABLE / len(people))) if people else 16

        for i, entry in enumerate(people):
            day  = entry[0]
            name = entry[1]
            role = entry[2] if len(entry) > 2 else ""

            y_row = TOP_TABLE + (i * ROW_H)
            bg    = CYAN_LIGHT if i % 2 == 0 else WHITE
            rounded_rect(MARGIN, y_row, TABLE_W, ROW_H - 0.5, 2, bg,
                         stroke_color=GRAY_LIGHT if i % 2 != 0 else None)

            # Badge día
            badge_col = CYAN if i % 2 == 0 else BLUE
            badge_h   = ROW_H - 3
            badge_y   = y_row + 1.5
            rounded_rect(MARGIN+2, badge_y, 13, badge_h, 1.5, badge_col)
            text_color(WHITE)
            pdf.set_font("Bold", size=8 if ROW_H < 13 else 9)
            pdf.set_xy(MARGIN+2, badge_y + badge_h/2 - 3)
            pdf.cell(13, 5, str(day).zfill(2), align="C")

            # Nombre
            row_center = y_row + ROW_H/2
            text_color(BLUE)
            pdf.set_font("Bold", size=7 if ROW_H < 13 else 8.5)
            if role:
                pdf.set_xy(MARGIN+17, row_center - 4)
                pdf.cell(TABLE_W - 30, 4, name)
                text_color(CYAN)
                pdf.set_font("Regular", size=6.5)
                pdf.set_xy(MARGIN+17, row_center + 1)
                pdf.cell(TABLE_W - 30, 3, role)
            else:
                pdf.set_xy(MARGIN+17, row_center - 3)
                pdf.cell(TABLE_W - 30, 5, name)

            # Emoji derecha
            pdf.set_font("Emoji", size=9 if ROW_H < 13 else 11)
            text_color(CYAN if i % 2 == 0 else BLUE)
            pdf.set_xy(W - MARGIN - 10, row_center - 4)
            pdf.cell(8, 7, "🎉" if i % 2 == 0 else "🎂", align="C")

        # ── Footer ────────────────────────────────────────────────
        stroke(CYAN)
        pdf.set_line_width(0.4)
        pdf.line(MARGIN, H-20, W-MARGIN, H-20)

        text_color(BLUE)
        pdf.set_font("Bold", size=7)
        pdf.set_xy(0, H-18)
        pdf.cell(W, 4, "Recuerda solicitar el beneficio Mi Cumple!", align="C")

        text_color(CYAN)
        pdf.set_font("Bold", size=7)
        pdf.set_xy(0, H-13)
        pdf.cell(W, 4, "Equipo People · Hiberus Colombia", align="C")

        if logo_disponible:
            pdf.image(LOGO_PATH_, x=W/2 - 4.5, y=H-9, w=9, h=9)

    pdf.output(PDF_OUTPUT)
    add_history("📄 PDF Generado", "Calendario 2026 generado desde la app")

@app.route("/api/generar-y-descargar", methods=["POST"])
def generar_y_descargar():
    print(f"🖼️  LOGO_PATH = {LOGO_PATH}")
    print(f"🖼️  Logo existe = {Path(LOGO_PATH).exists()}")
    print(f"🖼️  CWD = {os.getcwd()}")
    data = load_data()
    _generar_pdf_desde_datos(data)
    return send_file(PDF_OUTPUT, as_attachment=True,
                     download_name="Hiberus_Calendario_Cumpleanos_2026.pdf")

if __name__ == "__main__":
    os.makedirs("static", exist_ok=True)
    print("\n🚀 Servidor iniciado en: http://localhost:5000\n")
    app.run(debug=True, port=5000)