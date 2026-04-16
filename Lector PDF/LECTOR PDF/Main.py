import os
from lector_pdf import leer_pdf
from ocr_utils import leer_pdf_con_ocr
from parser_factura import extraer_datos_facturas
from extractor_datos import extraer_proveedor, extraer_factura_adquira
from excel_manager import guardar_excel

carpeta_pdfs = "pdfs"

for archivo in os.listdir(carpeta_pdfs):
    if archivo.endswith(".pdf"):
        ruta_pdf = os.path.join(carpeta_pdfs, archivo)
        print("Procesando:", archivo)

        # Leer con el mejor metodo disponible
        texto_pdf = leer_pdf(ruta_pdf)
        texto_ocr = leer_pdf_con_ocr(ruta_pdf)
        texto = texto_ocr if len(texto_ocr) > len(texto_pdf) else texto_pdf

        # Extraer todos los datos
        datos = extraer_datos_facturas(texto)
        datos["proveedor"]       = extraer_proveedor(texto)
        datos["factura_adquira"] = extraer_factura_adquira(texto)

        print("Resultado:", datos)

        guardar_excel(datos)

print("Proceso terminado uwu.")