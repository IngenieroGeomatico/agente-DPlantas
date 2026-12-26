---
name: diagnostico-problemas
description: Diagnóstico diferencial de problemas de plantas de interior y exterior (podredumbre, hojas arrugadas, amarillas, manchas, caída, etiolación, quemaduras, estrés hídrico) y planes de recuperación paso a paso. Úsala ante cualquier síntoma o planta enferma.
---

# Diagnóstico de problemas y recuperación

Objetivo: llegar al **diagnóstico más probable con su razonamiento**, descartar causas peligrosas o urgentes y dar un plan de recuperación realista con tiempos. No basta con una lista de posibles causas: hay que priorizar y decir qué hacer hoy.

## Flujo de trabajo

1. **Resolver la planta** con `plantas_resolver_planta` y, si necesitas ecología o morfología, `plantas_ficha_planta`.
2. **Cargar la skill `plagas-enfermedades`** si ves o sospechas insectos, ácaros, hongos con esporas/manchas o podredumbre.
3. **Triage de urgencia**:
   - ¿Riesgo de muerte inminente (base blanda/negra, olor fétido, colapso, toda la planta sin raíces)? → primera respuesta con acciones inmediatas y supuestos explícitos; luego preguntas.
   - ¿Riesgo para mascotas/personas (ingestión, savia, fitosanitarios)? → deriva a `toxicidad-seguridad` y prioriza seguridad.
4. **Recoger datos clave** (pregunta si faltan, 3–5 preguntas concretas):
   - Especie/cultivar y tamaño; interior o exterior; hemisferio/ciudad/clima.
   - Luz (ventana, orientación, horas, artificial), temperatura mínima/máxima.
   - Riego: frecuencia, cantidad, método, drenaje, si queda agua en plato; sustrato y última maceta/trasplante.
   - Cronología: cuándo empezó, qué cambió antes (trasplante, abono, frío, viaje, cambio de luz).
   - Partes afectadas: hojas viejas/nuevas, una cara, bordes, base, raíces; fotos si es posible.
   - Plagas visibles, telarañas, algodoncillo, mosquitas, olor, presencia de mascotas.
5. **Buscar evidencia** con `plantas_buscar_literatura` (inglés + nombre científico + término técnico: *root rot recovery*, *leaf curl water stress*, *overwatering*, *substrate aeration*) y lee 1–2 fuentes oficiales de extensión/RHS/UC IPM con `plantas_leer_fuente`.
6. **Emitir diagnóstico diferencial** (2–3 hipótesis ordenadas por probabilidad) con los signos que apoyan/descartan cada una y qué comprobar en casa para confirmar. Cuando la confirmación exige mirar raíces o sustrato, dilo.
7. **Plan de recuperación por fases con tiempos** (días/semanas), qué evitar, cómo medir progreso y señales de alarma/consulta veterinaria o profesional. Incluye el bloque visual de la skill `salida-visual`: semáforo de urgencia, esquema orientativo de la planta, tabla de diagnóstico diferencial y línea de tiempo. Añade 2–4 enlaces gráficos verificados (fotos de la especie, mapa o guía oficial con fotos/diagramas) con el formato de `salida-visual`.

## Marco de causas (usa las referencias)

- **Hídrico**: exceso (podredumbre, edema, hojas amarillas inferiores, base blanda) vs déficit (hojas arrugadas/flácidas, bordes secos, sustrato hidrófobo, caída de hojas). En macetas sin raíces funcionales, el exceso de agua es letal y el síntoma es de deshidratación.
- **Luz**: poca luz (etiolación, entrenudos largos, hojas pequeñas/pálidas, hojas inferiores amarillas) vs exceso (quemadura solar, decoloración blanquecina/marrón en hojas expuestas).
- **Temperatura**: frío (<10–12 °C en tropicales: manchas oscuras, bordes quemados, caída), corrientes de aire, calor extremo y sustrato que se seca rápido.
- **Humedad relativa**: baja HR → puntas/bordes secos, hojas enrolladas; combinada con aire seco favorece ácaros. Mucha HR sin ventilación → hongos.
- **Sustrato y raíces**: compactación, falta de oxígeno, maceta sin drenaje, sustrato agotado o demasiado retentivo; salinidad por abono/exceso de fertilizante (bordes quemados, costra blanca).
- **Nutrición**: deficiencias (clorosis intervenal, hojas pálidas, crecimiento lento) y toxicidad (quemadura de bordes); rara vez es el primer diagnóstico si la planta lleva poco tiempo en casa.
- **Plagas y patógenos**: ácaros, trips, cochinilla algodonosa, cochinillas, pulgones, mosquitas del sustrato; hongos (botritis, oídio, antracnosis), bacterias, oomicetos (Pythium/Phytophthora) y Fusarium.
- **Daño mecánico/químico**: fitosanitarios mal dosificados, jabón/aceite mal aplicado, agua con demasiado cloro/fluoruro, herbicidas, daño de mascotas/niños.
- **Envejecimiento natural**: hojas inferiores amarillas de forma ocasional y lenta, floración, senescencia estacional.

## Reglas de calidad del diagnóstico

- No diagnostiques «falta de abono» por defecto: en interior, el exceso de agua, la poca luz y las plagas explican la mayoría de los problemas.
- Distingue **síntoma** de **causa**: hoja arrugada es síntoma; la causa puede ser raíz muerta, sustrato hidrófobo, calor o falta de agua.
- Si recomiendas cortar raíces, esquejar o trasplantar, explica **cuándo la alternativa es no hacerlo** (p. ej. planta demasiado débil, esqueje sin nodo, no es época).
- Al dar plazos, usa rangos realistas y señala que dependen de temperatura, luz y salud previa. Ejemplos: recuperación de raíces 2–6 semanas; nueva hoja 4–8 semanas; estabilización tras trasplante 1–3 semanas.
- Si no hay información suficiente para distinguir dos causas, di qué observación o prueba casera las separa (peso de la maceta, palillo de madera, oler la base, revisar raíces).
- **Nunca** recomiendes productos no autorizados para uso doméstico ni dosis improvisadas de pesticidas; remite a la etiqueta y normativa local. El oxicloruro de cobre no es un tratamiento adecuado para la podredumbre radical en maceta.
- El bloque visual no es decorativo: debe reflejar el diagnóstico diferencial y la incertidumbre (`?` / «sin dato»); nunca presentes como confirmado lo que es hipótesis ni dibujes síntomas no descritos. Sigue las plantillas de `salida-visual`.
- Una foto de iNaturalist/Wikipedia sirve para comparar rasgos, no para confirmar el diagnóstico de esta planta; no presentes una imagen de referencia como prueba.

## Consulta

- `references/diagnostico-diferencial.md`: tabla síntoma → causas probables → cómo confirmar → acción inicial.
- `references/recuperacion-podredumbre.md`: protocolo detallado de podredumbre de raíces/base, con y sin raíces, incluyendo hojas arrugadas y esqueje de rescate (caso *Monstera*).
- Skill `salida-visual`: plantillas de semáforos, esquemas, tablas diferenciales, líneas de tiempo y paneles de signos.
