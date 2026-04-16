import streamlit as st
import pandas as pd

from lector_excel import leer_excel
from procesador import procesar_provisiones
from estilos import cargar_estilos

from openpyxl.styles import PatternFill, Font
from openpyxl import load_workbook


# ---------------------------------------------------
# CONFIGURACIÓN DE PÁGINA
# ---------------------------------------------------

st.set_page_config(
    page_title="Sistema de provisiones",
    layout="wide"
)

cargar_estilos()

st.markdown(
    '<div class="main-title">📊 SISTEMA DE PROVISIONES</div>',
    unsafe_allow_html=True
)

st.write("")


# ---------------------------------------------------
# CARGA DE ARCHIVOS
# ---------------------------------------------------

st.markdown('<div class="card">', unsafe_allow_html=True)

st.subheader("📂 Carga de archivos")

archivo_base = st.file_uploader(
    "Cargar archivo base de provisiones",
    type=["xlsx", "xls", "xlsb"]
)

archivos_areas = st.file_uploader(
    "Cargar archivos de áreas",
    type=["xlsx", "xls", "xlsb"],
    accept_multiple_files=True
)

if archivos_areas:
    st.info(f"📁 Archivos cargados: {len(archivos_areas)}")

st.markdown('</div>', unsafe_allow_html=True)

st.write("")


# ---------------------------------------------------
# PROCESAMIENTO
# ---------------------------------------------------

if st.button("⚙ Procesar provisiones"):

    if archivo_base is None:
        st.error("Debes cargar el archivo base")
        st.stop()

    if not archivos_areas:
        st.warning("Debes cargar al menos un archivo de área")
        st.stop()

    st.info("Procesando información...")

    progress_bar = st.progress(0)
    estado = st.empty()

    estado.info("📂 Analizando archivo base...")
    base = leer_excel(archivo_base)

    total_agregados = 0
    total_duplicados = 0
    cambios_totales = 0

    proyectos_detectados = []

    ingresos_totales = []
    costos_totales = []

    total_archivos = len(archivos_areas)

    # ---------------------------------------------------
    # PROCESAR ARCHIVOS
    # ---------------------------------------------------

    for i, archivo in enumerate(archivos_areas):

        estado.info(f"📂 Analizando archivo {i+1} de {total_archivos}")

        nuevos = leer_excel(archivo)

        estado.info("🔎 Buscando duplicados...")

        base, agregados, duplicados, cambios, nuevos_proyectos, ingresos_df, costos_df = procesar_provisiones(base, nuevos)

        total_agregados += agregados
        total_duplicados += duplicados
        cambios_totales += cambios

        proyectos_detectados.extend(nuevos_proyectos)

        if not ingresos_df.empty:
            ingresos_totales.append(ingresos_df)

        if not costos_df.empty:
            costos_totales.append(costos_df)

        progreso = (i + 1) / total_archivos
        progress_bar.progress(progreso)

    estado.success("✅ Proceso terminado")


    # ---------------------------------------------------
    # CONSOLIDAR INGRESOS / COSTOS
    # ---------------------------------------------------

    if ingresos_totales:
        ingresos_totales = pd.concat(ingresos_totales, ignore_index=True)
    else:
        ingresos_totales = pd.DataFrame()

    if costos_totales:
        costos_totales = pd.concat(costos_totales, ignore_index=True)
    else:
        costos_totales = pd.DataFrame()


    # ---------------------------------------------------
    # RESULTADOS
    # ---------------------------------------------------

    st.markdown('<div class="card">', unsafe_allow_html=True)

    st.subheader("📊 Resultado del procesamiento")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Registros agregados", total_agregados)

    with col2:
        st.metric("Duplicados evitados", total_duplicados)

    with col3:
        st.metric("Cambios detectados", cambios_totales)

    st.write("")

    # PROYECTOS NUEVOS
    if proyectos_detectados:
        st.warning("⚠️ Proyectos nuevos detectados")

        for p in list(set(proyectos_detectados)):
            st.write("•", p)

    st.markdown('</div>', unsafe_allow_html=True)


    # ---------------------------------------------------
    # TABLAS
    # ---------------------------------------------------

    if not ingresos_totales.empty:
        st.subheader("💰 Ingresos detectados")
        st.dataframe(ingresos_totales, use_container_width=True)

    if not costos_totales.empty:
        st.subheader("💸 Costos detectados")
        st.dataframe(costos_totales, use_container_width=True)


    # ---------------------------------------------------
    # CREAR RESUMEN
    # ---------------------------------------------------

    estado.info("📊 Generando resumen...")

    total_ingresos_valor = ingresos_totales["VALOR"].sum() if not ingresos_totales.empty else 0
    total_costos_valor = costos_totales["VALOR"].sum() if not costos_totales.empty else 0

    balance = total_ingresos_valor - total_costos_valor

    resumen_df = pd.DataFrame({
        "Indicador": [
            "Total Ingresos",
            "Total Costos",
            "Balance",
            "Registros agregados",
            "Duplicados evitados",
            "Cambios detectados",
            "Proyectos nuevos"
        ],
        "Valor": [
            total_ingresos_valor,
            total_costos_valor,
            balance,
            total_agregados,
            total_duplicados,
            cambios_totales,
            len(set(proyectos_detectados))
        ]
    })


    # ---------------------------------------------------
    # EXPORTAR EXCEL
    # ---------------------------------------------------

    estado.info("📤 Generando archivo Excel final...")

    archivo_salida = "provisiones_actualizadas.xlsx"

    with pd.ExcelWriter(archivo_salida, engine="openpyxl") as writer:

        # INGRESOS
        if not ingresos_totales.empty:
            ingresos_totales.to_excel(writer, sheet_name="INGRESOS", index=False)
        else:
            pd.DataFrame({"INFO": ["No hay ingresos detectados"]}).to_excel(writer, sheet_name="INGRESOS", index=False)

        # COSTOS
        if not costos_df.empty:
            costos_totales.to_excel(writer,sheet_name="COSTOS", index=False)
        else:
            pd.DataFrame({"INFO": ["No hay costos detectados"]}).to_excel(writer, sheet_name="COSTOS", index=False)

        # RESUMEN
        resumen_df.to_excel(writer,sheet_name="RESUMEN", index=False)

    # ---------------------------------------------------
    # ESTILOS EXCEL
    # ---------------------------------------------------

    wb = load_workbook(archivo_salida)

    header_fill = PatternFill(start_color="1F6FE5", end_color="1F6FE5", fill_type="solid")
    header_font = Font(color="FFFFFF", bold=True)

    nuevo_fill = PatternFill(start_color="FFF59D", end_color="FFF59D", fill_type="solid")
    f_fill = PatternFill(start_color="A7C7E7", end_color="A7C7E7", fill_type="solid")

    for ws in wb.worksheets:

        # encabezados
        for cell in ws[1]:
            cell.fill = header_fill
            cell.font = header_font

        # detectar columnas
        col_nuevo = None
        col_secuencia = None

        for i, cell in enumerate(ws[1]):
            nombre = str(cell.value).upper()

            if nombre == "NUEVO_REGISTRO":
                col_nuevo = i + 1

            if "SECUENCIA" in nombre:
                col_secuencia = i + 1

        # pintar filas
        for row in range(2, ws.max_row + 1):

            es_nuevo = False
            es_f = False

            if col_nuevo and ws.cell(row=row, column=col_nuevo).value == True:
                es_nuevo = True

            if col_secuencia:
                val = ws.cell(row=row, column=col_secuencia).value
                if str(val).upper() == "F":
                    es_f = True

            if es_nuevo:
                for col in range(1, ws.max_column + 1):
                    ws.cell(row=row, column=col).fill = nuevo_fill

            elif es_f:
                for col in range(1, ws.max_column + 1):
                    ws.cell(row=row, column=col).fill = f_fill


    # estilo resumen
    if "RESUMEN" in wb.sheetnames:

        ws_resumen = wb["RESUMEN"]

        for cell in ws_resumen[1]:
            cell.fill = header_fill
            cell.font = header_font

        for row in range(2, ws_resumen.max_row + 1):

            if ws_resumen.cell(row=row, column=1).value == "Balance":

                valor = ws_resumen.cell(row=row, column=2).value

                if valor < 0:
                    fill = PatternFill(start_color="FFCDD2", fill_type="solid")
                else:
                    fill = PatternFill(start_color="C8E6C9", fill_type="solid")

                ws_resumen.cell(row=row, column=2).fill = fill

    wb.save(archivo_salida)


    # ---------------------------------------------------
    # DESCARGA
    # ---------------------------------------------------

    with open(archivo_salida, "rb") as file:

        st.download_button(
            "📥 Descargar archivo actualizado",
            file,
            file_name=archivo_salida
        )


# ---------------------------------------------------
# FOOTER
# ---------------------------------------------------

st.markdown(
"""
<div class="footer">
Hansel Daniel Bernal Aristizabal © 2026
</div>
""",
unsafe_allow_html=True
)