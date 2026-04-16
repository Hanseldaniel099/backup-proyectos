import re
from datetime import datetime


def limpiar_texto(texto):
    texto = texto.replace("\n", " ")
    texto = re.sub(r"\s+", " ", texto)
    return texto.upper().strip()


def extraer_nits(texto):
    patron = r"\b\d{3}\.?\d{3}\.?\d{3}-?\d?\b"
    return re.findall(patron, texto)


# ── Ruido ampliado: cubre encabezados de tabla, resolución DIAN y emails ──────
_RUIDO_EMISOR = re.compile(
    r"factura|siigo|electronica|venta|cliente|señores|fecha|nit[:\s]|tel[ée]|"
    r"direcci|bogot|colombia|calle|carrera|transv|avenida|http|www\.|@|"
    r"generaci|expedici|vencimiento|p\.m\.|a\.m\.|km\s?\d|via\s|pque|"
    r"ind\s|potrero|resoluci|autorizaci|aprobado|prefijo|vigencia|"
    r"actividad\s*econ|tarifa|agente\s*ret|responsable|cufe|siigo\s*s\.a|"
    # Encabezados de tabla de ítems
    r"ltem|item\s*cod|codigo\s*desc|descripcion\s*unidad|valorunitario|"
    r"unidad\s*cantidad|valor\s*total\s*e|valor\s*unitario|"
    # Texto de resolución DIAN / numeración
    r"habilita\s*desde|hasta\s*(fvet|elec|fv|fev)|vence\s*20\d\d|"
    r"numeraci[oó]n\s*del|videncia|grandes\s*contribuyentes|autorretenedor|"
    r"no\s*somos|qoesia|jefecontabilidad|jefe\s*contabilidad|"
    r"aprobada\s*numeraci",
    re.IGNORECASE,
)

_SUFIJOS = re.compile(
    r"\b(S\.A\.S\.?|SAS|S\.A\.?|LTDA\.?|INC\.?|"
    r"INGENIERIA|INGENIER[IÍ]A|SERVICE|NETWORKS|TECNOLOG|"
    r"SOLUCIONES|SISTEMAS|CONSULTING|COMPLIANCE)\b",
    re.IGNORECASE,
)

# Basura OCR al final del nombre: letras sueltas, números, símbolos
_COLA_BASURA = re.compile(
    r"[\s\.\,\&\-]*"           # separadores
    r"(?:[A-Z]{1,3}\s+)*"      # letras sueltas (EA, EE, AMO, TAD…)
    r"[A-Z0-9\s\.\,\&\-]*$",   # resto de basura al final
)


def _limpiar_cola(nombre):
    """Elimina basura OCR al final del nombre (letras sueltas, símbolos)."""
    # Cortar en el último sufijo legal conocido
    m = list(_SUFIJOS.finditer(nombre))
    if m:
        ultimo = m[-1]
        nombre = nombre[: ultimo.end()]
    else:
        # Sin sufijo: quitar tokens finales que sean ≤3 chars o solo símbolos
        tokens = nombre.split()
        while tokens and (len(tokens[-1]) <= 2 or re.match(r'^[\W\d]+$', tokens[-1])):
            tokens.pop()
        nombre = " ".join(tokens)
    return re.sub(r"[\.\,\&\-\s]+$", "", nombre).strip()


def extraer_nombre_emisor(texto_original):
    lineas = texto_original.splitlines()[:20]

    candidatos_con_sufijo = []
    candidatos_sin_sufijo = []

    for linea in lineas:
        limpia = re.sub(r"[^A-Za-záéíóúÁÉÍÓÚñÑüÜ0-9\s\.\,\&\-]", " ", linea)
        limpia = re.sub(r"\s+", " ", limpia).strip()

        if _RUIDO_EMISOR.search(limpia):
            continue
        if len(limpia) < 5:
            continue
        if re.match(r"^[\d\s\.\-\+]+$", limpia):
            continue
        if re.match(r"^\s*(KM|CL\s|CR\s|TV\s|AV\s|CALLE|CARRERA|TRANSV)", limpia, re.IGNORECASE):
            continue

        if _SUFIJOS.search(limpia):
            candidatos_con_sufijo.append(limpia)
        elif len(limpia) > 8:
            candidatos_sin_sufijo.append(limpia)

    if candidatos_con_sufijo:
        mejor = max(candidatos_con_sufijo, key=len)
        return _limpiar_cola(mejor).upper()

    if candidatos_sin_sufijo:
        mejor = max(candidatos_sin_sufijo, key=len)
        return _limpiar_cola(mejor).upper()

    # Fallback: primera línea limpia
    for linea in lineas[:5]:
        limpia = re.sub(r"[^A-Za-záéíóúÁÉÍÓÚñÑ0-9\s\.\,\&\-]", " ", linea)
        limpia = re.sub(r"\s+", " ", limpia).strip()
        if len(limpia) > 5 and not _RUIDO_EMISOR.search(limpia):
            return _limpiar_cola(limpia).upper()

    return "No encontrado"


def extraer_nombre_receptor(texto_original):
    patrones = [
        r"(TELEF[OÓ]NICA\s+TECH\s+COLOMBIA\s+S\.A\.S\.?)",
        r"(TELEF[OÓ]NICA\s+COLOMBIA\s+S\.A\.S\.?)",
        r"(TELEF[OÓ]NICA[\w\s\.]{2,50}?(?:S\.A\.S\.?|S\.A\.?|\bSAS\b))",
    ]
    for patron in patrones:
        m = re.search(patron, texto_original, re.IGNORECASE)
        if m:
            return m.group(1).strip().upper().rstrip(".")

    lineas = texto_original.splitlines()
    en_bloque = False
    for linea in lineas:
        if re.search(r"SE[ÑNY]ORES|CLIENTE\b", linea, re.IGNORECASE):
            en_bloque = True
            continue
        if en_bloque:
            if re.search(r"SUBTOTAL|CUFE|GIRAR|VALOR\s*TOTAL", linea, re.IGNORECASE):
                break
            if re.search(r"FECHA|FORMA\s*DE\s*PAGO|MEDIO\s*DE\s*PAGO|VENDEDOR|ORDEN\s*DE|NIT\b|DIRECCI", linea, re.IGNORECASE):
                continue
            m = re.search(r"([A-Z][A-Z0-9\s\&\.\,\-]{3,60}?(?:S\.A\.S\.?|S\.A\.?|LTDA\.?|\bSAS\b))", linea, re.IGNORECASE)
            if m and len(m.group(1).strip()) > 5:
                return m.group(1).strip().upper()
    return "No encontrado"


def extraer_nit_emisor(texto_original):
    """
    Extrae el NIT del emisor: busca en las primeras líneas ANTES de la
    sección SEÑORES/CLIENTE para no confundirlo con el NIT del receptor.
    """
    lineas = texto_original.splitlines()

    # Determinar hasta qué línea llega la sección del emisor
    corte = len(lineas)
    for i, linea in enumerate(lineas):
        if re.search(r"SE[ÑNY]ORES|CLIENTE\b", linea, re.IGNORECASE):
            corte = i
            break

    # Buscar "NIT : XXX.XXX.XXX-X" solo en las líneas del emisor (máx 25)
    for linea in lineas[:min(corte, 25)]:
        m = re.search(
            r"NIT\s*[:\-]?\s*(\d{3}[\.,]?\d{3}[\.,]?\d{3}[\s\-]*\d)",
            linea, re.IGNORECASE,
        )
        if m:
            return m.group(1).strip()

    # Fallback: primer NIT con dígito verificador en zona del emisor
    texto_emisor = "\n".join(lineas[:min(corte, 25)])
    m = re.search(r"\b(\d{3}[\.,]\d{3}[\.,]\d{3}[\-\s]\d)\b", texto_emisor)
    if m:
        return m.group(1)

    # Fallback global
    nits = re.findall(r"\b\d{3}\.?\d{3}\.?\d{3}-?\d?\b", texto_original)
    return nits[0] if nits else "No encontrado"


def extraer_nit_receptor(texto_original):
    """
    Busca el NIT del receptor en el bloque SEÑORES/CLIENTE.
    Solo acepta NITs de 9 dígitos (con o sin puntos/comas) + dígito verificador.
    Descarta teléfonos (10 dígitos sin estructura de NIT).
    """
    # Patrón estricto: exactamente 9 dígitos agrupados como NIT colombiano
    patron_nit_estricto = r"\b(\d{3}[\.,]\d{3}[\.,]\d{3}[\s\-]*\d)\b"
    # Patrón flexible: 9 dígitos sin separadores + dígito verificador opcional
    patron_nit_flexible = r"\b(\d{9,10})\b"

    def es_nit_valido(s):
        """Descarta teléfonos (10 dígitos que empiecen con 3xx) y años."""
        digitos = re.sub(r"[\s\.\,\-]", "", s)
        if len(digitos) == 10 and digitos.startswith("3"):
            return False  # teléfono móvil colombiano
        if re.match(r"^20\d{2}$", digitos):
            return False  # año
        return True

    # 1. Buscar en bloque SEÑORES / CLIENTE con patrón estricto
    m = re.search(
        r"(?:SE[NY]ORES|CLIENTE\b)(.{10,400}?)(?:FECHA|FORMA\s*DE\s*PAGO|PEDIDO|VENDEDOR|SUBTOTAL|ITEM\b|ÍTEM\b)",
        texto_original, re.IGNORECASE | re.DOTALL,
    )
    if m:
        bloque = m.group(1)
        # Primero buscar formato estricto con puntos/comas
        nits = re.findall(patron_nit_estricto, bloque)
        for nit in nits:
            if es_nit_valido(nit):
                return nit.strip()
        # Fallback flexible dentro del bloque
        for candidato in re.findall(patron_nit_flexible, bloque):
            if es_nit_valido(candidato):
                return candidato.strip()

    # 2. Buscar "NIT" explícito cerca de CLIENTE/SEÑORES
    m2 = re.search(
        r"(?:CLIENTE|SE[ÑN]ORES?)\s.{0,60}?NIT\s*[:\-]?\s*(\d{3}[\.,]?\d{3}[\.,]?\d{3}[\s\-]*\d?)",
        texto_original, re.IGNORECASE | re.DOTALL,
    )
    if m2:
        return m2.group(1).strip()

    # 3. Fallback: segundo NIT con formato estricto en el documento
    todos = re.findall(patron_nit_estricto, texto_original)
    validos = [n for n in todos if es_nit_valido(n)]
    if len(validos) >= 2:
        return validos[1].strip()
    if len(validos) == 1:
        return validos[0].strip()

    return "No encontrado"


def extraer_numero_factura(texto):
    patrones = [
        # Prefijos conocidos con número
        r"\b(FEV[\-\s]?\d{3,10})\b",
        r"\b(FVE[\-\s]?\d{3,10})\b",
        r"\b(FVET[\-\s]?\d{2,6})\b",
        r"\b(FE[\-\s]\d{3,6})\b",
        r"\b(FV[\-\s]\d{3,10})\b",
        r"\b(ELEC\s?\d{3,6})\b",
        r"\b(BOG[\-\s]\d{3,6})\b",
        r"\b(DO\d{3,6})\b",
        # Factura + número con o sin prefijo
        r"FACTURA\s*(?:DE\s*VENTA\s*)?(?:ELECTR[OÓ]NICA\s*(?:DE\s*VENTA\s*)?)?"
        r"N[°oO]?\.?\s*([A-Z]{0,4}[\-\s]?\d{3,10})",
        r"FACTURA\s*(?:DE\s*VENTA\s*)?(?:NO\.?|N[o]\.?|#)?\s*[:\-]?\s*([A-Z]{1,4}[\-\s]?\d{3,10})",
        r"NO\.?\s*FACTURA\s*[:\-]?\s*([A-Z0-9\-]{4,15})",
        r"\bN[°o]?\.\s*(?:FEV|FVE|FE|FV|FVET|ELEC|BOG|DO)\s*(\d{2,10})\b",
        # Número solo (último recurso): buscar en contexto de "FACTURA"
        r"FACTURA[^\n]{0,60}?(\d{3,6})\b",
    ]
    vistos = set()
    for patron in patrones:
        for m in re.finditer(patron, texto, re.IGNORECASE):
            val = m.group(1).strip().replace(" ", "-").upper()
            if val and val not in vistos:
                vistos.add(val)
                return val
    return "No encontrado"


def extraer_pedido(texto_original):
    """
    Busca el número de pedido priorizando etiquetas explícitas.
    Evita confundir con NITs (que tienen puntos/guión) o MIGOs (que empiezan con 50...).
    """
    patrones_explicitos = [
        r"PEDIDO\s*[:\-#]?\s*(\d{7,12})\b",
        r"ORDEN\s*DE\s*COMPRA\s*/?\s*PEDIDO[:\-\s]*(\d{7,12})\b",
        r"(?:OC|O/C|P\.O\.?|PO#?)\s*[:\-]?\s*(\d{7,12})",
    ]
    for patron in patrones_explicitos:
        m = re.search(patron, texto_original, re.IGNORECASE)
        if m:
            return m.group(1)

    m = re.search(
        r"(?:ORDEN\s*DE\s*COMPRA|DOCUMENTOS\s*(?:DE\s*)?RELACIONADOS?)[^\n]*\n\s*(\d{7,12})",
        texto_original, re.IGNORECASE,
    )
    if m:
        return m.group(1)

    # Patrones SAP: empieza con 479 o 940
    m = re.search(r"\b((?:479|940)\d{7})\b", texto_original)
    if m:
        return m.group(1)

    # Fallback: número 7-10 dígitos que no sea MIGO ni año
    for m in re.finditer(r"\b(\d{7,10})\b", texto_original):
        val = m.group(1)
        if not val.startswith("50") and not re.match(r"^20\d{2}", val):
            return val

    return "No encontrado"


def extraer_migo(texto_original):
    """
    Busca el MIGO priorizando etiquetas explícitas.
    Formatos: "2026/5012482713", "5012482713", "MIGO 2026/5012490177"
    """
    m = re.search(r"MIGO\s*[:\-]?\s*(\d{4}/5\d{9,11})", texto_original, re.IGNORECASE)
    if m:
        return m.group(1)

    m = re.search(r"MIGO\s*[:\-]?\s*(5\d{9,11})", texto_original, re.IGNORECASE)
    if m:
        return m.group(1)

    m = re.search(r"\b(\d{4}/5\d{9,11})\b", texto_original)
    if m:
        return m.group(1)

    m = re.search(r"\b(50\d{9,11})\b", texto_original)
    if m:
        return m.group(1)

    return "No encontrado"


def extraer_fechas(texto_original):
    """
    Soporta formatos:
      - dd/mm/yyyy  (con o sin hora)
      - yyyy-mm-dd  (ISO)
      - dd-mm-yyyy
    """
    formatos = [
        "%d/%m/%Y %I:%M %p",
        "%d/%m/%Y %H:%M",
        "%d/%m/%Y",
        "%d-%m-%Y",
        "%Y-%m-%d",
    ]

    def parsear(cadena):
        cadena = cadena.strip()
        for fmt in formatos:
            try:
                return datetime.strptime(cadena, fmt)
            except ValueError:
                continue
        return None

    _f = r"(\d{4}-\d{2}-\d{2}|\d{1,2}[/\-]\d{1,2}[/\-]\d{4})(?:\s+\d{1,2}:\d{2}(?:\s*[APap][Mm])?)?"

    fecha_exp_dt = None
    fecha_venc_dt = None

    EXCLUIR = re.compile(
        r"RESOLUCION|RESOLUCI|HASTA\s+\d|RANGO\s*AUTORIZADO|"
        r"FACTURACION\s*ELECTRONICA.*VENTA\s*NO|APROBADO\s*EN|"
        r"VIGENCIA|PREFIJO|VENCE\s*20\d\d",
        re.IGNORECASE,
    )

    for linea in texto_original.splitlines():
        linea_up = linea.upper()
        if EXCLUIR.search(linea_up):
            continue
        m = re.search(_f, linea)
        if not m:
            continue
        dt = parsear(m.group(1))
        if not dt:
            continue

        if re.search(r"EMISION|EMISI|EXPEDICI|GENERACI|FECHA\s*(Y\s*HORA\s*)?FACTURA", linea_up):
            if fecha_exp_dt is None:
                fecha_exp_dt = dt
        elif re.search(r"VENCIMIENTO", linea_up):
            fecha_venc_dt = dt

    if fecha_exp_dt and fecha_venc_dt:
        return fecha_exp_dt.strftime("%d/%m/%Y"), fecha_venc_dt.strftime("%d/%m/%Y")

    # Fallback
    fechas_dt = []
    for linea in texto_original.splitlines():
        if EXCLUIR.search(linea.upper()):
            continue
        for c in re.findall(_f, linea):
            dt = parsear(c)
            if dt:
                fechas_dt.append(dt)

    if not fechas_dt:
        return "No encontrado", "No encontrado"

    fechas_dt = sorted(set(fechas_dt))
    exp  = fecha_exp_dt  or fechas_dt[0]
    venc = fecha_venc_dt or fechas_dt[-1]
    return exp.strftime("%d/%m/%Y"), venc.strftime("%d/%m/%Y")


def extraer_total(texto_original):
    def normalizar(v):
        v = v.replace("$", "").replace(" ", "").strip()
        try:
            if re.match(r"^\d{1,3}(,\d{3})+\.\d{2}$", v):
                return float(v.replace(",", ""))
            if re.match(r"^\d{1,3}(\.\d{3})+,\d{2}$", v):
                return float(v.replace(".", "").replace(",", "."))
            puntos = v.count(".")
            comas  = v.count(",")
            if puntos >= 1 and comas == 1 and v.index(",") > v.rindex("."):
                return float(v.replace(".", "").replace(",", "."))
            if comas == 1 and puntos == 0:
                return float(v.replace(",", "."))
            if re.match(r"^\d{1,3}(\.\d{3})+$", v):
                return float(v.replace(".", ""))
            return float(v)
        except (ValueError, TypeError):
            return None

    for linea in texto_original.splitlines():
        linea_up = linea.upper().strip()
        if re.search(r"SUBTOTAL|RETE\s*(IVA|FUENTE|RENTA)|NETO\s*CON|DESCUENTO|IVA\s*\d", linea_up):
            continue
        if re.search(r"(?<!\w)TOTAL(?!\s*CON|\s*RETE)(?!\w)", linea_up):
            nums = re.findall(r"[\d,\.]{6,}", linea)
            for n in reversed(nums):
                v = normalizar(n)
                if v and v > 100000:
                    return v

    texto_flat = limpiar_texto(texto_original)
    for patron in [
        r"(?<!\w)TOTAL\s+([\d,\.]{6,})",
        r"VALOR\s*TOTAL\s+([\d,\.]{6,})",
        r"GRAN\s*TOTAL\s+([\d,\.]{6,})",
        r"TOTAL\s*A\s*PAGAR\s*\$?\s*([\d,\.]{6,})",
    ]:
        hits = re.findall(patron, texto_flat)
        if hits:
            v = normalizar(hits[-1])
            if v and v > 100000:
                return v

    # Último recurso: valores pequeños también (facturas de bajo monto)
    for patron in [
        r"(?<!\w)TOTAL\s+([\d,\.]{4,})",
        r"VALOR\s*TOTAL\s+([\d,\.]{4,})",
    ]:
        hits = re.findall(patron, texto_flat)
        if hits:
            v = normalizar(hits[-1])
            if v and v > 0:
                return v

    return "No encontrado"


def extraer_descripcion(texto_original):
    """
    Busca líneas de ítem con código y descripción.
    """
    items = []
    for linea in texto_original.splitlines():
        linea = linea.strip()
        if re.match(r"^\d+\s+[A-Z0-9]{4,20}\s+[A-Z][a-zA-Z]", linea):
            if re.search(
                r"SUBTOTAL|TOTAL|IVA|RETE|DESCUENTO|FACTURA|ELECTRONICA|"
                r"RESOLUCION|SEÑORES|VENDEDOR|FORMA\s*DE\s*PAGO",
                linea.upper(),
            ):
                continue
            limpio = re.sub(r"\s+", " ", linea).strip()
            if len(limpio) > 15:
                items.append(limpio)
        elif re.match(r"^[A-Z]{3,6}\s+[A-Z][a-z]", linea):
            if re.search(
                r"SUBTOTAL|TOTAL|IVA|RETE|DESCUENTO|FACTURA|ELECTRONICA|"
                r"RESOLUCION|SEÑORES|VENDEDOR|FORMA\s*DE\s*PAGO",
                linea.upper(),
            ):
                continue
            limpio = re.sub(r"\s+", " ", linea).strip()
            if len(limpio) > 15:
                items.append(limpio)

    if not items:
        return "No encontrado"
    if len(items) == 1:
        return items[0][:250]
    if len(items) == 2:
        return f"{items[0][:120]} | {items[1][:120]}"
    return f"{items[0][:100]} ... +{len(items) - 1} más, entrar a validar"


def extraer_datos_facturas(texto_ocr):
    texto_original = texto_ocr
    texto = limpiar_texto(texto_ocr)
    fecha_exp, fecha_venc = extraer_fechas(texto_original)
    return {
        "emisor_nit":      extraer_nit_emisor(texto_original),
        "nombre_emisor":   extraer_nombre_emisor(texto_original),
        "receptor_nit":    extraer_nit_receptor(texto_original),
        "nombre_receptor": extraer_nombre_receptor(texto_original),
        "numero_factura":  extraer_numero_factura(texto),
        "pedido":          extraer_pedido(texto_original),
        "migo":            extraer_migo(texto_original),
        "fecha_exp":       fecha_exp,
        "fecha_venc":      fecha_venc,
        "valor":           extraer_total(texto_original),
        "descripcion":     extraer_descripcion(texto_original),
    }