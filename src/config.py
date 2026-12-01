import os
from dotenv import load_dotenv


def cargar_token():
    """Devuelve el token del archivo env

    Returns:
        str: El token en caso exitoso
    Raises:
        FileNotFoundError: En caso de que el archivo .env no haya sido encontrado
        ValueError: Si la pareja clave-valor de BANXICO_TOKEN no fue encontrada
    """
    if not load_dotenv():
        raise FileNotFoundError("Archivo env no encontrado o vacio")
    token_banxico = os.getenv("BANXICO_TOKEN")
    
    if token_banxico is None or len(token_banxico.strip()) == 0:
        raise ValueError("Define BANXICO_TOKEN en el archivo .env (obtén tu token en el portal del SIE de Banxico")
    
    return token_banxico

if __name__ == "__main__":
    print("Verificacion token banxico (longitud): ", len(cargar_token()))