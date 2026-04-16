import streamlit as st

def cargar_estilos():

    st.markdown("""
    <style>

    /* FONDO GENERAL */
    .stApp{
        background-color:#0e1117;
        color:white;
    }

    /* TITULO PRINCIPAL */
    .main-title{
        background: linear-gradient(90deg,#1565d8,#1f6fe5);
        color:white;
        padding:20px;
        border-radius:12px;
        text-align:center;
        font-size:30px;
        font-weight:bold;
        margin-bottom:25px;
        box-shadow:0px 4px 12px rgba(0,0,0,0.4);
    }

    /* TARJETAS */
    .card{
        background:#1c1f26;
        padding:25px;
        border-radius:12px;
        border:1px solid #2d323c;
        margin-bottom:25px;
        box-shadow:0px 3px 8px rgba(0,0,0,0.3);
    }

    /* SUBTITULOS */
    h2, h3{
        color:#4da3ff;
    }

    /* BOTONES */
    .stButton>button{
        background:#1f6fe5;
        color:white;
        border:none;
        padding:10px 25px;
        border-radius:8px;
        font-weight:bold;
        transition:0.2s;
    }

    .stButton>button:hover{
        background:#155ac5;
        transform:scale(1.03);
    }

    /* FILE UPLOADER */
    .stFileUploader{
        background:#161a22;
        padding:10px;
        border-radius:8px;
        border:1px solid #2f3542;
    }

    /* METRICAS */
    [data-testid="stMetric"]{
        background:#161a22;
        padding:15px;
        border-radius:10px;
        border:1px solid #2f3542;
        text-align:center;
    }

    /* ALERTAS */
    .stAlert{
        border-radius:8px;
    }

    /* FOOTER */
    .footer{
        position:fixed;
        bottom:10px;
        width:100%;
        text-align:center;
        color:#6c757d;
        font-size:13px;
    }

    </style>
    """, unsafe_allow_html=True)