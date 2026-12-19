"""Pruebas unitarias de utilidades de normalización y parseo."""

from plantas_mcp.normalize import (
    dedupe_ci,
    extract_cultivar_from_quotes,
    genus_species,
    normalize_sci,
    normalize_text,
    rank_es,
    reconstruct_abstract,
    same_genus,
    same_species,
    slugify,
    truncate,
)


def test_normalize_text_quita_acentos_puntuacion_y_comillas():
    assert normalize_text("  Monstera  deliciosa (Liebm.)  ") == "monstera deliciosa liebm"
    assert normalize_text("Singônio 'Confetti'") == "singonio confetti"


def test_normalize_sci_elimina_palabras_de_rango():
    assert normalize_sci("Syngonium podophyllum var. typicum") == "syngonium podophyllum typicum"
    assert normalize_sci("Monstera deliciosa subsp. deliciosa") == "monstera deliciosa deliciosa"
    assert normalize_sci("Syngonium podophyllum 'Confetti'") == "syngonium podophyllum confetti"


def test_genus_species_y_comparaciones():
    assert genus_species("Monstera deliciosa Liebm.") == ("monstera", "deliciosa")
    assert genus_species("Monstera") == ("monstera", "")
    assert same_species("Monstera deliciosa", "Monstera deliciosa Liebm.")
    assert not same_species("Monstera deliciosa", "Monstera adansonii")
    assert not same_species("Monstera deliciosa", "Monstera")
    assert same_genus("Monstera deliciosa", "Monstera adansonii")
    assert same_genus("Monstera", "Monstera deliciosa")
    assert not same_genus("Monstera deliciosa", "Epipremnum aureum")


def test_extract_cultivar_from_quotes():
    assert extract_cultivar_from_quotes("Syngonium podophyllum 'Confetti'") == (
        "Syngonium podophyllum",
        "Confetti",
    )
    assert extract_cultivar_from_quotes("Monstera deliciosa “Thai Constellation”") == (
        "Monstera deliciosa",
        "Thai Constellation",
    )
    assert extract_cultivar_from_quotes("Monstera deliciosa") == ("Monstera deliciosa", None)


def test_slugify():
    assert slugify("Lengua de suegra") == "lengua-de-suegra"
    assert slugify("Monstera deliciosa (Liebm.)") == "monstera-deliciosa-liebm"
    assert slugify("  ñandú  y  café ") == "nandu-y-cafe"


def test_reconstruct_abstract():
    inverted = {"Las": [0], "raíces": [1], "crecen": [2], "mejor": [3]}
    assert reconstruct_abstract(inverted) == "Las raíces crecen mejor"
    assert reconstruct_abstract(None) == ""
    assert reconstruct_abstract({}) == ""
    assert reconstruct_abstract({"a": "no-es-lista"}) == ""


def test_dedupe_ci_y_truncate():
    assert dedupe_ci(["Monstera", "monstera", " Monstera ", "Syngonium", ""]) == [
        "Monstera",
        "Syngonium",
    ]
    assert dedupe_ci(["a", "b", "c"], limit=2) == ["a", "b"]
    assert truncate("hola mundo de las plantas", 12).endswith("[…]")
    assert truncate("corto", 12) == "corto"
    assert truncate(None, 5) == ""


def test_rank_es():
    assert rank_es("SPECIES") == "especie"
    assert rank_es("genus") == "género"
    assert rank_es(None) == "desconocido"
    assert rank_es("CUSTOM") == "custom"
