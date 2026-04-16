import tkinter as tk
from tkinter import filedialog, ttk, messagebox
import os
import re
import subprocess
import pandas as pd

from parser_factura import extraer_datos_facturas
from lector_pdf import leer_pdf
from ocr_utils import leer_pdf_con_ocr

carpeta_pdfs = ""
resultados = []


def seleccionar_carpeta():
    global carpeta_pdfs
    carpeta_pdfs = filedialog.askdirectory()
    if carpeta_pdfs:
        label_carpeta.config(text=f"Carpeta: {carpeta_pdfs}")


def procesar_facturas():
    if not carpeta_pdfs:
        label_estado.config(text="Selecciona una carpeta donde estan las facturas")
        return

    archivos = [f for f in os.listdir(carpeta_pdfs) if f.endswith(".pdf")]
    total = len(archivos)

    if total == 0:
        label_estado.config(text="No hay PDFs en la carpeta seleccionada")
        return

    progreso["maximum"] = total
    progreso["value"] = 0
    resultados.clear()

    for fila in tabla.get_children():
        tabla.delete(fila)

    for contador, archivo in enumerate(archivos, start=1):
        ruta_pdf = os.path.join(carpeta_pdfs, archivo)
        label_estado.config(text=f"Procesando {contador}/{total} - {archivo}")
        ventana.update()

        texto_pdf = leer_pdf(ruta_pdf)
        texto_ocr = leer_pdf_con_ocr(ruta_pdf)
        texto = texto_ocr if len(texto_ocr) > len(texto_pdf) else texto_pdf

        datos = extraer_datos_facturas(texto)

        if datos.get("numero_factura") == "No encontrado":
            m = re.search(r"([A-Z]{2,4}[\-\s]?\d{3,10})", archivo, re.IGNORECASE)
            if m:
                datos["numero_factura"] = m.group(1).strip().replace(" ", "-")

        print(f"[{archivo}] -> {datos}")

        fila_resultado = (
            datos.get("nombre_emisor",   "No encontrado"),
            datos.get("numero_factura",  "No encontrado"),
            datos.get("emisor_nit",      "No encontrado"),
            datos.get("nombre_receptor", "No encontrado"),
            datos.get("receptor_nit",    "No encontrado"),
            datos.get("pedido",          "No encontrado"),
            datos.get("migo",            "No encontrado"),
            datos.get("fecha_exp",       "No encontrado"),
            datos.get("fecha_venc",      "No encontrado"),
            datos.get("valor",           "No encontrado"),
            datos.get("descripcion",     "No encontrado"),
        )

        resultados.append(fila_resultado)
        tabla.insert("", "end", values=fila_resultado)
        progreso["value"] = contador

    generar_reporte()
    label_estado.config(text="Proceso terminado con exito, champion!!")


def generar_reporte():
    df = pd.DataFrame(
        resultados,
        columns=[
            "Nombre Emisor", "N Factura", "NIT Emisor",
            "Nombre Receptor", "NIT Receptor",
            "Pedido", "MIGO",
            "Fecha Expedicion", "Fecha Vencimiento",
            "Valor Factura", "Descripcion",
        ]
    )
    ruta_base = "reporte_facturas"
    ruta = f"{ruta_base}.xlsx"
    if os.path.exists(ruta):
        try:
            with open(ruta, "a"):
                pass
        except PermissionError:
            from datetime import datetime
            ts = datetime.now().strftime("%Y%m%d_%H%M%S")
            ruta = f"{ruta_base}_{ts}.xlsx"
            label_estado.config(
                text=f"Reporte anterior abierto, guardado como {os.path.basename(ruta)}"
            )
    df.to_excel(ruta, index=False)


def abrir_reporte():
    ruta = os.path.abspath("reporte_facturas.xlsx")
    if os.path.exists(ruta):
        subprocess.Popen(ruta, shell=True)
    else:
        messagebox.showwarning("Reporte no encontrado", "Aun no se ha generado el reporte.")


# ── Ventana principal ──────────────────────────────────────────────────────────
ventana = tk.Tk()
ventana.title("Automatizador de Facturas")
ventana.geometry("1400x700")
ventana.configure(bg="#1e1e2f")

# ── Panel superior ─────────────────────────────────────────────────────────────
panel_top = tk.Frame(ventana, bg="#1e1e2f")
panel_top.pack(side="top", fill="x")

tk.Label(
    panel_top, text="Automatizador de Facturas",
    font=("Segoe UI", 18, "bold"), fg="white", bg="#1e1e2f"
).pack(pady=8)

for texto_btn, comando, color in [
    ("Seleccionar carpeta PDFs", seleccionar_carpeta, "#4CAF50"),
    ("Procesar facturas",        procesar_facturas,   "#2196F3"),
    ("Descargar reporte Excel",  abrir_reporte,       "#9C27B0"),
]:
    tk.Button(
        panel_top, text=texto_btn, command=comando,
        bg=color, fg="white", width=28
    ).pack(pady=3)

label_carpeta = tk.Label(panel_top, text="Sin carpeta seleccionada", fg="white", bg="#1e1e2f")
label_carpeta.pack()

progreso = ttk.Progressbar(panel_top, orient="horizontal", length=500, mode="determinate")
progreso.pack(pady=6)

# ── Panel inferior (estado) ────────────────────────────────────────────────────
panel_bottom = tk.Frame(ventana, bg="#1e1e2f")
panel_bottom.pack(side="bottom", fill="x")

label_estado = tk.Label(panel_bottom, text="Estado: esperando accion", fg="white", bg="#1e1e2f")
label_estado.pack(pady=6)

# ── Tabla ──────────────────────────────────────────────────────────────────────
frame_tabla = tk.Frame(ventana)
frame_tabla.pack(side="top", fill="both", expand=True)

columnas = (
    "nombre_emisor", "num_factura", "nit_emisor",
    "nombre_receptor", "nit_receptor",
    "pedido", "migo",
    "fecha_exp", "fecha_venc",
    "valor_factura", "descripcion",
)
tabla = ttk.Treeview(frame_tabla, columns=columnas, show="headings")

encabezados = {
    "nombre_emisor":   ("Nombre Emisor",   160),
    "num_factura":     ("N Factura",       110),
    "nit_emisor":      ("NIT Emisor",      110),
    "nombre_receptor": ("Receptor",        180),
    "nit_receptor":    ("NIT Receptor",    110),
    "pedido":          ("Pedido",          100),
    "migo":            ("MIGO",            140),
    "fecha_exp":       ("Fecha Exp.",       95),
    "fecha_venc":      ("Fecha Venc.",      95),
    "valor_factura":   ("Valor Factura",   120),
    "descripcion":     ("Descripcion",     280),
}

for col, (titulo, ancho) in encabezados.items():
    tabla.heading(col, text=titulo)
    tabla.column(col, width=ancho, minwidth=60)

scroll_y = ttk.Scrollbar(frame_tabla, orient="vertical",   command=tabla.yview)
scroll_x = ttk.Scrollbar(frame_tabla, orient="horizontal", command=tabla.xview)
tabla.configure(yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)

tabla.grid(row=0, column=0, sticky="nsew")
scroll_y.grid(row=0, column=1, sticky="ns")
scroll_x.grid(row=1, column=0, sticky="ew")

frame_tabla.rowconfigure(0, weight=1)
frame_tabla.columnconfigure(0, weight=1)

ventana.mainloop()