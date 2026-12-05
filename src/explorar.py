import pandas as pd
import json
from pathlib import Path
import matplotlib.pyplot as plt

def explorar():
    """Explora los datos del archivo JSON y devuelve un DataFrame con las columnas "fecha" y "
dato".
    Returns:
        pd.DataFrame: DataFrame con las columnas "fecha" y "dato".
    """
    ruta_raiz = Path(__file__).parent.parent
    ruta_archivo = ruta_raiz / "data" / "raw" / "datos_crudos.json"
    with open(ruta_archivo, "r", encoding="utf-8") as archivo:
        datos = json.load(archivo)
        datos_especificos = datos["bmx"]["series"][0]["datos"]
        data_frame = pd.DataFrame(datos_especificos)
    data_frame["fecha"] = pd.to_datetime(data_frame["fecha"], format='%d/%m/%Y', errors='coerce')
    data_frame["dato"] = pd.to_numeric(data_frame["dato"], errors='coerce')
    print("Primer fecha:", data_frame["fecha"].min())
    print("Última fecha:", data_frame["fecha"].max())
    print("Número de registros:", len(data_frame))
    print("Valor mínimo:", data_frame["dato"].min())
    print("Valor máximo:", data_frame["dato"].max())
    print("Promedio:", round(data_frame["dato"].mean(), 2))
    print("numeros invalidos:", data_frame["dato"].isna().sum())
    print("fechas invalidas:", data_frame["fecha"].isna().sum())

    return data_frame


def graficar(df):
    """
    Grafica los datos del DataFrame.
    Parameters:
        df (pd.DataFrame): DataFrame con las columnas "fecha" y "dato".
    """
    ruta_raiz = Path(__file__).parent.parent
    carpeta_figuras = ruta_raiz / "reports" / "figures"
    carpeta_figuras.mkdir(parents=True, exist_ok=True)
    ruta_archivo = carpeta_figuras / "analisis_cambio_dolar.png"

    plt.figure(figsize=(8,4))
    plt.plot(df["fecha"], df["dato"])
    plt.title("Analisis de cambio del valor del dolar en pesos mexicanos(1991-2026)")
    plt.xlabel("Fecha")
    plt.ylabel("Valor(Peso por dolar)")
    plt.grid(True)
    plt.savefig(ruta_archivo, dpi=300)
    plt.close()

def guardar_dataframe(df):
    """
    Guarda el DataFrame en un archivo CSV.
    Parameters:
        df (pd.DataFrame): pd.DataFrame a guardar.
    Returns:
        None
    """
    ruta_raiz = Path(__file__).parent.parent
    carpeta_processed = ruta_raiz / "data" / "processed"
    carpeta_processed.mkdir(parents=True, exist_ok=True)
    ruta_archivo = carpeta_processed / "datos_procesados.csv"
    df.to_csv(ruta_archivo, index=False, encoding="utf-8")
    print(f"DataFrame guardado en: {ruta_archivo}")

if __name__ == "__main__":
    data_frame= explorar()
    guardar_dataframe(data_frame)
    graficar(data_frame)