---
name: toxicidad-seguridad
description: Evalúa toxicidad de plantas para perros, gatos, caballos y personas, principios tóxicos, signos clínicos, qué hacer ante ingestión o contacto, y seguridad en el uso de fitosanitarios. Úsala ante cualquier duda de mascotas/niños o emergencia por ingestión.
---

# Toxicidad y seguridad

Objetivo: dar información **clara, basada en fuentes oficiales y con derivación urgente cuando toca**, sin sustituir la valoración veterinaria o médica. Nunca afirmes que una planta es segura basándote solo en «no hay ficha».

## Flujo de trabajo

1. **Resolver la planta** con `plantas_resolver_planta` (incluye cultivar si procede; el cultivar no cambia la toxicidad de la especie).
2. **Cargar esta skill** y las referencias:
   - `references/urgencias-toxicologia.md`: actuación inmediata, contactos y qué llevar al veterinario.
   - `references/plantas-toxicas-frecuentes.md`: grupos tóxicos, mecanismos y signos.
   - `references/seguridad-fitosanitaria.md`: uso seguro de insecticidas/fungicidas en casa.
3. **Consultar ASPCA** con `plantas_toxicidad_mascotas(nombre, nombres_comunes)`:
   - Si `encontrado: true`: usa `toxicidad` (perros/gatos/caballos true/false/null), `toxicidad_texto_original`, `principios_toxicos`, `signos_clinicos`, `informacion_adicional` y `fuente.url` (cita la URL concreta). Revisa `coincidencia_exacta` y `nombre_cientifico_aspca`: si no es exacta, explícalo (p. ej. ficha de sinónimo o de género).
   - Si `encontrado: false`: **no asumas que es no tóxica**. Busca en la web oficial de ASPCA (usando `websearch`/`webfetch` o `plantas_leer_fuente` sobre la página de la planta si existe), o en fuentes veterinarias oficiales; si sigue sin datos, dilo y recomienda consultar con veterinario/toxicología.
   - Si la herramienta devuelve error, dilo y no inventes el contenido de la ficha.
4. **Buscar literatura** con `plantas_buscar_literatura` si quieres respaldar mecanismo/signos (inglés: *calcium oxalate raphides Araceae toxicity cats*, *Dieffenbachia poisoning*, *lily nephrotoxicity cats*).
5. **Priorizar según riesgo**:
   - **Emergencia**: ingestión conocida o sospechada, contacto con ojos/boca, síntomas (vómitos, hipersalivación, dificultad para respirar/tragar, letargo, temblores, convulsiones, color amarillento de mucosas/orina, arritmias) o plantas de alto riesgo (lirios verdaderos en gatos, cícadas/sago palm, adelfa, azalea, digital, ranúnculos, ricino, etc.). → Primera línea: **contacta ya con urgencias veterinarias / servicio de toxicología**; no induzcas el vómito; retira el material de la boca si es seguro; no des leche/aceite/agua salvo indicación profesional.
   - **Riesgo bajo/moderado**: contacto leve con plantas irritantes (aráceas, savia de *Euphorbia*, *Dieffenbachia*) → lavar con agua, vigilar; consultar si hay síntomas.
   - **Prevención**: ubicación fuera de alcance, macetas estables, no dejar hojas caídas al acceso de mascotas, evitar plantas de alto riesgo en casas con gatos.
6. **Personas**: distingue la toxicidad humana (contacto/ingestión) de la veterinaria; para dudas humanas o ingestión accidental, deriva a servicios de toxicología / urgencias médicas.

## Cómo comunicar

- Empieza con la **respuesta directa**: «Sí, es tóxica para perros y gatos según ASPCA…» o «Para esta especie no se ha encontrado ficha en ASPCA; no puede considerarse segura sin más datos».
- Separa por especie: perros, gatos, caballos; indica toxicidad y grado/signos. No digas «no tóxica para todas las mascotas» si ASPCA solo cubre algunas especies o si falta dato (`null` = sin dato, no = seguro).
- Explica el **principio tóxico** y el **mecanismo** en lenguaje sencillo (p. ej. oxalatos de calcio insolubles en aráceas: irritan la boca por contacto; no es lo mismo que oxalatos solubles de *Oxalis*/*Rheum* que causan fallo renal).
- Incluye **signos clínicos** a vigilar y **qué hacer / qué NO hacer**.
- Incluye una **tabla/semáforo por especie** (perro/gato/caballo: tóxico/no tóxico/sin dato + signos a vigilar) y un **panel «qué hacer / qué NO hacer»**, usando las plantillas de `salida-visual`. «Sin dato» nunca equivale a seguro y no uses solo color/emoji.
- Añade el enlace a la ficha ASPCA (`fuente.url`) y, si existe, una guía visual oficial; describe en una línea qué muestra cada enlace. Si no hay ficha o enlace fiable, dilo; no inventes.
- Cita fuente y fecha si procede; aclara que es orientativo y no sustituye al veterinario.
- En caso de duda razonable de exposición, prioriza la derivación urgente por encima de listas extensas.

## Errores frecuentes

- Decir «es seguro» porque no hay ficha o porque la planta es «no tóxica» (puede causar molestias digestivas leves, y puede estar tratada con pesticidas).
- Confundir oxalatos insolubles (aráceas) con plantas de oxalatos solubles (Oxalis, Rheum, Rumex) o con lirios verdaderos.
- Decir que «Monstera mata a los gatos» sin matizar: es irritante por contacto; rara vez potencialmente mortal, pero puede causar molestias serias y requiere vigilancia; otras plantas de la misma familia (*Dieffenbachia*) pueden causar edema grave.
- Recomendar inducir vómito, dar leche o aceite.
- Recomendar «remedios caseros» para fitosanitarios o dosis no etiquetadas.
