import requests
from .models import Experiencia

# Endpoint que conecta a la página "Open Meteo" para revisar el clima
url = "https://api.open-meteo.com/v1/forecast"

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

def obtener_pronostico(E: Experiencia): # Retorna un diccionario con la información necesaria.
# Los parámetros que queremos recibir de la página.
    parametros = {
        "latitude": E.latitud,     # Las coordenadas definen de qué lugar tomamos la info del pronóstico
        "longitude": E.longitud,
        "daily": [                 # Información por día.
            "weather_code",        # Indica si el estado del clima.
            "temperature_2m_max",  # La temperatura mínima.
            "temperature_2m_min",  # La temperatura máxima
        ],
        "timezone": "auto",        # Detecta la zona horaria automáticamente.
        "forecast_days": 14,       # Indica que queremos lossiguieentes 14 días.
        "timeout": 5               # Para que no se quede trabado.
    }
    
    # Obteniendo información de la API
    response = requests.get(url, params=parametros)  # Obtiene la info de la API con los parámetros que necesitamos.
    response.raise_for_status()                      # En caso de que no encuentre la información, lanza error.
    datos = response.json()                          # Extraer la info como diccionario. datos["daily"] = {"time" : [*14 elementos*], "weather_code" : [*14 elementos*]}
    
    info = datos["daily"]
    
    lista = []
    cantElementos = len(info["time"])
    for i in range(cantElementos):
        lista.append([])
    for dato in info:
        cont = 0
        for elem in info[dato]:
            if dato == "weather_code":
                lista[cont].append(WMO_CODES[int(elem)])
            else:
                lista[cont].append(elem)
            cont += 1
    return lista  # Retorna listas de sublistas con el siguiente formato [[fecha, clima, tMax, tMin]]
