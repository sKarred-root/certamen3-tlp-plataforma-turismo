import requests
from datetime import datetime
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


# Íconos de Bootstrap según el código meteorológico
WMO_ICONS = {
    0: "bi-sun",
    1: "bi-sun",
    2: "bi-cloud-sun",
    3: "bi-cloud",
    45: "bi-cloud-fog2",
    48: "bi-cloud-fog2",
    51: "bi-cloud-drizzle",
    53: "bi-cloud-drizzle",
    55: "bi-cloud-drizzle",
    56: "bi-cloud-drizzle",
    57: "bi-cloud-drizzle",
    61: "bi-cloud-rain",
    63: "bi-cloud-rain",
    65: "bi-cloud-rain-heavy",
    66: "bi-cloud-rain",
    67: "bi-cloud-rain-heavy",
    71: "bi-cloud-snow",
    73: "bi-cloud-snow",
    75: "bi-cloud-snow",
    77: "bi-cloud-snow",
    80: "bi-cloud-rain",
    81: "bi-cloud-rain",
    82: "bi-cloud-rain-heavy",
    85: "bi-cloud-snow",
    86: "bi-cloud-snow",
    95: "bi-cloud-lightning-rain",
    96: "bi-cloud-lightning-rain",
    99: "bi-cloud-lightning-rain"
}

def obtener_pronostico(E: Experiencia): # La info del clima.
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
    response = requests.get(url, params=parametros, timeout=5)  # Obtiene la info de la API con los parámetros que necesitamos.
    response.raise_for_status()                      # En caso de que no encuentre la información, lanza error.
    datos = response.json()                          # Extraer la info como diccionario. datos["daily"] = {"time" : [*14 elementos*], "weather_code" : [*14 elementos*]}
    
    info = datos["daily"]
    
    lista = []

  # Recorrer los 14 días del pronóstico
    for i in range(len(info["time"])):

        codigo = int(info["weather_code"][i])

        # Crear un diccionario con los datos de cada día
        dia = {
            "fecha": datetime.strptime(
                info["time"][i], "%Y-%m-%d"
            ).date(),

            "clima": WMO_CODES.get(
                codigo, "Clima no disponible"
            ),

            "icono": WMO_ICONS.get(
                codigo, "bi-cloud"
            ),

            "maxima": info["temperature_2m_max"][i],
            "minima": info["temperature_2m_min"][i],
        }

        lista.append(dia)

    return lista