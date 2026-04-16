import pandas as pd

def comparar (excel_nuevo, excel_maestro):

    df_nuevo = pd.read_excel (excel_nuevo)
    df_maestro = pd.read_excel (excel_maestro)

    diferencias = df_nuevo.merge(
        df_maestro,
        how="outer",
        indicator=True
    )

    diferencias = diferencias [diferencias["_merge"] != "both"]

    return diferencias
