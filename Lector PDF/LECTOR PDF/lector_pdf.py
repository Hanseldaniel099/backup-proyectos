import pdfplumber


def leer_pdf(ruta):
    """
    Lee texto de un PDF usando pdfplumber.
    Maneja páginas que retornan None para no crashear.
    """
    texto = ""

    try:
        with pdfplumber.open(ruta) as pdf:
            for pagina in pdf.pages:
                contenido = pagina.extract_text()
                if contenido:  # Evita crash si la página no tiene texto
                    texto += contenido + "\n"
    except Exception as e:
        print(f"[leer_pdf] Error leyendo {ruta}: {e}")

    return texto
