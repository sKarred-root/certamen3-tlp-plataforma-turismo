import requests
from models import Experiencia

def obtener_pronostico(E: Experiencia): # Retorna un diccionario con la información necesaria.
    # Endpoint que conecta a la página "Open Meteo" para revisar el clima
    url = "https://open-meteo.com/"

    # Códigos del clima, La API retorna "weather_code", un código que se traduce en un clima.
    WMO_CODES = {
        0: "Cielo despejado",
        1: "Mayormente despejado",
        2: "Parcialmente nublado",
        3: "Nublado",
        45: "Niebla",
        48: "Niebla con escarcha",
        51: "Llovizna ligera",
        53: "Llovizna moderada",
        55: "Llovizna densa",
        56: "Llovizna helada ligera",
        57: "Llovizna helada densa",
        61: "Lluvia ligera",
        63: "Lluvia moderada",
        65: "Lluvia fuerte",
        66: "Lluvia helada ligera",
        67: "Lluvia helada fuerte",
        71: "Nevada ligera",
        73: "Nevada moderada",
        75: "Nevada fuerte",
        77: "Granizo fino (granos de nieve)",
        80: "Chubascos ligeros",
        81: "Chubascos moderados",
        82: "Chubascos violentos",
        85: "Chubascos de nieve ligeros",
        86: "Chubascos de nieve fuertes",
        95: "Tormenta eléctrica",
        96: "Tormenta eléctrica con granizo ligero",
        99: "Tormenta eléctrica con granizo fuerte"
    }
    
    # Los parámetros que queremos recibir de la página.
    parametros = {
        "latitude": E.latitud,
        "longitude": E.longitud,
        "daily": [
            "weather_code",
            "temperature_2m_max",
            "temperature_2m_min",
        ],
        "timezone": "America/Sao Paulo",
        "forecast_days": 14
    }
    
    # Obteniendo información de la API
    response = requests.get(url, params=parametros)
    response.raise_for_status()
    datos = response.json()
    
    return datos["daily"] # Retorna en una lista la información de los 14 días que siguen.
    