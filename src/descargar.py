from config import cargar_token
from datetime import date
from pathlib import Path
import json
import requests


ID_SERIE_FIX = "SF43718"
FECHA_INICIO = "1991-11-01"

def descargar_datos_banxico(fecha_inicio=FECHA_INICIO, fecha_fin=None):
    """Devuelve y guarda los datos del Banco de México para una serie específica.

    Args:
        fecha_inicio (str): Indica la fecha de inicio para la descarga de datos. Defaults to FECHA_INICIO.
        fecha_fin (str): Indica la fecha de fin para la descarga de datos. Defaults to None, lo que significa que se usará la fecha actual.
    Returns:
        dict: Diccionario con los datos descargados de Banxico.
    Raises:
        requests.exceptions.RequestException: Si ocurre un error durante la solicitud HTTP. 
        ValueError: Si la pareja clave-valor de BANXICO_TOKEN no fue encontrada en el archivo .env.
    """
    
    if fecha_fin is None:
        fecha_fin = date.today().isoformat()
    
    token = cargar_token()
    url = f'https://www.banxico.org.mx/SieAPIRest/service/v1/series/{ID_SERIE_FIX}/datos/{fecha_inicio}/{fecha_fin}'
    
    respuesta = requests.get(url, headers={'Bmx-Token': token}, timeout=60)
    respuesta.raise_for_status() 
    datos_crudos = respuesta.json()
    
    ruta_raiz = Path(__file__).parent.parent
    carpeta_raw = ruta_raiz / "data" / "raw"
    carpeta_raw.mkdir(parents=True, exist_ok=True)

  
    ruta_archivo = carpeta_raw / "datos_crudos.json"
    with open(ruta_archivo, "w", encoding="utf-8") as archivo:
        json.dump(datos_crudos, archivo, ensure_ascii=False, indent=4)
        
    return datos_crudos
    
if __name__ == "__main__":
    datos= descargar_datos_banxico()
    ruta_datos = datos["bmx"]["series"][0]["datos"]
    
    # imprime el primer dato de la serie descargada
    print(ruta_datos[0])
    # imprime el último dato de la serie descargada
    print(ruta_datos[-1])
    print("largo de datos descargados: ", len(ruta_datos))