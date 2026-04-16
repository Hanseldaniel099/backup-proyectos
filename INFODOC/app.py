import streamlit as st
from datetime import date

st.set_page_config(layout="wide")

# -------------------------
# SESSION STATE
# -------------------------

if "reservas" not in st.session_state:
    st.session_state.reservas = {}

if "puesto_seleccionado" not in st.session_state:
    st.session_state.puesto_seleccionado = None

# -------------------------
# CSS
# -------------------------

st.markdown("""
<style>

.main-title{
    background:#1565d8;
    color:white;
    padding:15px;
    border-radius:6px;
    text-align:center;
    font-weight:bold;
}

.zona{
    border:2px dashed black;
    text-align:center;
    padding:5px;
    font-weight:bold;
    margin-bottom:10px;
}

.itroom{
    background:#1f6fe5;
    color:white;
    border-radius:6px;
    padding:100px;
    text-align:center;
    font-weight:bold;
}

</style>
""", unsafe_allow_html=True)

# -------------------------
# HEADER
# -------------------------

st.markdown('<div class="main-title">RESERVA SILLAS DOC</div>', unsafe_allow_html=True)

# -------------------------
# LAYOUT
# -------------------------

col_sidebar, col_main = st.columns([1,4])

# -------------------------
# SIDEBAR
# -------------------------

with col_sidebar:

    st.markdown("### HISTORICO DE RESERVAS")

    st.write("PARA RESERVAR TU PUESTO")

    st.write("1. Selecciona Fecha")
    st.write("2. Selecciona Puesto")
    st.write("3. Da clic en Reservar")

    st.divider()

    nombre = st.text_input("Nombre")

    fecha = st.date_input("Selecciona fecha")

    st.divider()

    st.write("ESTADOS RESERVA")

    st.success("Disponible")
    st.error("Reservado")
    st.info("Seleccionado")

# -------------------------
# FUNCION PUESTO
# -------------------------

def dibujar_puesto(puesto, col):

    key = f"{fecha}_{puesto}"

    reservado = key in st.session_state.reservas

    seleccionado = st.session_state.puesto_seleccionado == puesto

    if reservado:
        col.button(puesto, disabled=True)

    elif seleccionado:
        if col.button("🟡 " + puesto):
            st.session_state.puesto_seleccionado = None

    else:
        if col.button("🟢 " + puesto):
            st.session_state.puesto_seleccionado = puesto

# -------------------------
# MAIN MAP
# -------------------------

with col_main:

    c1,c2,c3 = st.columns(3)

    # -----------------
    # CYBER
    # -----------------

    with c1:

        st.markdown('<div class="zona">PANTALLAS CYBER</div>', unsafe_allow_html=True)

        cyber = [
        "CYBER 70","CYBER 69","CYBER 68","CYBER 67","CYBER 66",
        "CYBER 65","CYBER 64","CYBER 63","CYBER 62","CYBER 61"
        ]

        cols = st.columns(5)

        for i,p in enumerate(cyber):
            dibujar_puesto(p, cols[i%5])

    # -----------------
    # SSC
    # -----------------

    with c2:

        st.markdown('<div class="zona">SERVICE SUPPORT CENTER</div>', unsafe_allow_html=True)

        ssc = ["SSC 60","SSC 55","SSC 59","SSC 56","SSC 58","SSC 57"]

        cols = st.columns(2)

        for i,p in enumerate(ssc):
            dibujar_puesto(p, cols[i%2])

    # -----------------
    # CLOUD
    # -----------------

    with c3:

        st.markdown('<div class="zona">PANTALLAS CLOUD</div>', unsafe_allow_html=True)

        cloud = [
        "CLOUD 54","CLOUD 53","CLOUD 52","CLOUD 51","CLOUD 50",
        "CLOUD 49","CLOUD 48","CLOUD 47","CLOUD 46","CLOUD 45"
        ]

        cols = st.columns(5)

        for i,p in enumerate(cloud):
            dibujar_puesto(p, cols[i%5])

    st.write("")
    st.write("")

    colA,colB,colC = st.columns([2,1,2])

    with colB:
        st.markdown('<div class="itroom">IT ROOM</div>', unsafe_allow_html=True)

    st.write("")
    st.write("")

    colbtn = st.columns([3,1,3])

    with colbtn[1]:

        if st.button("RESERVAR"):

            if nombre == "":
                st.error("Debes escribir un nombre")

            elif st.session_state.puesto_seleccionado is None:
                st.error("Selecciona un puesto")

            else:

                key = f"{fecha}_{st.session_state.puesto_seleccionado}"

                st.session_state.reservas[key] = nombre

                st.success("Reserva realizada")

                st.session_state.puesto_seleccionado = None