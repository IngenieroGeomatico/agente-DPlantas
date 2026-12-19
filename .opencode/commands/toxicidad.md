---
description: Evalúa toxicidad de una planta para mascotas y personas
agent: botanica
---

Evalúa la toxicidad de esta planta y qué precauciones tomar: $ARGUMENTS

Antes de responder:
1. Carga la skill `toxicidad-seguridad`.
2. Resuelve la planta con `plantas_resolver_planta`.
3. Llama a `plantas_toxicidad_mascotas` y cita la ficha de ASPCA obtenida.
4. Si ASPCA no tiene ficha, no asumas que es segura: búscalo en web/ASPCA y explícalo.
5. Si hay riesgo de ingestión, prioriza la recomendación de contactar con veterinario/servicio de toxicología.

Incluye: toxicidad por especie (perros, gatos, caballos si hay datos), principios tóxicos, signos clínicos, qué hacer y qué no hacer ante ingestión, precauciones para personas y fuentes.
