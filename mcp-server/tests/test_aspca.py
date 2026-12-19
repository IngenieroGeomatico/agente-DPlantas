"""Pruebas unitarias del parser de ASPCA y generación de slugs."""

from plantas_mcp.sources.aspca import (
    _matches_target,
    candidate_slugs,
    parse_aspca_html,
    parse_toxicity,
)

ASPCA_HTML = """
<!DOCTYPE html>
<html><head><title>Swiss Cheese Plant | ASPCA</title></head>
<body>
<main>
  <h1>Swiss Cheese Plant</h1>
  <div>
    <p><strong>Scientific Name:</strong> Monstera deliciosa</p>
    <p><strong>Family:</strong> Araceae</p>
    <p><strong>Toxicity:</strong> Toxic to Dogs, Toxic to Cats, Toxic to Horses</p>
    <p><strong>Toxic Principles:</strong> Insoluble calcium oxalates</p>
    <p><strong>Clinical Signs:</strong> Oral irritation, pain and swelling of mouth, tongue and lips,
       excessive drooling, vomiting, and difficulty swallowing.</p>
    <p><strong>Additional Information:</strong> Common houseplant with fenestrated leaves.</p>
  </div>
  <p>If you suspect your pet may have ingested a potentially toxic substance, call the ASPCA.</p>
</main>
</body></html>
"""


def test_parse_aspca_html_extrae_campos():
    parsed = parse_aspca_html(ASPCA_HTML)
    assert parsed is not None
    assert parsed["nombre_cientifico_aspca"] == "Monstera deliciosa"
    assert parsed["familia"] == "Araceae"
    assert parsed["toxicidad_texto"] == "Toxic to Dogs, Toxic to Cats, Toxic to Horses"
    assert parsed["principios_toxicos"] == "Insoluble calcium oxalates"
    assert parsed["signos_clinicos"].startswith("Oral irritation")
    assert "drooling" in parsed["signos_clinicos"]
    assert parsed["informacion_adicional"] == "Common houseplant with fenestrated leaves."


def test_parse_aspca_html_sin_ficha_devuelve_none():
    assert parse_aspca_html("<html><body><h1>No encontrada</h1></body></html>") is None
    assert parse_aspca_html("") is None


def test_parse_toxicity_combinaciones():
    assert parse_toxicity("Toxic to Dogs, Toxic to Cats") == {
        "perros": True,
        "gatos": True,
        "caballos": None,
    }
    assert parse_toxicity("Non-Toxic to Dogs, Non-Toxic to Cats, Non-Toxic to Horses") == {
        "perros": False,
        "gatos": False,
        "caballos": False,
    }
    assert parse_toxicity("Toxic to Dogs, Non-Toxic to Cats") == {
        "perros": True,
        "gatos": False,
        "caballos": None,
    }
    assert parse_toxicity("Toxic to Dogs, Toxic to Cats, Toxic to Horses Non-Toxic to Horses") is not None
    assert parse_toxicity(None) == {"perros": None, "gatos": None, "caballos": None}


def test_candidate_slugs_incluye_variantes_sin_apostrofo():
    slugs = candidate_slugs(
        "Sansevieria trifasciata",
        common_names=["mother-in-law's-tongue", "snake plant", "Swiss cheese plant, Monstera"],
    )
    assert "mother-in-law-s-tongue" in slugs
    assert "mother-in-laws-tongue" in slugs
    assert "snake-plant" in slugs
    assert "swiss-cheese-plant" in slugs
    assert len(slugs) == len(set(slugs))
    assert all(s == s.lower() for s in slugs)


def test_candidate_slugs_respeta_limite():
    names = [f"planta {i}" for i in range(20)]
    slugs = candidate_slugs("Monstera deliciosa", common_names=names, limit=5)
    assert len(slugs) == 5


def test_matches_target_exacto_synonym_and_genus():
    assert _matches_target("Monstera deliciosa", ["Monstera deliciosa"]) == (True, True)
    # Mismo epíteto en otro género (sinónimo Sansevieria/Dracaena)
    matched, exact = _matches_target("Sansevieria trifasciata", ["Dracaena trifasciata"])
    assert matched is True and exact is False
    # Coincidencia parcial de género
    matched, exact = _matches_target("Monstera deliciosa", ["Monstera adansonii"])
    assert matched is True and exact is False
    # Especies distintas del mismo género no deben validarse como ficha exacta
    assert _matches_target("Syngonium podophyllum", ["Monstera deliciosa"]) == (False, False)
