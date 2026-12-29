"""Geocodificación y previsión meteorológica con Open-Meteo (APIs abiertas, sin clave).

Endpoints públicos:
- Geocodificación: `https://geocoding-api.open-meteo.com/v1/search`
- Previsión: `https://api.open-meteo.com/v1/forecast`

Los datos son orientativos y no sustituyen los avisos meteorológicos oficiales.
Open-Meteo requiere atribución (https://open-meteo.com/).
"""

from __future__ import annotations

from typing import Any

from ..http import SourceError, get_http

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
GEOCODING_DOCS = "https://open-meteo.com/en/docs/geocoding-api"
FORECAST_DOCS = "https://open-meteo.com/en/docs"
ATTRIBUTION = (
    "Datos meteorológicos de Open-Meteo (https://open-meteo.com/), CC BY 4.0. "
    "Previsión orientativa; no sustituye los avisos meteorológicos oficiales."
)

WMO_CODES: dict[int, str] = {
    0: "Cielo despejado",
    1: "Mayormente despejado",
    2: "Parcialmente nublado",
    3: "Nublado",
    45: "Niebla",
    48: "Niebla con depósito de escarcha",
    51: "Llovizna ligera",
    53: "Llovizna moderada",
    55: "Llovizna intensa",
    56: "Llovizna helada ligera",
    57: "Llovizna helada intensa",
    61: "Lluvia ligera",
    63: "Lluvia moderada",
    65: "Lluvia intensa",
    66: "Lluvia helada ligera",
    67: "Lluvia helada intensa",
    71: "Nevada ligera",
    73: "Nevada moderada",
    75: "Nevada intensa",
    77: "Granos de nieve",
    80: "Chubascos ligeros",
    81: "Chubascos moderados",
    82: "Chubascos violentos",
    85: "Chubascos de nieve ligeros",
    86: "Chubascos de nieve intensos",
    95: "Tormenta",
    96: "Tormenta con granizo ligero",
    99: "Tormenta con granizo fuerte",
}

_AVISO_PREVISION = (
    "Previsión orientativa de Open-Meteo; no sustituye los avisos meteorológicos oficiales."
)


def wmo_descripcion(code: Any) -> str:
    """Devuelve la descripción en español de un código WMO (o «Sin dato»)."""
    if code is None:
        return "Sin dato"
    try:
        return WMO_CODES.get(int(code), f"Código WMO desconocido ({code})")
    except (TypeError, ValueError):
        return f"Código WMO desconocido ({code})"


def _num(value: Any) -> float | None:
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return float(value)
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _series_value(series: dict[str, Any], key: str, index: int) -> Any:
    values = series.get(key)
    if not isinstance(values, list) or index >= len(values):
        return None
    return values[index]


async def geocode(lugar: str, *, limit: int = 5, lang: str = "es") -> dict[str, Any]:
    """Geocodifica un nombre de lugar con la API de Geocoding de Open-Meteo."""
    nombre = (lugar or "").strip()
    if not nombre:
        raise SourceError("Debes indicar un nombre de lugar para geocodificar")
    count = max(1, min(int(limit), 10))
    data = await get_http().get_json(
        GEOCODING_URL,
        params={
            "name": nombre,
            "count": count,
            "language": lang or "es",
            "format": "json",
        },
        ttl=7 * 24 * 3600,
    )
    resultados: list[dict[str, Any]] = []
    if isinstance(data, dict):
        for item in data.get("results") or []:
            if not isinstance(item, dict):
                continue
            resultados.append(
                {
                    "nombre": item.get("name"),
                    "pais": item.get("country"),
                    "codigo_pais": item.get("country_code"),
                    "region": item.get("admin1"),
                    "subregion": item.get("admin2"),
                    "latitud": item.get("latitude"),
                    "longitud": item.get("longitude"),
                    "elevacion": item.get("elevation"),
                    "zona_horaria": item.get("timezone"),
                    "poblacion": item.get("population"),
                }
            )
    return {
        "encontrado": bool(resultados),
        "consulta": nombre,
        "resultados": resultados,
        "fuente": {
            "nombre": "Open-Meteo Geocoding",
            "url": GEOCODING_URL,
            "documentacion": GEOCODING_DOCS,
            "atribucion": "Geocodificación de Open-Meteo (https://open-meteo.com/).",
        },
    }


async def forecast(latitude: float, longitude: float, *, days: int = 7) -> dict[str, Any]:
    """Obtiene la previsión actual y diaria de Open-Meteo para unas coordenadas."""
    lat = _num(latitude)
    lon = _num(longitude)
    if lat is None or lon is None:
        raise ValueError("Latitud y longitud deben ser números")
    if not (-90.0 <= lat <= 90.0):
        raise ValueError("La latitud debe estar entre -90 y 90")
    if not (-180.0 <= lon <= 180.0):
        raise ValueError("La longitud debe estar entre -180 y 180")
    dias = max(1, min(int(days), 16))
    data = await get_http().get_json(
        FORECAST_URL,
        params={
            "latitude": lat,
            "longitude": lon,
            "timezone": "auto",
            "forecast_days": dias,
            "current": (
                "temperature_2m,relative_humidity_2m,apparent_temperature,"
                "precipitation,weather_code,wind_speed_10m,cloud_cover"
            ),
            "daily": (
                "weather_code,temperature_2m_max,temperature_2m_min,"
                "precipitation_sum,precipitation_probability_max,"
                "wind_speed_10m_max,uv_index_max,sunrise,sunset"
            ),
            "temperature_unit": "celsius",
            "wind_speed_unit": "kmh",
            "precipitation_unit": "mm",
        },
        ttl=3600,
    )
    data = data if isinstance(data, dict) else {}

    current = data.get("current") if isinstance(data.get("current"), dict) else {}
    current_units = data.get("current_units") if isinstance(data.get("current_units"), dict) else {}
    daily = data.get("daily") if isinstance(data.get("daily"), dict) else {}
    daily_units = data.get("daily_units") if isinstance(data.get("daily_units"), dict) else {}

    actual: dict[str, Any] = {}
    if current:
        code = current.get("weather_code")
        actual = {
            "fecha_hora": current.get("time"),
            "temperatura": current.get("temperature_2m"),
            "humedad_relativa": current.get("relative_humidity_2m"),
            "temperatura_aparente": current.get("apparent_temperature"),
            "precipitacion": current.get("precipitation"),
            "codigo_wmo": code,
            "descripcion": wmo_descripcion(code),
            "viento": current.get("wind_speed_10m"),
            "nubosidad": current.get("cloud_cover"),
        }

    dias_out: list[dict[str, Any]] = []
    times = daily.get("time")
    total_dias = len(times) if isinstance(times, list) else 0
    for idx in range(total_dias):
        code = _series_value(daily, "weather_code", idx)
        dias_out.append(
            {
                "fecha": _series_value(daily, "time", idx),
                "codigo_wmo": code,
                "descripcion": wmo_descripcion(code),
                "temp_max": _series_value(daily, "temperature_2m_max", idx),
                "temp_min": _series_value(daily, "temperature_2m_min", idx),
                "precipitacion": _series_value(daily, "precipitation_sum", idx),
                "probabilidad_precipitacion": _series_value(
                    daily, "precipitation_probability_max", idx
                ),
                "viento_max": _series_value(daily, "wind_speed_10m_max", idx),
                "uv_max": _series_value(daily, "uv_index_max", idx),
                "salida_sol": _series_value(daily, "sunrise", idx),
                "puesta_sol": _series_value(daily, "sunset", idx),
            }
        )

    unidades = {
        "temperatura": current_units.get("temperature_2m")
        or daily_units.get("temperature_2m_max")
        or "°C",
        "humedad_relativa": current_units.get("relative_humidity_2m") or "%",
        "viento": current_units.get("wind_speed_10m")
        or daily_units.get("wind_speed_10m_max")
        or "km/h",
        "precipitacion": current_units.get("precipitation")
        or daily_units.get("precipitation_sum")
        or "mm",
        "probabilidad_precipitacion": daily_units.get("precipitation_probability_max") or "%",
        "uv": daily_units.get("uv_index_max") or "",
    }

    temps_min = [v for v in (_num(d.get("temp_min")) for d in dias_out) if v is not None]
    temps_max = [v for v in (_num(d.get("temp_max")) for d in dias_out) if v is not None]
    precip = [v for v in (_num(d.get("precipitacion")) for d in dias_out) if v is not None]
    probs = [
        v for v in (_num(d.get("probabilidad_precipitacion")) for d in dias_out) if v is not None
    ]
    uvs = [v for v in (_num(d.get("uv_max")) for d in dias_out) if v is not None]

    temp_min_abs = min(temps_min) if temps_min else None
    temp_max_abs = max(temps_max) if temps_max else None
    precip_total = round(sum(precip), 1) if precip else None
    prob_max = max(probs) if probs else None
    uv_max = max(uvs) if uvs else None

    avisos: list[str] = []
    if temp_min_abs is not None:
        if temp_min_abs <= 0:
            avisos.append(
                "Posible helada (mínima ≤ 0 °C): protege plantas sensibles o trasládalas al interior."
            )
        elif temp_min_abs <= 3:
            avisos.append(
                "Frío nocturno (mínima ≤ 3 °C): riesgo de daño en tropicales y plántulas; "
                "considera cubrirlas o resguardarlas."
            )
    if temp_max_abs is not None:
        if temp_max_abs >= 35:
            avisos.append(
                "Estrés térmico por calor (máxima ≥ 35 °C): sombrea en horas centrales, "
                "aumenta la humedad y riega al amanecer o al anochecer."
            )
        elif temp_max_abs >= 30:
            avisos.append(
                "Calor (máxima ≥ 30 °C): vigila el riego y evita sol directo en horas centrales."
            )
    if (prob_max is not None and prob_max >= 60) or (precip_total is not None and precip_total >= 10):
        avisos.append(
            "Lluvia probable o acumulada: reduce el riego, asegura el drenaje y protege "
            "las plantas sensibles."
        )
    if uv_max is not None and uv_max >= 8:
        avisos.append(
            "Índice UV muy alto (≥ 8): evita exposición directa prolongada de plantas de sombra "
            "y plántulas."
        )
    avisos.append(_AVISO_PREVISION)

    return {
        "actual": actual,
        "dias": dias_out,
        "unidades": unidades,
        "zona_horaria": data.get("timezone"),
        "elevacion": data.get("elevation"),
        "coordenadas": {
            "latitud": data.get("latitude", lat),
            "longitud": data.get("longitude", lon),
        },
        "fuente": {
            "nombre": "Open-Meteo Forecast",
            "url": FORECAST_URL,
            "documentacion": FORECAST_DOCS,
            "atribucion": ATTRIBUTION,
        },
        "resumen": {
            "temp_min_absoluta": temp_min_abs,
            "temp_max_absoluta": temp_max_abs,
            "precipitacion_total": precip_total,
            "prob_max_lluvia": prob_max,
            "avisos": avisos,
        },
        "aviso": _AVISO_PREVISION,
    }
