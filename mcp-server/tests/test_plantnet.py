"""Pruebas unitarias de Pl@ntNet Identify / GeoPl@ntNet y de su integración MCP."""

import pytest

from plantas_mcp import server, taxonomy
from plantas_mcp.http import SourceError
from plantas_mcp.sources import plantnet

AMARC = {
    "species": {"name": "× Amarcrinum memoria-corsii", "author": "(Ragion.) H.E.Moore"},
    "family": {"name": "Amaryllidaceae"},
    "genus": {"name": "Amarcrinum"},
    "commonNames": ["Memorium", "memorium", "Amarcrinum"],
    "synonyms": ["× Crindonna memoria-corsii Ragion."],
    "links": [
        "https://identify.plantnet.org/es/k-world-flora/species/%C3%97%20Amarcrinum%20memoria-corsii%20(Ragion.)%20H.E.Moore/data",
        "https://www.gbif.org/species/4013973",
        "https://powo.science.kew.org/taxon/urn:lsid:ipni.org:names:77155759-1",
    ],
    "images": {
        "habit": [
            {
                "o": "https://bs.plantnet.org/image/o/abc",
                "m": "https://bs.plantnet.org/image/m/abc",
                "s": "https://bs.plantnet.org/image/s/abc",
                "author": "Autora",
                "license": "cc-by-sa",
                "licenseUrl": "https://creativecommons.org/licenses/by-sa/4.0/",
                "observationId": "123",
            }
        ],
        "flower": [
            {"m": "https://bs.plantnet.org/image/m/def", "author": "Autor"},
            {"m": "https://bs.plantnet.org/image/m/ghi", "author": "Otra"},
        ],
    },
    "imagesCount": 3,
    "imagesCountByOrgan": {"habit": 1, "flower": 2},
    "observationsCount": 1,
    "projects": ["k-world-flora", "k-northern-africa"],
    "iucn": {"category": {"code": "LC"}, "link": "https://iucn.org/x", "id": 7},
    "gbif": {"id": 4013973},
    "powo": {"id": "urn:lsid:ipni.org:names:77155759-1"},
    "ipni": {"id": "77155759-1"},
    "eppo": {"code": "AMCME"},
}


def test_candidate_names_incluye_hibridos_y_autorias():
    names = plantnet.candidate_names(
        "×Amarcrinum memoria-corsii",
        author="(Ragion.) H.E.Moore",
        aliases=["×Amarcrinum memoria-corsii (Ragion.) H.E.Moore", "Amarcrinum memoria-corsii"],
    )
    assert names[0] == "× Amarcrinum memoria-corsii (Ragion.) H.E.Moore"
    assert "× Amarcrinum memoria-corsii" in names
    assert "×Amarcrinum memoria-corsii (Ragion.) H.E.Moore" in names


def test_summarize_species_extrae_ficha_estable():
    res = plantnet.summarize_species(AMARC, lang="es")
    assert res["nombre_cientifico"] == "× Amarcrinum memoria-corsii"
    assert res["autoria"] == "(Ragion.) H.E.Moore"
    assert res["familia"] == "Amaryllidaceae"
    assert res["nombres_comunes"] == ["Memorium", "Amarcrinum"]
    assert res["sinonimos"] == ["× Crindonna memoria-corsii Ragion."]
    assert res["imagenes_total"] == 3
    assert res["observaciones"] == 1
    assert res["estado_iucn"]["categoria"] == "LC"
    assert res["gbif_id"] == 4013973
    assert res["eppo_code"] == "AMCME"
    assert res["url_identify"].startswith("https://identify.plantnet.org/es/")
    assert res["url_geo"] == "https://geo.plantnet.org/en"
    by_organ = [i["organo"] for i in res["imagenes"]]
    assert by_organ == ["habit", "flower", "flower"]
    assert res["imagenes"][0]["organo_es"] == "porte"
    assert res["imagenes"][0]["licencia"] == "cc-by-sa"


class FakeHTTP:
    def __init__(self, responses=None, posts=None):
        self.responses = responses or {}
        self.posts = posts or {}
        self.calls = []
        self.post_calls = []

    async def get_json(self, url, *, params=None, ttl=0.0, **kwargs):
        self.calls.append((url, params))
        for needle, value in self.responses.items():
            if needle in url:
                if isinstance(value, Exception):
                    raise value
                return value
        raise SourceError(f"La fuente {url} respondió con error HTTP 404")

    async def post_json(self, url, *, body=None, ttl=0.0, **kwargs):
        self.post_calls.append((url, body))
        for needle, value in self.posts.items():
            if needle in url:
                if isinstance(value, Exception):
                    raise value
                return value
        raise SourceError(f"La fuente {url} respondió con error HTTP 404")


@pytest.mark.asyncio
async def test_lookup_species_prueba_variantes_y_encuentra_hibrido(monkeypatch):
    fake = FakeHTTP(
        responses={
            "%C3%97%20Amarcrinum%20memoria-corsii": AMARC,
        }
    )
    monkeypatch.setattr(plantnet, "get_http", lambda: fake)

    res = await plantnet.lookup_species(
        "Amarcrinum memoria-corsii",
        author="(Ragion.) H.E.Moore",
        aliases=["×Amarcrinum memoria-corsii (Ragion.) H.E.Moore"],
    )
    assert res is not None
    assert res["nombre_cientifico"] == "× Amarcrinum memoria-corsii"
    assert res["consulta_usada"] == "× Amarcrinum memoria-corsii (Ragion.) H.E.Moore"
    assert len(fake.calls) >= 3
    assert "%C3%97%20Amarcrinum" in fake.calls[-1][0]


@pytest.mark.asyncio
async def test_lookup_species_devuelve_none_si_404(monkeypatch):
    fake = FakeHTTP()
    monkeypatch.setattr(plantnet, "get_http", lambda: fake)
    assert await plantnet.lookup_species("Especie inexistente", author="Autor") is None


@pytest.mark.asyncio
async def test_geo_species_models_y_ocurrencias(monkeypatch):
    fake = FakeHTTP(
        responses={
            "/geoplantnet/france/species/model": {
                "species_name": "Urtica dioica L.",
                "models": [
                    {"model_code": "sat-eu-1", "label": 6837, "default_species": False},
                    {"model_code": "cubes-eu-1", "label": 161, "default_species": True},
                ],
            }
        },
        posts={
            "/occurrences/nearest": {
                "occurrences": [
                    {
                        "species": {"name": "Urtica dioica", "author": "L."},
                        "source": "gbif",
                        "url": "https://www.gbif.org/occurrence/1",
                        "year": 2020,
                        "month": 5,
                        "day": 2,
                        "longitude": 2.35,
                        "latitude": 48.85,
                        "distance_m": 123.456,
                    }
                ]
            }
        },
    )
    monkeypatch.setattr(plantnet, "get_http", lambda: fake)

    models = await plantnet.geo_species_models("Urtica dioica L.", "France")
    assert [m["model_code"] for m in models] == ["sat-eu-1", "cubes-eu-1"]
    assert models[1]["por_defecto"] is True

    occ = await plantnet.geo_nearest_occurrences(
        "cubes-eu-1", 161, 2.3522, 48.8566, limit=3
    )
    assert occ[0]["distancia_m"] == 123.5
    assert occ[0]["url"] == "https://www.gbif.org/occurrence/1"
    url, body = fake.post_calls[0]
    assert url.endswith("/occurrences/nearest")
    assert body == {
        "model_code": "cubes-eu-1",
        "coordinates": [2.3522, 48.8566],
        "species_label": 161,
        "limit": 3,
    }


@pytest.mark.asyncio
async def test_geo_species_models_devuelve_lista_vacia_si_error(monkeypatch):
    fake = FakeHTTP(
        responses={
            "/geoplantnet/france/species/model": SourceError(
                "La fuente respondió con error HTTP 404"
            )
        }
    )
    monkeypatch.setattr(plantnet, "get_http", lambda: fake)
    assert await plantnet.geo_species_models("Monstera deliciosa Liebm.", "france") == []


def test_geo_map_url():
    url = plantnet.geo_map_url(
        "france",
        {"model_code": "cubes-eu-1", "label": 161},
        lat=48.8566,
        lon=2.3522,
    )
    assert url == (
        "https://geo.plantnet.org/en/geoplantnet/france"
        "?service=species&layerId=161&lat=48.8566&lng=2.3522&zoom=14"
    )


def test_marcador_hibrido_gbif():
    match = {
        "nombre_canonico": "Amarcrinum memoria-corsii",
        "nombre_cientifico": "× Amarcrinum memoria-corsii (Ragion.) H.E.Moore",
    }
    assert taxonomy._gbif_accepted_name(match) == "× Amarcrinum memoria-corsii"


@pytest.mark.asyncio
async def test_plantnet_geo_impl_combina_ficha_y_modelos(monkeypatch):
    async def fake_core(nombre):
        return {
            "consulta": nombre,
            "resuelto": True,
            "nombre_cientifico": "× Amarcrinum memoria-corsii",
            "autoria": "(Ragion.) H.E.Moore",
            "rango": "especie",
            "familia": "Amaryllidaceae",
            "enlaces": {"gbif": "https://www.gbif.org/species/4013973"},
        }

    async def fake_lookup(*args, **kwargs):
        return plantnet.summarize_species(AMARC, lang="es")

    async def fake_models(full_name, area):
        return [{"model_code": "cubes-eu-1", "label": 161, "por_defecto": True}]

    async def fake_nearest(model_code, species_label, longitude, latitude, *, limit=5):
        return [{"distancia_m": 10.0, "url": "https://www.gbif.org/occurrence/1"}]

    monkeypatch.setattr(taxonomy, "_resolve_core", fake_core)
    monkeypatch.setattr(plantnet, "lookup_species", fake_lookup)
    monkeypatch.setattr(plantnet, "geo_species_models", fake_models)
    monkeypatch.setattr(plantnet, "geo_nearest_occurrences", fake_nearest)

    res = await server.plantnet_geo_impl(
        "Amarcrinum memoria-corsii", area="france", latitud=48.85, longitud=2.35, limite=2
    )
    assert res["plantnet"]["nombre_cientifico"] == "× Amarcrinum memoria-corsii"
    assert res["geoplantnet"]["modelo_por_defecto"]["model_code"] == "cubes-eu-1"
    assert res["geoplantnet"]["ocurrencias_cercanas"]["resultados"][0]["distancia_m"] == 10.0
    assert "layerId=161" in res["enlace_geo"]


@pytest.mark.asyncio
async def test_plantnet_geo_impl_sin_resolucion(monkeypatch):
    async def fake_core(nombre):
        return {"consulta": nombre, "resuelto": False, "avisos": ["No resuelto"]}

    monkeypatch.setattr(taxonomy, "_resolve_core", fake_core)
    res = await server.plantnet_geo_impl("planta inventada")
    assert res["resuelto"] is False
    assert res["avisos"] == ["No resuelto"]
