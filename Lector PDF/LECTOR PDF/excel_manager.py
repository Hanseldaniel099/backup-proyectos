"""
excel_manager.py
Lee el Excel maestro (hoja 'Provee- MCT', encabezados en fila 2).
Busca por pedido y usa el MIGO para desempatar filas repetidas.
"""

import pandas as pd
import os
import shutil
import tempfile


TOLERANCIA = 1.0


def cargar_maestro(ruta_excel: str) -> pd.DataFrame:
    with tempfile.NamedTemporaryFile(suffix=".xlsx", delete=False) as tmp:
        ruta_tmp = tmp.name
    shutil.copy2(ruta_excel, ruta_tmp)

    df = pd.read_excel(ruta_tmp, sheet_name="Provee- MCT", header=1, dtype=str)

    try:
        os.remove(ruta_tmp)
    except Exception:
        pass  # Si no se puede borrar el temporal, no importa

    df.columns = (
        df.columns
        .astype(str)
        .str.replace("\n", " ", regex=False)
        .str.strip()
        .str.replace(r"\s+", " ", regex=True)
    )
    return df


def buscar_fila(df: pd.DataFrame, numero_pedido: str, migo: str):
    """
    1. Busca todas las filas que coincidan con el pedido.
    2. Si hay más de una (pedido repetido), usa el MIGO para elegir la exacta.
    3. Si no puede desempatar, retorna la primera fila del pedido.
    """
    # Columnas candidatas para el pedido
    cols_pedido = ["Pedido", "contrato o pedido(47*)"]

    filas_pedido = None
    for col in cols_pedido:
        if col in df.columns:
            mask = df[col].astype(str).str.strip() == str(numero_pedido).strip()
            resultado = df[mask]
            if not resultado.empty:
                filas_pedido = resultado
                break

    if filas_pedido is None or filas_pedido.empty:
        return None

    # Una sola fila: no necesitamos el MIGO
    if len(filas_pedido) == 1:
        return filas_pedido.iloc[0]

    # Pedido repetido: desempatar con MIGO
    col_migo = "Migo"
    if col_migo in filas_pedido.columns and migo and migo != "No encontrado":
        # El MIGO del PDF puede venir como "2026/5012387216"
        # en el Excel puede estar igual o solo el número final
        numero_migo = migo.split("/")[-1].strip()
        mask_migo = filas_pedido[col_migo].astype(str).str.contains(
            numero_migo, na=False, regex=False
        )
        resultado_migo = filas_pedido[mask_migo]
        if not resultado_migo.empty:
            return resultado_migo.iloc[0]

    # Sin coincidencia de MIGO: primera fila del pedido
    return filas_pedido.iloc[0]


def obtener_valor_excel(fila) -> float | None:
    """
    Prioridad de columnas de valor:
    1. 'más IVA'  (valor con IVA incluido)
    2. 'Valor Antes IVA COP'
    """
    for col in ["más IVA", "mas IVA", "Valor Antes IVA COP", "Valor Antes  IVA COP"]:
        if col in fila.index:
            raw = str(fila[col]).replace(",", "").replace(" ", "").strip()
            try:
                v = float(raw)
                if v > 0:
                    return v
            except (ValueError, TypeError):
                continue
    return None


def comparar_valores(valor_factura, valor_excel) -> str:
    try:
        return "OK" if abs(float(valor_factura) - float(valor_excel)) <= TOLERANCIA else "DIFERENCIA"
    except (ValueError, TypeError):
        return "DIFERENCIA"


def procesar_fila_maestro(datos_pdf: dict, ruta_excel: str) -> tuple:
    """
    Retorna (valor_excel, estado, migo_excel).
    """
    if not ruta_excel or not os.path.exists(ruta_excel):
        return "SIN MAESTRO", "ERROR CONFIG", ""

    try:
        df = cargar_maestro(ruta_excel)
    except Exception as e:
        return f"ERROR LECTURA: {e}", "ERROR CONFIG", ""

    pedido        = datos_pdf.get("pedido", "")
    migo          = datos_pdf.get("migo", "No encontrado")
    valor_factura = datos_pdf.get("valor", "")

    if not pedido or pedido == "No encontrado":
        return "SIN PEDIDO", "ERROR CONFIG", ""

    fila = buscar_fila(df, pedido, migo)

    if fila is None:
        return "NO EXISTE", "NO ENCONTRADO", ""

    migo_excel  = str(fila.get("Migo", "")).strip() if "Migo" in fila.index else ""
    valor_excel = obtener_valor_excel(fila)

    if valor_excel is None:
        return "SIN VALOR", "ERROR CONFIG", migo_excel

    estado = comparar_valores(valor_factura, valor_excel)
    return f"{valor_excel:,.2f}", estado, migo_excel


def guardar_excel(datos: dict):
    """Guarda los datos extraídos en resultados.xlsx (log acumulativo)."""
    ruta = "resultados.xlsx"
    fila = {
        "Archivo":           datos.get("numero_factura", ""),
        "Proveedor":         datos.get("proveedor", ""),
        "NIT Emisor":        datos.get("emisor_nit", ""),
        "Receptor":          datos.get("nombre_receptor", ""),
        "NIT Receptor":      datos.get("receptor_nit", ""),
        "N Factura":         datos.get("numero_factura", ""),
        "Pedido":            datos.get("pedido", ""),
        "MIGO":              datos.get("migo", ""),
        "Fecha Expedicion":  datos.get("fecha_exp", ""),
        "Fecha Vencimiento": datos.get("fecha_venc", ""),
        "Valor Factura":     datos.get("valor", ""),
    }

    if os.path.exists(ruta):
        df = pd.read_excel(ruta)
        df = pd.concat([df, pd.DataFrame([fila])], ignore_index=True)
    else:
        df = pd.DataFrame([fila])

    df.to_excel(ruta, index=False)
    print("Datos guardados en Excel correctamente.")