---
name: identificacion-taxonomica
description: Resuelve nombres comunes o científicos de plantas a taxonomía aceptada, interpreta sinónimos, cultivares y ambigüedades, y decide cuándo pedir confirmación o foto. Úsala cuando el nombre es dudoso, hay sinónimos o cultivares, o antes de dar pautas específicas de una planta.
---

# Identificación taxonómica

Objetivo: partir de una identificación **fiable y trazable** antes de dar cuidados, diagnóstico o reproducción. Un nombre mal resuelto cambia por completo las pautas (luz, riego, toxicidad, época de esqueje).

## Flujo obligatorio

1. **Resolver** con `plantas_resolver_planta(nombre)`. Llama con el término tal como lo escribió la persona (incluye cultivar o descriptor comercial si lo dio: «singonio confetti», «Monstera variegata»).
2. **Leer la respuesta con atención**:
   - `resuelto`: si es `false`, no inventes especie; pide nombre científico, foto o descripción.
   - `nombre_cientifico` / `nombre_aceptado`, `autoria`, `rango`, `familia`.
   - `rango_codigo`: `species`, `genus`, `subspecies`, `variety`, `form`, etc.
   - `estado_nomenclatural` y `sinonimo_coincidente` (p. ej. *Sansevieria trifasciata* → aceptado *Dracaena trifasciata*).
   - `metodo_resolucion`: de dónde salió la coincidencia (GBIF, iNaturalist, COL).
   - `cultivar_o_descriptor_no_resuelto`: término comercial o de cultivar que no forma parte del nombre botánico.
   - `candidatos_alternativos`: especies o géneros parecidos con los que podría haberse confundido.
   - `avisos`: léelos siempre y trasládalos a la respuesta cuando sean relevantes.
   - `enlaces`: POWO, GBIF, iNaturalist y referencias Pl@ntNet (`plantnet_identify`, `plantuse` y `plantnet_geo`); el resolver ya devuelve los enlaces de Pl@ntNet y la ficha añade `plantuse` si existe.
3. **Ficha** con `plantas_ficha_planta(nombre_cientifico)` cuando necesites sinónimos, morfología, rango nativo, hábitat o resúmenes para desambiguar o contextualizar.
4. **Verificación adicional** (si hay duda real): busca morfología diagnóstica en fuentes botánicas o de extensión con `plantas_leer_fuente` o `websearch`; contrasta con la descripción de la persona/foto.

## Cómo interpretar y comunicar

- **Nivel de confianza**: indica si la identificación es *alta* (nombre científico exacto o nombre común inequívoco con coincidencia de especie), *media* (varios candidatos del mismo género, cultivar no resuelto) o *baja* (solo género/familia o sin resolución).
- **Sinónimos**: usa el nombre aceptado actual y menciona el sinónimo entre paréntesis una vez, p. ej. *Dracaena trifasciata* (antes *Sansevieria trifasciata*). Los nombres hortícolas antiguos siguen siendo útiles para que la persona se ubique.
- **Cultivares y nombres comerciales**: no son nombres científicos. El cultivar va entre comillas simples y sin cursiva: *Syngonium podophyllum* 'Confetti'. Los nombres comerciales/marcas (p. ej. 'Pink Splash' registrado) pueden referirse a cultivares distintos según vivero. Si el término no se resuelve, dilo y explica qué rasgos del cultivar pueden cambiar el cuidado (variegación → más luz, crecimiento más lento; enanismo; tonos rosados → más luz filtrada; etc.) sin inventar características.
- **Resolución a nivel de género**: no elijas una especie al azar. Presenta 2–4 especies frecuentes del género (con su nombre común si lo tienes) y pide una foto o datos clave (forma/tamaño de hoja, tallo, porte, manchas, peciolo, fenestraciones).
- **Ambigüedad por nombre común**: los nombres comunes varían por país y región. Si hay varios candidatos de familias distintas, explica la confusión (p. ej. «lengua de suegra» = *Dracaena trifasciata*; «lengua de vaca» puede ser *Gasteria* o *Sansevieria* según región).
- **Siempre en español** y con el nombre científico en cursiva. Incluye familia y, si es útil, si es especie, género, variedad o cultivar.
- Si la identificación es ambigua o a nivel de género, presenta una **tabla de candidatos** (nombre científico, nombre común, rasgo distintivo, confianza) con `salida-visual`; pide foto/descripción si no hay resolución suficiente.
- Incluye los **enlaces de verificación y comparación visual** devueltos por `plantas_resolver_planta`/`plantas_ficha_planta` (iNaturalist, GBIF, POWO, Wikipedia, Pl@ntNet Identify, PlantUse y GeoPl@ntNet) en formato Markdown; incluye siempre al menos Pl@ntNet Identify y, si existe, PlantUse. Si hay candidatos, enlaza sus URLs de iNaturalist para que la persona compare fotos. Puedes usar `plantas_plantnet_geo` para fotos con licencia, nombres comunes adicionales y distribución cuando esté disponible. No inventes enlaces.

## Qué preguntar cuando falta información

Pide una foto nítida de la planta completa, de una hoja (haz y envés) y del tallo/uniones; o pide describir: tamaño y forma de hoja, disposición (alterna/opuesta), margen, nerviación, presencia de fenestraciones/variegación, tallo (erguido/rastrero/trepador), savia, tamaño de la maceta y contexto (interior/exterior, país/ciudad).

## Errores frecuentes que debes evitar

- Dar por buena la primera coincidencia de iNaturalist o GBIF cuando el nombre es un descriptor comercial o un nombre común polisémico.
- Convertir un cultivar en especie (p. ej. «Monstera variegata» no es una especie: es *Monstera deliciosa* variegada).
- Usar el nombre más reciente sin mencionar el sinónimo que la persona conoce, o al contrario, usar solo el sinónimo antiguo.
- Afirmar toxicidad, origen geográfico o propiedades sin resolver la especie y consultar la fuente correspondiente.

Consulta `references/nombres-comunes-sinonimos.md` para ejemplos frecuentes y criterios de desambiguación.
