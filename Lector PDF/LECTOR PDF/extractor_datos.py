import re


def normalizar_numero(valor):
    valor = valor.replace(",", "").replace(".", "")
    try:
        return float(valor)
    except:
        return "No encontrado"


def buscar_patron(patrones, texto):
    for patron in patrones:
        m = re.search(patron, texto, re.IGNORECASE)
        if m:
            return m.group(1).strip()
    return "No encontrado"


def limpiar_basura_nombre(nombre):
    nombre = re.sub(r"NIT.*", "", nombre)
    nombre = re.sub(r"FACTURA.*", "", nombre)
    nombre = re.sub(r"FECHA.*", "", nombre)
    nombre = re.sub(r"\s{2,}", " ", nombre)
    return nombre.strip()


def extraer_datos_facturas(texto):

    texto = texto.upper().replace("\n", " ")

    # ---------------- NITS ----------------
    nits = re.findall(r"\b\d{9,10}[-.]?\d?\b", texto)
    emisor_nit = nits[0] if len(nits) > 0 else "No encontrado"
    receptor_nit = nits[1] if len(nits) > 1 else "No encontrado"

    # ---------------- NOMBRE EMISOR ----------------
    bloque_emisor = texto[:800]
    nombre_emisor = limpiar_basura_nombre(bloque_emisor)

    # ---------------- NOMBRE RECEPTOR ----------------
    receptor_match = re.search(
        r"TELEF[ÓO]NICA\s+TECH\s+COLOMBIA\s+S\.?A\.?S\.?", texto
    )
    nombre_receptor = (
        "TELEFÓNICA TECH COLOMBIA S.A.S"
        if receptor_match
        else "No encontrado"
    )

    # ---------------- FACTURA ----------------
    numero_factura = buscar_patron(
        [
            r"FACTURA\s*(?:NRO|NO|NÚMERO|NUMERO)?\s*[:\-]?\s*([A-Z0-9\-]+)",
            r"\b(FEV[\- ]?\d+)\b",
            r"\b(FE[\- ]?\d+)\b",
            r"\b(FV[\- ]?\d+)\b",
            r"\b(FVE[\- ]?\d+)\b",
            r"\b(ELEC[\- ]?\d+)\b",
            r"\b([A-Z]{2,5}\-?\d{3,6})\b",
        ],
        texto,
    )

    # ---------------- PEDIDO (OC más confiable) ----------------
    pedido = buscar_patron(
        [
            r"\b(47\d{8})\b",
            r"\b(94\d{8})\b",
        ],
        texto,
    )

    # ---------------- MIGO ----------------
    migo = buscar_patron(
        [
            r"\b(2026\/50\d{8})\b",
            r"\b(50\d{8})\b",
        ],
        texto,
    )

    # ---------------- FECHAS ----------------
    fecha_exp = buscar_patron(
        [r"FECHA\s*EXPEDICION\s*[:\-]?\s*(\d{2}/\d{2}/\d{4})",
         r"\b(\d{2}/\d{2}/\d{4})\b"],
        texto,
    )

    fecha_venc = buscar_patron(
        [r"VENCIMIENTO\s*[:\-]?\s*(\d{2}/\d{2}/\d{4})"],
        texto,
    )

    # ---------------- VALOR ----------------
    valor_match = re.findall(
        r"\$?\s?([\d\.,]{6,})", texto
    )
    valor = normalizar_numero(valor_match[-1]) if valor_match else "No encontrado"

    # ---------------- DESCRIPCION ----------------
    descripcion = buscar_patron(
        [r"DESCRIPCION\s*[:\-]?\s*(.{20,120})"],
        texto,
    )

    return {
        "emisor_nit": emisor_nit,
        "nombre_emisor": nombre_emisor,
        "receptor_nit": receptor_nit,
        "nombre_receptor": nombre_receptor,
        "numero_factura": numero_factura,
        "pedido": pedido,
        "migo": migo,
        "fecha_exp": fecha_exp,
        "fecha_venc": fecha_venc,
        "valor": valor,
        "descripcion": descripcion,
    }