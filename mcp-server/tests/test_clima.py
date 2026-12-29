"""Pruebas unitarias de Open-Meteo (geocodificación y clima) y de su integración MCP."""

import json

import pytest

from plantas_mcp import server
from plantas_mcp.http import SourceError
from plantas_mcp.sources import clima

GEO_MADRID = {
    "results": [
        {
            "id": 3117735,
            "name": "Madrid",
            "latitude": 40.4165,
            "longitude": -3.70256,
            "elevation": 665.0,
            "timezone": "Europe/Madrid",
            "country": "España",
            "country_code": "ES",
            "admin1": "Comunidad de Madrid",
            "admin2": "Madrid",
            "population": 3255944,
        }
    ]
}

GEO_VARIAS = {
    "results": [
        {
            "name": "Madrid",
            "latitude": 40.4165,
            "longitude": -3.70256,
            "elevation": 665.0,
            "timezone": "Europe/Madrid",
            "country": "España",
            "country_code": "ES",
            "admin1": "Comunidad de Madrid",
            "admin2": "Madrid",
            "population": 3255944,
        },
        {
            "name": "Madrid",
            "latitude": 4.73245,
            "longitude": -74.26419,
            "elevation": 2556.0,
            "timezone": "America/Bogota",
            "country": "Colombia",
            "country_code": "CO",
            "admin1": "Cundinamarca",
            "admin2": "Madrid",
            "population": 197000,
        },
        {
            "name": "Madrid",
            "latitude": 38.0,
            "longitude": -1.0,
            "country": "España",
            "country_code": "ES",
        },
        {
            "name": "Madrid",
            "latitude": 10.0,
            "longitude": 20.0,
            "country": "Otro",
            "country_code": "XX",
        },
    ]
}

FORECAST_MADRID = {
    "latitude": 40.4165,
    "longitude": -3.70256,
    "generationtime_ms": 0.1,
    "utc_offset_seconds": 3600,
    "timezone": "Europe/Madrid",
    "timezone_abbreviation": "CET",
    "elevation": 665.0,
    "current_units": {
        "time": "iso8601",
        "interval": "seconds",
        "temperature_2m": "°C",
        "relative_humidity_2m": "%",
        "apparent_temperature": "°C",
        "precipitation": "mm",
        "weather_code": "wmo code",
        "wind_speed_10m": "km/h",
        "cloud_cover": "%",
    },
    "current": {
        "time": "2026-01-15T12:00",
        "interval": 900,
        "temperature_2m": 6.5,
        "relative_humidity_2m": 70,
        "apparent_temperature": 4.0,
        "precipitation": 0.0,
        "weather_code": 3,
        "wind_speed_10m": 12.0,
        "cloud_cover": 90,
    },
    "daily_units": {
        "time": "iso8601",
        "weather_code": "wmo code",
        "temperature_2m_max": "°C",
        "temperature_2m_min": "°C",
        "precipitation_sum": "mm",
        "precipitation_probability_max": "%",
        "wind_speed_10m_max": "km/h",
        "uv_index_max": "",
        "sunrise": "iso8601",
        "sunset": "iso8601",
    },
    "daily": {
        "time": ["2026-01-15", "2026-01-16", "2026-01-17"],
        "weather_code": [3, 61, 0],
        "temperature_2m_max": [8.0, 39.5, 11.0],
        "temperature_2m_min": [-2.0, 5.0, 2.0],
        "precipitation_sum": [0.0, 12.5, 0.0],
        "precipitation_probability_max": [10, 80, 0],
        "wind_speed_10m_max": [20.0, 35.0, 10.0],
        "uv_index_max": [2.0, 3.0, 9.0],
        "sunrise": [
            "2026-01-15T08:30",
            "2026-01-16T08:30",
            "2026-01-17T08:29",
        ],
        "sunset": [
            "2026-01-15T18:10",
            "2026-01-16T18:11",
            "2026-01-17T18:12",
        ],
    },
}


class FakeHTTP:
    def __init__(self, responses=None):
        self.responses = responses or {}
        self.calls = []

    async def get_json(self, url, *, params=None, ttl=0.0, **kwargs):
        self.calls.append((url, params, ttl))
        for needle, value in self.responses.items():
            if needle in url:
                if isinstance(value, Exception):
                    raise value
                return value
        raise SourceError(f"La fuente {url} respondió con error HTTP 404")


@pytest.mark.asyncio
async def test_geocode_parsea_resultados(monkeypatch):
    fake = FakeHTTP({clima.GEOCODING_URL: GEO_MADRID})
    monkeypatch.setattr(clima, "get_http", lambda: fake)

    res = await clima.geocode("Madrid", limit=50)
    assert res["encontrado"] is True
    assert res["consulta"] == "Madrid"
    assert res["fuente"]["nombre"] == "Open-Meteo Geocoding"
    assert res["fuente"]["url"] == clima.GEOCODING_URL
    item = res["resultados"][0]
    assert item["nombre"] == "Madrid"
    assert item["pais"] == "España"
    assert item["codigo_pais"] == "ES"
    assert item["region"] == "Comunidad de Madrid"
    assert item["subregion"] == "Madrid"
    assert item["latitud"] == 40.4165
    assert item["longitud"] == -3.70256
    assert item["elevacion"] == 665.0
    assert item["zona_horaria"] == "Europe/Madrid"
    assert item["poblacion"] == 3255944
    url, params, ttl = fake.calls[0]
    assert params == {"name": "Madrid", "count": 10, "language": "es", "format": "json"}
    assert ttl == 7 * 24 * 3600


@pytest.mark.asyncio
async def test_geocode_vacio_no_lanza_error(monkeypatch):
    fake = FakeHTTP({clima.GEOCODING_URL: {}})
    monkeypatch.setattr(clima, "get_http", lambda: fake)

    res = await clima.geocode("Lugar inexistente")
    assert res["encontrado"] is False
    assert res["resultados"] == []
    assert res["consulta"] == "Lugar inexistente"


@pytest.mark.asyncio
async def test_forecast_normaliza_actual_dias_resumen_y_avisos(monkeypatch):
    fake = FakeHTTP({clima.FORECAST_URL: FORECAST_MADRID})
    monkeypatch.setattr(clima, "get_http", lambda: fake)

    res = await clima.forecast(40.4165, -3.70256, days=3)
    assert res["actual"]["temperatura"] == 6.5
    assert res["actual"]["humedad_relativa"] == 70
    assert res["actual"]["descripcion"] == "Nublado"
    assert len(res["dias"]) == 3
    assert res["dias"][0]["fecha"] == "2026-01-15"
    assert res["dias"][0]["descripcion"] == "Nublado"
    assert res["dias"][1]["descripcion"] == "Lluvia ligera"
    assert res["dias"][2]["descripcion"] == "Cielo despejado"
    assert res["dias"][1]["precipitacion"] == 12.5
    assert res["dias"][2]["uv_max"] == 9.0
    assert res["unidades"]["temperatura"] == "°C"
    assert res["unidades"]["viento"] == "km/h"
    assert res["zona_horaria"] == "Europe/Madrid"
    assert res["elevacion"] == 665.0
    assert res["coordenadas"] == {"latitud": 40.4165, "longitud": -3.70256}
    assert res["fuente"]["nombre"] == "Open-Meteo Forecast"
    assert "Open-Meteo" in res["fuente"]["atribucion"]

    resumen = res["resumen"]
    assert resumen["temp_min_absoluta"] == -2.0
    assert resumen["temp_max_absoluta"] == 39.5
    assert resumen["precipitacion_total"] == 12.5
    assert resumen["prob_max_lluvia"] == 80.0
    avisos = " ".join(resumen["avisos"]).lower()
    assert "helada" in avisos
    assert "calor" in avisos
    assert "lluvia" in avisos
    assert "orientativa" in avisos
    assert "avisos" in avisos

    url, params, ttl = fake.calls[0]
    assert url == clima.FORECAST_URL
    assert params["forecast_days"] == 3
    assert params["timezone"] == "auto"
    assert params["temperature_unit"] == "celsius"
    assert params["wind_speed_unit"] == "kmh"
    assert params["precipitation_unit"] == "mm"
    assert "temperature_2m" in params["current"]
    assert "sunrise" in params["daily"]
    assert ttl == 3600


@pytest.mark.asyncio
async def test_forecast_limita_dias_y_valida_coordenadas(monkeypatch):
    fake = FakeHTTP({clima.FORECAST_URL: FORECAST_MADRID})
    monkeypatch.setattr(clima, "get_http", lambda: fake)

    await clima.forecast(40.4, -3.7, days=99)
    assert fake.calls[0][1]["forecast_days"] == 16
    await clima.forecast(40.4, -3.7, days=0)
    assert fake.calls[1][1]["forecast_days"] == 1

    with pytest.raises(ValueError):
        await clima.forecast(999, 0)
    with pytest.raises(ValueError):
        await clima.forecast(0, -999)


@pytest.mark.asyncio
async def test_forecast_tolera_campos_ausentes(monkeypatch):
    fake = FakeHTTP({clima.FORECAST_URL: {"daily": {"time": ["2026-01-15"]}}})
    monkeypatch.setattr(clima, "get_http", lambda: fake)

    res = await clima.forecast(10.0, 20.0, days=1)
    assert res["actual"] == {}
    assert len(res["dias"]) == 1
    assert res["dias"][0]["descripcion"] == "Sin dato"
    assert res["dias"][0]["temp_max"] is None
    assert res["resumen"]["temp_min_absoluta"] is None
    assert res["resumen"]["precipitacion_total"] is None
    assert res["resumen"]["avisos"][-1] == clima._AVISO_PREVISION


@pytest.mark.asyncio
async def test_geocodificar_lugar_tool(monkeypatch):
    fake = FakeHTTP({clima.GEOCODING_URL: GEO_MADRID})
    monkeypatch.setattr(clima, "get_http", lambda: fake)

    data = json.loads(await server.geocodificar_lugar("Madrid", limite=3))
    assert data["encontrado"] is True
    assert data["resultados"][0]["nombre"] == "Madrid"
    assert fake.calls[0][1]["count"] == 3


@pytest.mark.asyncio
async def test_clima_local_con_coordenadas_no_geocodifica(monkeypatch):
    fake = FakeHTTP({clima.FORECAST_URL: FORECAST_MADRID})
    monkeypatch.setattr(clima, "get_http", lambda: fake)

    res = await server.clima_local_impl(latitud=40.4165, longitud=-3.70256, dias=3)
    assert res["encontrado"] is True
    assert res["ubicacion"]["origen"] == "coordenadas"
    assert res["ubicacion"]["latitud"] == 40.4165
    assert len(res["clima"]["dias"]) == 3
    assert all(clima.GEOCODING_URL not in c[0] for c in fake.calls)
    assert res["fuentes"][0]["nombre"] == "Open-Meteo Forecast"


@pytest.mark.asyncio
async def test_clima_local_con_lugar(monkeypatch):
    fake = FakeHTTP(
        {
            clima.GEOCODING_URL: GEO_MADRID,
            clima.FORECAST_URL: FORECAST_MADRID,
        }
    )
    monkeypatch.setattr(clima, "get_http", lambda: fake)

    res = await server.clima_local_impl(lugar="Madrid", dias=3)
    assert res["encontrado"] is True
    assert res["ubicacion"]["origen"] == "geocodificacion"
    assert res["ubicacion"]["nombre"] == "Madrid"
    assert res["ubicacion"]["pais"] == "España"
    assert res["clima"]["actual"]["descripcion"] == "Nublado"
    assert len(res["clima"]["dias"]) == 3
    assert len(res["fuentes"]) == 2
    assert "advertencia" not in res
    assert "coincidencias" not in res


@pytest.mark.asyncio
async def test_clima_local_lugar_no_encontrado(monkeypatch):
    fake = FakeHTTP({clima.GEOCODING_URL: {"results": []}})
    monkeypatch.setattr(clima, "get_http", lambda: fake)

    res = await server.clima_local_impl(lugar="Atlantis")
    assert res["encontrado"] is False
    assert "aviso" in res
    assert res["fuentes"][0]["nombre"] == "Open-Meteo Geocoding"


@pytest.mark.asyncio
async def test_clima_local_multiples_coincidencias(monkeypatch):
    fake = FakeHTTP(
        {
            clima.GEOCODING_URL: GEO_VARIAS,
            clima.FORECAST_URL: FORECAST_MADRID,
        }
    )
    monkeypatch.setattr(clima, "get_http", lambda: fake)

    res = await server.clima_local_impl(lugar="Madrid", dias=2)
    assert res["encontrado"] is True
    assert res["ubicacion"]["nombre"] == "Madrid"
    assert res["ubicacion"]["pais"] == "España"
    assert "advertencia" in res
    assert len(res["coincidencias"]) == 3
    assert res["coincidencias"][1]["pais"] == "Colombia"
    forecast_call = next(c for c in fake.calls if c[0] == clima.FORECAST_URL)
    assert forecast_call[1]["forecast_days"] == 2

    data = json.loads(
        await server.clima_local(lugar="Madrid", latitud=None, longitud=None, dias=2)
    )
    assert data["encontrado"] is True
    assert "advertencia" in data


@pytest.mark.asyncio
async def test_clima_local_sin_datos_devuelve_aviso(monkeypatch):
    res = await server.clima_local_impl()
    assert res["encontrado"] is False
    assert "lugar" in res["aviso"].lower()


@pytest.mark.asyncio
async def test_clima_local_tool_captura_errores(monkeypatch):
    async def falla(*args, **kwargs):
        raise SourceError("fallo simulado")

    monkeypatch.setattr(clima, "forecast", falla)
    data = json.loads(await server.clima_local(latitud=40.0, longitud=-3.0))
    assert "error" in data
