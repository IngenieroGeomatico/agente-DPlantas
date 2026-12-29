# Catálogo de fuentes de calidad

> Úsalas para localizar y contrastar; verifica siempre la URL y el contenido real antes de citar. Las APIs se consultan a través de las herramientas MCP (`plantas_*`), pero puedes leer páginas concretas con `plantas_leer_fuente`.
>
> Para el catálogo de fuentes gráficas oficiales (fotos, mapas, ilustraciones y guías visuales), consulta [fuentes-graficas.md](fuentes-graficas.md).

## Taxonomía y biodiversidad

- **Catalogue of Life / WCVP (POWO)**: taxonomía aceptada y distribución nativa; el MCP enlaza POWO vía COL. https://www.catalogueoflife.org/ · https://powo.science.kew.org/
- **GBIF Backbone Taxonomy**: nombres aceptados, sinónimos, descripciones, distribución y metadatos. https://www.gbif.org/
- **iNaturalist**: nombres comunes en español/inglés, observaciones, fotos para desambiguar. https://www.inaturalist.org/ (base ciudadana; no sustituye a un taxónomo).
- **Pl@ntNet Identify**: fichas de especies con nombres comunes multilingües, sinónimos, imágenes etiquetadas por órgano con autor/licencia, observaciones y enlaces (GBIF, POWO, IPNI, EPPO, IUCN). https://identify.plantnet.org/ · Requiere nombre científico completo con autoría; la web puede mostrar una verificación anti-bots (Friendly Guard), por lo que el MCP obtiene la ficha del BFF público de GeoPl@ntNet y devuelve el enlace a Identify.
- **Pl@ntUse**: enciclopedia de plantas útiles de Pl@ntNet (base colaborativa): ficha, nombres populares, cultivares y usos. https://plantuse.plantnet.org/ · Contrástala con fuentes botánicas oficiales para fines hortícolas o de seguridad.
- **GeoPl@ntNet**: modelos de distribución y ocurrencias de flora (sobre todo europea) por área y modelo, más fichas y visor cartográfico. https://geo.plantnet.org/ · API abierta `https://geo-api.plantnet.org/v2/` (vía `plantas_plantnet_geo`). Los modelos no equivalen a rango nativo; distingue observaciones ciudadanas de distribución modelada.
- **World Flora Online**: https://www.worldfloraonline.org/
- **IPNI (International Plant Names Index)**: autoría y publicación de nombres botánicos. https://www.ipni.org/
- **Kew Science / Plants of the World Online**: monografías y floras.
- **Wikipedia/Wikispecies/Wikimedia Commons**: contexto y galería; terciario, verificar datos en fuentes primarias.

## Meteorología y geocodificación (contexto orientativo)

- **Open-Meteo Geocoding**: https://open-meteo.com/en/docs/geocoding-api · API `https://geocoding-api.open-meteo.com/v1/search` (vía `plantas_geocodificar_lugar`). Sin clave; atribución a Open-Meteo (https://open-meteo.com/).
- **Open-Meteo Forecast**: https://open-meteo.com/en/docs · API `https://api.open-meteo.com/v1/forecast` (vía `plantas_clima_local`). Previsión orientativa con código WMO, temperaturas, lluvia, viento, UV y salida/puesta de sol; **no sustituye los avisos meteorológicos oficiales** (AEMET, servicios nacionales o protección civil). Atribución: datos de Open-Meteo, CC BY 4.0.

## Acceso a documentación con JavaScript

- **Playwright MCP** (servidor local `playwright` en OpenCode): https://github.com/microsoft/playwright-mcp · herramientas `playwright_browser_*` en modo headless y aislado. Úsalo solo para leer páginas botánicas u oficiales que requieren JavaScript o bloquean clientes HTTP; no es una fuente científica y no debe emplearse para subir archivos, rellenar formularios, ejecutar JS, iniciar sesión ni eludir CAPTCHAs o restricciones. Cita la URL oficial de la página consultada, no la herramienta.

## Literatura científica

- **OpenAlex**: https://openalex.org/ (metadatos, acceso abierto, citas; vía `plantas_buscar_literatura`).
- **Europe PMC**: https://europepmc.org/ (literatura biomédica y ciencias de la vida, resúmenes y OA).
- **PubMed**: https://pubmed.ncbi.nlm.nih.gov/
- **Google Scholar / Semantic Scholar**: https://scholar.google.com/ · https://www.semanticscholar.org/ (localización; lee el original).
- **DOAJ** (revistas de acceso abierto revisadas): https://doaj.org/
- **SciELO** (Iberoamérica): https://www.scielo.org/
- Revistas hortícolas/agronómicas de referencia: *HortScience*, *HortTechnology*, *Scientia Horticulturae*, *Journal of Horticultural Science and Biotechnology*, *Acta Horticulturae* (congresos ISHS), *Journal of Plant Nutrition*, *Plant Disease*, *Crop Protection*, *Biological Control*, *Pest Management Science*.

## Toxicidad para mascotas y personas

- **ASPCA Animal Poison Control – Toxic and Non-Toxic Plants**: https://www.aspca.org/pet-care/animal-poison-control/toxic-and-non-toxic-plants (fichas por nombre científico/common; citar URL concreta).
- **ASPCA APCC**: (888) 426-4435 (EE. UU., 24 h, tarifa).
- **Pet Poison Helpline**: https://www.petpoisonhelpline.com/ (855) 764-7661 (EE. UU., tarifa).
- **Instituto Nacional de Toxicología y Ciencias Forenses (España)**: 91 562 04 20 (personas, 24 h).
- **Servicios de toxicología veterinaria**: consultar el colegio veterinario/localidad; en Latinoamérica no hay línea regional única.
- **Venomous/poisonous plants** (personas): servicios nacionales de toxicología y urgencias médicas.

## Horticultura, extensión y fitosanidad

- **NC State Extension – Plant Toolbox**: https://plants.ces.ncsu.edu/ (fichas de especies, cultivares, usos; excelente para plantas ornamentales).
- **Clemson Home & Garden Information Center (HGIC)**: https://hgic.clemson.edu/
- **Penn State Extension**: https://extension.psu.edu/
- **University of Florida IFAS Extension (EDIS)**: https://edis.ifas.ufl.edu/
- **Missouri Botanical Garden – Plant Finder**: https://www.missouribotanicalgarden.org/plantfinder/
- **Royal Horticultural Society (RHS)**: https://www.rhs.org.uk/ (cuidados, plagas, poda; clima UK).
- **UC IPM (University of California Statewide IPM Program)**: https://ipm.ucanr.edu/ (manejo integrado de plagas y enfermedades).
- **USDA ARS / PLANTS Database / Cooperative Extension**: https://www.ars.usda.gov/ · https://plants.usda.gov/ · https://extension.org/
- **NC State / eXtension / Garden Ecology Lab** para ciencias ciudadanas y sombra.
- **American Horticultural Society / RHS / Garden Organic** para práctica hortícola.
- **Ministerios/administraciones locales** para normativa fitosanitaria y productos autorizados (en España, MAPA y comunidades autónomas; en EE. UU., EPA y extensión estatal; en la UE, ECHA/EU Pesticides Database).

## Botánica y fisiología

- **Libros de referencia**: *Plant Physiology and Development* (Taiz et al.), *Botany: An Introduction to Plant Biology* (Mauseth), *Horticultural Science* (Janick), *The Vegetable Garden* / *Plant Propagation* (American Horticultural Society) para contexto; citar edición/página si se usa texto.
- **TROPICOS / Flora Mesoamericana / Flora of North America / Anthos (España)**: floras regionales.
- **Botanical Society of America** recursos docentes: https://botany.org/

## Cómo evaluar una fuente

1. Autoría institucional reconocida (universidad, jardín botánico, sociedad científica, agencia).
2. Fecha de publicación/actualización reciente o edición revisada.
3. Método y referencias citadas; si es artículo, revisión por pares e idioma.
4. Especificidad: ¿habla de la misma especie/cultivar y condiciones comparables (invernadero vs interior, clima)?
5. Independencia comercial: desconfía de fichas de viveros/productos sin respaldo.
6. Coherencia con otras fuentes; si hay discrepancia, repórtala en lugar de elegir al azar.

## Señales de alerta (no citar sin mucha cautela)

- Revistas sin revisión por pares real o con tasas abusivas (lista Beall/DOAJ ausente), artículos generados por IA sin verificación.
- Titulares de prensa que exageran resultados in vitro en extractos.
- Blogs comerciales que venden el producto recomendado sin citar fuentes.
- Foros/redes como única base de una afirmación de toxicidad, dosis o patología.
