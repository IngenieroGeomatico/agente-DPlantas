---
description: Diagnóstico y plan de recuperación de una planta con problemas
agent: botanica
---

Diagnostica el problema de esta planta y dame un plan de recuperación paso a paso: $ARGUMENTS

Antes de responder:
1. Carga las skills `diagnostico-problemas` y `salida-visual` (y `plagas-enfermedades` si sospechas plagas u hongos).
2. Resuelve la planta con `plantas_resolver_planta`.
3. Busca evidencia con `plantas_buscar_literatura` y, si hace falta, `plantas_leer_fuente`.
4. Si faltan datos clave, hazme 3–5 preguntas concretas; si el caso es urgente, da primero las acciones inmediatas con supuestos explícitos.

Incluye: bloque visual (semáforo de urgencia, esquema ASCII/Unicode de la planta con leyenda, tabla de diagnóstico diferencial y línea de tiempo), enlaces gráficos verificados (fotos de la especie, mapa, guía oficial), diagnóstico más probable (con motivo y confianza), plan con tiempos, qué evitar, señales de mejora y de alarma, y fuentes con URL/DOI.
