import pandas as pd
from pathlib import Path

def dividir():
    """
    Divide un dataframe en dos particiones: entrenamiento y test.
    returns:
        dataframe_train: dataframe de entrenamiento
        dataframe_test: dataframe de test
    """
    ruta_raiz = Path(__file__).parent.parent
    ruta_archivo = ruta_raiz / "data" / "processed" / "datos_procesados.csv"

    dataframe_procesado = pd.read_csv(ruta_archivo, parse_dates=["fecha"])
    dataframe_filtrado = dataframe_procesado[dataframe_procesado["fecha"] >= pd.Timestamp(1996, 1, 1)]
    dataframe_filtrado = dataframe_filtrado.sort_values(by="fecha")
    print("Numero de datos del dataframe: ", len(dataframe_filtrado))

    # Crear los rezagos antes del corte permite que test conserve el historial previo de train.
    dataframe_filtrado = crear_rezagos(dataframe_filtrado, 5)
    print(dataframe_filtrado.head(7))
    indice_corte = int(len(dataframe_filtrado)*0.8)

    # Dividir el dataframe en dos particiones: entrenamiento y test, donde la partición de entrenamiento contiene el 80% de los datos y la partición de test contiene el 20% restante
    dataframe_train = dataframe_filtrado.iloc[0:indice_corte]
    dataframe_test = dataframe_filtrado.iloc[indice_corte:]
    print("Datos para entrenamiento: ", len(dataframe_train))
    print("Datos para test: ", len(dataframe_test))
    print("Suma de ambas particiones: ", len(dataframe_train) + len(dataframe_test))
    # Verificar que no hay solapamiento entre las particiones
    # ultima fecha de entrenamiento < primera fecha de test
    print(dataframe_train["fecha"].max())
    print(dataframe_test["fecha"].min())

    return dataframe_train, dataframe_test


def crear_rezagos(dataframe, n):
    """
    Crea rezagos de una variable en un dataframe.
    returns:
        dataframe_rezago: dataframe con los rezagos creados
    """
    for i in range(1, n+1):
        dataframe[f"rezago_{i}"] = dataframe["dato"].shift(i)
    dataframe_rezago = dataframe.dropna()
    return dataframe_rezago

if __name__ == "__main__":
    dividir()