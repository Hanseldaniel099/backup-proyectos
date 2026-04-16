from pdf2image import convert_from_path
import pytesseract
import tempfile

TESSERACT_EXE = r"C:\Users\cbb00036\AppData\Local\Programs\Tesseract-OCR\tesseract.exe"
POPPLER_PATH = r"C:\poppler-25.12.0\Library\bin"

pytesseract.pytesseract.tesseract_cmd = TESSERACT_EXE


def leer_pdf_con_ocr(ruta_pdf):
    texto_total = ""

    with tempfile.TemporaryDirectory() as path:
        imagenes = convert_from_path(
            ruta_pdf,
            output_folder=path,
            poppler_path=POPPLER_PATH
        )

        for img in imagenes:
            texto = pytesseract.image_to_string(
                img,
                lang="spa",
                config="--oem 3 --psm 6"
            )
            texto_total += texto + "\n"

    return texto_total