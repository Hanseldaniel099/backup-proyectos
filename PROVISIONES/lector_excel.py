import pandas as pd

def leer_excel(archivo):

    df = pd.read_excel(archivo)

    # Limpiar nombres de columnas 

    df.columns = (
        df.columns 
        .str.strip()
        .str.upper()
        .str.replace(" ", "_")
    )

    return df

def detectar_columna (df, opciones):

    for col in df.columns:
        for op in opciones:
            if op in col:
                return col
    
    return None