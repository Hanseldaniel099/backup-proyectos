import streamlit as st

def dibujar_zona(nombre_zona, puestos, columnas):

    st.subheader(nombre_zona)

    cols = st.columns(columnas)

    for i, puesto in enumerate(puestos):

        col = cols[i % columnas]

        if puesto.estado == "disponible":
            color = "🟢"
        else:
            color = "🔴"

        col.write(f"{color} {puesto.nombre}")
