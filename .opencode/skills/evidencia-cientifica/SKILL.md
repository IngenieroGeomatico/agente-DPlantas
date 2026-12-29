---
name: evidencia-cientifica
description: Cómo buscar, evaluar, contrastar y citar fuentes botánicas y hortícolas (OpenAlex, Europe PMC, extensión universitaria, RHS, UC IPM, POWO, ASPCA, Open-Meteo, Playwright para páginas con JS), jerarquía de evidencia, límites y cómo distinguir ciencia de práctica hortícola. Úsala para fundamentar respuestas y citar correctamente.
---

# Evidencia y fuentes

Objetivo: que cada afirmación relevante sea **trazable, honesta y proporcionada a la evidencia disponible**, sin inventar citas ni exagerar certezas. En horticultura doméstica la evidencia específica por especie/cultivar suele ser escasa; la calidad de la respuesta está en reconocerlo y extrapolar con criterio.

## Flujo de búsqueda y lectura

1. **Identifica el taxón** con `plantas_resolver_planta` / `plantas_ficha_planta` (nombre aceptado y sinónimos).
2. **Define la pregunta**: ¿diagnóstico? ¿propagación? ¿sustrato? ¿toxicidad? ¿normativa? Si necesita distribución, modelos geográficos o fotos con licencia, consulta `plantas_plantnet_geo`.
3. **Busca literatura** con `plantas_buscar_literatura`:
   - Consultas en **inglés**, con nombre científico + término técnico: p. ej. *Monstera deliciosa root rot recovery*, *Syngonium podophyllum stem cutting rooting substrate*, *aroid indoor substrate aeration*, *calcium oxalate raphides Araceae cats*, *Tetranychus urticae biological control ornamental*.
   - Prueba sinónimos y nombres más amplios del grupo (*Araceae cuttings rooting media*, *indoor foliage light acclimation*).
   - Usa `solo_acceso_abierto: true` si quieres textos completos; `desde` para actualidad; `limite` 4–10.
   - Lee títulos, año, revista, DOI, acceso abierto y resumen. No cites un artículo por el título: lee el resumen y, si es posible, el texto completo (URL OA o PDF con `plantas_leer_fuente`).
4. **Lee fuentes oficiales** con `plantas_leer_fuente(url, max_caracteres, inicio)` para extraer texto limpio y paginar; usa `websearch`/`webfetch` para localizar páginas o normativa actual. Si una página oficial depende de JavaScript o bloquea la descarga directa, puedes abrirla con las herramientas de solo lectura de Playwright (`playwright_browser_navigate`, `playwright_browser_snapshot`), sin subir archivos, rellenar formularios ni ejecutar JS, y sin intentar saltar CAPTCHAs; cita siempre la URL oficial concreta. Playwright es un medio de acceso a la documentación, no una fuente científica.
5. **Contexto climático** (si procede): `plantas_geocodificar_lugar` y `plantas_clima_local` (Open-Meteo) aportan coordenadas y una previsión orientativa para heladas, calor, lluvia o estacionalidad. No son evidencia científica ni sustituyen avisos meteorológicos oficiales; cítalos como datos orientativos de Open-Meteo.
6. **Contrasta al menos 2 fuentes independientes** cuando sea posible (p. ej. un artículo + una ficha de extensión). Si no hay evidencia específica, dilo explícitamente y explica de qué grupo/estudio extrapolas.
7. **Cita en la respuesta** con autor/organización, título, año (si aplica), URL o DOI y fecha de consulta cuando corresponda. Usa enlaces reales obtenidos de las herramientas; nunca construyas DOI/URL «a ojo».

## Jerarquía de evidencia (orientativa)

1. **Revisiones sistemáticas/metaanálisis y artículos experimentales revisados por pares** relevantes para la especie/grupo y condición (invernadero, interior, campo).
2. **Estudios experimentales de horticultura/agronomía** (sustratos, luz, riego, propagación, control de plagas) y **monografías/fichas botánicas revisadas** (floras, POWO/WCVP, GBIF, World Flora Online, instituciones botánicas).
3. **Documentación oficial de extensión universitaria, RHS, UC IPM, USDA/ARS, servicios fitosanitarios, ASPCA** (síntesis técnicas basadas en ciencia y experiencia, con autoría institucional).
4. **Enciclopedias y wikis botánicas** (Wikipedia, iNaturalist como base de datos ciudadana): útiles para contexto/nombres/enlaces, no como autoridad primaria; verifican datos en fuentes primarias.
5. **Libros de divulgación, viveros, blogs, redes sociales**: experiencia práctica valiosa pero evidencia anecdótica; úsalos solo para práctica hortícola extendida, marcándolo como tal.

No descartes automáticamente un estudio por revista/país, pero evalúa: revisión por pares, diseño (controles, repeticiones, tamaño de muestra), condiciones (invernadero vs casa), especie/cultivar, duración y conflicto de intereses. Cuidado con revistas depredadoras y con artículos que solo caracterizan extractos in vitro sin aplicación práctica.

## Distinguir evidencia de práctica hortícola

- **Evidencia**: «en estudios de propagación de aráceas, esquejes con nodo enraízaron en perlita/vermiculita…» (cita concreta).
- **Mecanismo fisiológico bien establecido**: las raíces necesitan oxígeno; el exceso de agua reduce su difusión; los oxalatos de calcio irritan mucosas.
- **Consenso institucional**: extensión universitaria sobre dejar secar el sustrato entre riegos, toxicidad ASPCA.
- **Práctica extendida/anecdótica**: canela en cortes, peróxido diluido, «una capa de grava mejora el drenaje», proporciones exactas de mezclas. Si se menciona, etiquetarla como práctica y no atribuirle eficacia probada.
- No mezcles niveles: si una recomendación es práctica, no la cites como «estudios demuestran».

## Redacción y citas

- Al final de cada bloque importante o en sección **Fuentes**, lista 1–5 referencias realmente consultadas con enlace funcional/DOI y tipo de fuente.
- Texto con afirmaciones cuantitativas (temperaturas, tiempos, dosis, porcentajes) debe llevar fuente o marcarse como orientación práctica.
- No inventes autores, años, títulos, DOIs, números de páginas, citas textuales ni resultados. Si una búsqueda no devuelve nada o falla, dilo («la búsqueda no devolvió resultados específicos») y responde con fuentes generales/consenso.
- Diferencia claramente: **qué sabemos** / **qué es probable pero incierto** / **qué falta por confirmar**.
- Fecha la consulta si la info puede cambiar (fitosanitarios, normativa, disponibilidad de productos).
- Las tablas, diagramas y líneas de tiempo deben ser coherentes con las fuentes y no inventar cifras; si un dato es orientativo, márcalo en la propia tabla o leyenda.
- **Fuentes gráficas**: fotos y mapas de iNaturalist/GBIF/POWO/Wikipedia son contexto visual y verificación de identificación/distribución, no autoridad para cuidados. Para diagnóstico o manejo, prioriza figuras de artículos revisados por pares y guías oficiales de extensión/RHS/UC IPM comprobadas. Cita la URL con fecha de consulta, no incrustes imágenes remotas y evita Pinterest, blogs o imágenes sueltas sin origen como evidencia.

## Limitaciones frecuentes en plantas de interior

- La mayoría de estudios hortícolas se hacen en invernadero con luz/temperatura controladas y cultivares comerciales; extrapolar a casa requiere prudencia.
- Cultivares (`'Confetti'`, `'Thai Constellation'`) rara vez tienen estudios propios; se aplica la fisiología de la especie y se marca la incertidumbre.
- El sustrato, la maceta, la luz real y el clima local varían mucho; por eso las pautas deben ser adaptables y basadas en señales de la planta.
- Las listas de toxicidad ASPCA se actualizan; cita la ficha y la fecha.

Consulta `references/fuentes-oficiales.md` para el catálogo de fuentes y sus URLs.
Para fotos, mapas, ilustraciones y guías visuales oficiales, consulta `references/fuentes-graficas.md` (enlazado también desde `salida-visual`).
