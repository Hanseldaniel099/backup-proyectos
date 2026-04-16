import pandas as pd
from lector_excel import detectar_columna


def procesar_provisiones(base, nuevos):

    agregados = 0
    duplicados = 0
    cambios = 0
    nuevos_proyectos = []

    ingresos = []
    costos = []

    # -------------------------
    # DETECTAR COLUMNAS DINÁMICAS
    # -------------------------

    col_proyecto = detectar_columna(nuevos, ["PROYECTO", "NOMBRE"])
    col_concepto = detectar_columna(nuevos, ["CONCEPTO", "DESCRIP", "DETALLE"])
    col_valor = detectar_columna(nuevos, ["VALOR", "IMPORTE", "MONTO"])
    col_tipo = detectar_columna(nuevos, ["TIPO", "CLASE", "CATEGORIA"])

    base_proyecto = detectar_columna(base, ["PROYECTO", "NOMBRE"])
    base_concepto = detectar_columna(base, ["CONCEPTO", "DESCRIP", "DETALLE"])
    base_valor = detectar_columna(base, ["VALOR", "IMPORTE", "MONTO"])

    # -------------------------
    # VALIDACIÓN
    # -------------------------

    if not col_proyecto or not col_concepto or not col_valor:
        raise ValueError("No se pudieron detectar columnas clave en el archivo")

    # -------------------------
    # PROCESAR FILAS
    # -------------------------

    for _, row in nuevos.iterrows():

        proyecto = row.get(col_proyecto)
        concepto = row.get(col_concepto)
        valor = row.get(col_valor)

        tipo = row.get(col_tipo) if col_tipo else None

        # buscar en base
        match = base[
            (base[base_proyecto] == proyecto) &
            (base[base_concepto] == concepto)
        ]

        # -------------------------
        # DUPLICADOS O CAMBIOS
        # -------------------------

        if not match.empty:

            valor_base = match.iloc[0][base_valor]

            if valor_base != valor:
                cambios += 1
                row_dict = row.to_dict()
                row_dict["CAMBIO_VALOR"] = True
            else:
                duplicados += 1
                continue

        else:

            agregados += 1

            row_dict = row.to_dict()
            row_dict["NUEVO_REGISTRO"] = True

            if proyecto not in base[base_proyecto].values:
                nuevos_proyectos.append(proyecto)

        # -------------------------
        # CLASIFICAR INGRESOS / COSTOS (ROBUSTO)
        # -------------------------

        tipo_texto = str(tipo).upper() if tipo else ""
        concepto_texto = str(concepto).upper()

        # reglas inteligentes
        if any(p in tipo_texto for p in ["INGRESO", "INGRESOS", "REVENUE"]):
            ingresos.append(row_dict)

        elif any(p in tipo_texto for p in ["COSTO", "COSTOS", "GASTO"]):
            costos.append(row_dict)

        # fallback por concepto (IA básica 🔥)
        elif any(p in concepto_texto for p in ["VENTA", "INGRESO", "FACTURA"]):
            ingresos.append(row_dict)

        elif any(p in concepto_texto for p in ["COMPRA", "PAGO", "COSTO", "GASTO"]):
            costos.append(row_dict)

        else:
            ingresos.append(row_dict)  # default

    # -------------------------
    # CREAR DATAFRAMES
    # -------------------------

    ingresos_df = pd.DataFrame(ingresos)
    costos_df = pd.DataFrame(costos)

    return base, agregados, duplicados, cambios, nuevos_proyectos, ingresos_df, costos_df