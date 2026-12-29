---
name: salida-visual
description: Plantillas y criterios para añadir información gráfica clara y compatible con terminal/Markdown a las respuestas de Botánica (esquemas ASCII/Unicode de la planta, semáforos de urgencia, tablas de diagnóstico diferencial, líneas de tiempo, árboles de decisión, paneles de signos y calendarios) y enlaces verificados a fuentes gráficas (fotos, mapas, guías visuales). Úsala antes de redactar diagnósticos, planes de recuperación, esquejes, cuidados, fichas y toxicidad.
---

# Salida visual de las respuestas

Objetivo: que la persona **entienda el problema y el plan de un vistazo**, sin sustituir la explicación escrita, los pasos accionables, los tiempos ni las fuentes. La información gráfica se construye con texto y Markdown compatibles con la terminal de OpenCode: no requiere generar imágenes ni herramientas externas.

## Cuándo usarla

- **Sí, por defecto** en:
  - **Diagnóstico de problemas y plagas**: semáforo de urgencia + esquema de la planta + tabla de diagnóstico diferencial + línea de tiempo.
  - **Planes de recuperación y esquejes**: línea de tiempo + tabla comparativa (agua vs sustrato, etc.).
  - **Cuidados y fichas**: panel de condiciones + calendario estacional.
  - **Toxicidad**: tabla/semáforo por especie + panel de signos «qué hacer / qué NO hacer».
  - **Enlaces gráficos**: en todas las respuestas de identificación, diagnóstico, plagas, cuidados, esquejes, fichas y toxicidad, añade 2–4 enlaces verificados a fotos, mapas o guías visuales, además del bloque de texto.
- **No** en preguntas conceptuales breves («¿qué es la perlita?»), ni para retrasar las acciones inmediatas de una emergencia (primero los pasos urgentes; el bloque visual va después y puede ser breve).
- Si faltan datos, dibuja con `?` y formula las preguntas concretas; no rellenes huecos inventando.

## Reglas de oro

1. **Símbolo + texto siempre**. No dependas solo del color o del emoji: escribe «🔴 Urgente: actuar hoy», añade leyendas (`✖ afectado`, `? sin dato`, `✔ sano`) y palabras («alta / media / baja»). Así se entiende en cualquier terminal y con daltonismo.
2. **Terminal-safe**. Usa bloques de código `text` para dibujos y tablas Markdown para datos; ancho de línea ≤ 72 caracteres. Evita Mermaid, HTML, SVG e imágenes embebidas salvo que la persona lo pida y su cliente pueda renderizarlo. Si pide una infografía o imagen descargable, ofrece el diagrama de texto como base y aclara que este agente no genera archivos de imagen.
3. **Incertidumbre visible**. Marca con `?` o «sin dato» lo que no consta; titula «Esquema orientativo (hipótesis)» si se basa en una descripción y no en una foto; separa lo observado de lo que hay que comprobar.
4. **Fidelidad**. Dibuja solo síntomas, partes y datos que la persona describió o que se deben revisar. No inventes hojas, raíces, cifras ni estados.
5. **Sin saturar**. Máximo 2–3 recursos visuales por respuesta (p. ej. semáforo + esquema + tabla). El bloque visual acompaña a la respuesta directa y al plan numerado; no los reemplaza.
6. **Español claro**. Leyendas explícitas, nombres científicos en cursiva, sin abreviaturas sin explicar.

## Enlaces a fuentes gráficas (complemento)

El bloque visual de texto se complementa con **2–4 enlaces clicables a fuentes gráficas verificadas**, al final o en una sección breve «Para verlo en imágenes» / «Fuentes gráficas». Los enlaces no sustituyen a las fuentes escritas ni a la valoración del caso.

- **Prioriza enlaces ya devueltos por las herramientas**:
  - `plantas_resolver_planta` y `plantas_ficha_planta` → `enlaces.inaturalist` (fotos y observaciones), `enlaces.gbif` (mapa de observaciones), `enlaces.powo` (distribución nativa), `enlaces.wikipedia_es` / `enlaces.wikipedia_en` (imágenes de referencia), `enlaces.plantnet_identify` (fotos con autor/licencia de Pl@ntNet), `enlaces.plantuse` (Pl@ntUse: usos, nombres populares y cultivares) y `enlaces.plantnet_geo` (visor de GeoPl@ntNet); `plantnet.imagenes` trae URLs por órgano con licencia y `candidatos_alternativos[].url` enlaza iNaturalist de candidatos para comparar fotos. Las referencias Pl@ntNet (Identify/PlantUse/GeoPl@ntNet) forman parte de los 2–4 enlaces cuando estén disponibles; incluye siempre al menos Identify y, si existe, PlantUse.
  - `plantas_plantnet_geo` → `plantnet.url_identify`, `plantnet.url_plantuse` y `plantnet.imagenes` (fotos con licencia), `enlace_identify`/`enlace_plantuse`/`enlace_geo` (referencias Pl@ntNet), `geoplantnet.enlace_mapa` (modelo de distribución del área, opcionalmente centrado en coordenadas) y `geoplantnet.ocurrencias_cercanas.resultados[].url` (registros concretos con fuente y distancia). Los modelos de GeoPl@ntNet cubren sobre todo flora europea y no equivalen a rango nativo ni a idoneidad de cultivo; si no hay modelo para la especie, dilo y enlaza el explorador (`enlace_geo`) o GBIF/iNaturalist para las ocurrencias.
  - `plantas_toxicidad_mascotas` → `fuente.url` (ficha ASPCA, con foto y signos).
  - Literatura de acceso abierto → URL/DOI o PMC del artículo (figuras y tablas; indica que son figuras del estudio).
  - Guías oficiales de extensión universitaria, RHS, UC IPM, USDA/ASPCA → la página comprobada con `websearch`, `webfetch` o `plantas_leer_fuente` que tenga fotos, diagramas o tablas de diagnóstico.
- **Catálogo de fuentes**: consulta `../evidencia-cientifica/references/fuentes-graficas.md` para elegir fuentes oficiales con fotos, mapas o ilustraciones (POWO, GBIF, iNaturalist, Pl@ntNet Identify/PlantUse/GeoPl@ntNet, floras regionales, jardines botánicos, extensión, RHS, UC IPM, EPPO, Bugwood, APS, ASPCA, HTA…) y sus límites.
- **Nunca inventes URLs ni las construyas a mano**: usa solo URLs devueltas por las herramientas o abiertas y comprobadas. Si no hay enlace fiable, escribe «sin enlace gráfico verificado» o prescinde.
- **Formato**: `[texto descriptivo](URL)` con una línea que explique qué se ve; evita la URL pelada como único texto, «haz clic aquí» o solo iconos. No incrustes imágenes remotas ni HTML `<img>`, salvo petición expresa y cliente compatible.
- **Contexto**: las fotos de iNaturalist/GBIF/Wikipedia/Pl@ntNet son de la especie en general, no necesariamente del cultivar (`'Confetti'`, `'Thai Constellation'`); los mapas muestran observaciones, modelos de distribución o rango nativo, no cuidados. Dilo en una línea.
- **Jerarquía**: fotos y mapas ciudadanos sirven para identificar y contextualizar, no como prueba de diagnóstico ni autoridad de manejo; para diagnóstico o tratamiento, prioriza figuras de artículos revisados por pares y guías oficiales de extensión/RHS/UC IPM.
- **Máximo 2–4 enlaces por respuesta**: elige los más útiles (fotos de la especie + mapa + una guía oficial con fotos/diagramas).

## Plantillas

### 1. Semáforo de urgencia

Elige un nivel y justifícalo en una línea; incluye siempre el plazo.

```text
🚦 URGENCIA: 🔴 URGENTE — actuar hoy (riesgo de perder la planta o de intoxicación)
             🟠 ATENCIÓN — actuar en 24–72 h y vigilar de cerca
             🟢 RUTINARIO — prevención o ajuste menor esta semana
```

O en tabla:

| Nivel | Significado | Plazo |
| --- | --- | --- |
| 🔴 Urgente | Base blanda/negra u olor fétido, colapso, ingestión sospechada, toda la planta sin raíces | Hoy |
| 🟠 Atención | Hojas arrugadas/amarillas claras, plagas visibles, manchas en expansión | 24–72 h |
| 🟢 Rutinario | Ajuste de riego/luz, prevención, planta estable con signos leves | Esta semana |

Adáptalo al caso real sin copiar literalmente.

### 2. Esquema de la planta (ASCII/Unicode)

Título: `**Esquema orientativo** (según tu descripción)`. Marca las zonas con números y añade una leyenda. Si no hay foto, no sitúes síntomas concretos: usa `?` en lo que hay que revisar.

```text
              hojas nuevas [1]
                 \  |  /
             .---. \|/ .---.
            (  ?  )--+--(  ?  )   [2] hojas viejas
             '---'  /|\  '---'
               .---' | '---.
              (  ?   |   ?  )
               '---. | .---'
                    \|/
              [3] TALLO / BASE
                 ¿blanda? ¿oscura? ¿olor?
              .-----------.
              |  SUSTRATO |      [4] humedad: ?
              '-----------'
               /    |    \
              /     |     \       [5] raíces: ?
```

```text
LEYENDA:  ✖ síntoma visible   ? revisar / sin dato   ✔ sano
[1] hojas nuevas: —         [2] hojas viejas: ✖ amarillas
[3] base: ?                 [4] humedad: ? (palillo/dedo)
[5] raíces: ? (revisar si hay podredumbre)
```

Para hojas, si ayuda, usa una vista haz/envés:

```text
      HAZ (arriba)             ENVÉS (abajo)
       .------.                 .------.
      (  ✖✖✖  )                ( · · ·  )
       '------'                 '------'
   punteado amarillo        telaraña fina / puntos negros
```

Reglas: máximo ~70 caracteres por línea; si el esquema no aporta, usa solo la tabla. No dibujes una planta con flores/hojas si es una suculenta o un helecho: adapta la silueta al hábito descrito.

### 3. Tabla de diagnóstico diferencial

| # | Hipótesis | Probabilidad | Signos a favor | Signos en contra | Cómo confirmar |
| --- | --- | --- | --- | --- | --- |
| 1 | Podredumbre radicular | ●●● Alta | Base blanda, olor, sustrato húmedo persistente | Raíces blancas al trasplantar | Revisar raíces y olor |
| 2 | Falta de agua | ●●○ Media | Maceta ligera, sustrato seco/hidrófobo | Sustrato húmedo | Peso de maceta / palillo |
| 3 | Plagas chupadoras | ●○○ Baja | Punteado, telarañas | Sin signos en envés | Lupa en envés |

Usa **Alta / Media / Baja** (o ●●●/●●○/●○○) como lenguaje cualitativo; no inventes porcentajes. Ordena de más a menos probable y di qué observación casera separa las hipótesis.

### 4. Línea de tiempo del plan

```text
HOY           DÍAS 1–3          SEMANAS 1–2        SEMANAS 3–6
|-------------|-----------------|------------------|-------------->
[1] acción    [2] revisión      [3] cuidado        [4] señal de
    inmediata     de raíces         estable             recuperación
```

Reglas: usa rangos realistas (dependen de luz, temperatura y salud previa); no prometas fechas exactas; marca cada hito con la acción concreta del plan numerado.

### 5. Árbol de decisión (cuando ayuda a elegir)

```text
¿Base blanda u olor fétido?
├── SÍ → 🔴 Revisar raíces hoy; cortar hasta tejido sano
└── NO → ¿Sustrato seco y maceta ligera?
    ├── SÍ → 🟠 Rehidratar por inmersión y ajustar riego
    └── NO → ¿Hojas nuevas deformes o punteado en envés?
        ├── SÍ → Revisar ácaros/trips en envés
        └── NO → Revisar luz y humedad; vigilar 7 días
```

Usa como máximo un árbol por respuesta y solo si la decisión es realmente binaria; no sustituyas con él la explicación.

### 6. Panel de condiciones (cuidados / ficha)

```text
☀️  LUZ         Luz indirecta brillante; ventana este/sur con cortina
💧  RIEGO       Dejar secar 2–5 cm; regar a fondo; vaciar el plato
🪴  SUSTRATO    Aireado y drenante (corteza + perlita + fibra)
🌡️  TEMPERATURA 20–27 °C; evitar <15 °C
💨  HUMEDAD     50–70 %; ventilar si la HR es alta
```

Cada icono lleva su palabra y el dato adaptado a la especie; si un dato es orientativo o depende de la estación, indícalo. No uses solo iconos.

### 7. Calendario estacional

Explicita hemisferio, clima e interior/exterior. Ejemplo orientativo (no copiar sin adaptar a la especie):

```text
Hemisferio norte · interior con luz estable
          E  F  M  A  M  J  J  A  S  O  N  D
Crecim.   ░  ░  ▓  ▓  ▓  ▓  ▓  ▓  ▓  ▓  ░  ░
Riego     ░  ░  ▓  ▓  ▓  ▓  ▓  ▓  ▓  ▓  ░  ░
Abono     ░  ░  ▓  ▓  ▓  ▓  ░  ░  ▓  ▓  ░  ░
          ░ = mínimo/pausa   ▓ = activo
```

### 8. Panel de signos: mejora vs alarma

```text
✅ SEÑALES DE MEJORA          ⚠️ SEÑALES DE ALARMA
• Hoja nueva firme            • Base blanda/oscura u olor
• Raíz nueva blanca           • Manchas que avanzan rápido
• Peso estable de maceta      • Caída masiva de hojas
```

Incluye plazos para volver a valorar («si en 5–7 días no hay mejora…») y deriva a veterinario/profesional cuando corresponda.

### 9. Tabla por especie (toxicidad)

| Especie | Toxicidad | Signos a vigilar |
| --- | --- | --- |
| Perro | ⚠️ Tóxico (ASPCA) | Vómitos, babeo, irritación oral |
| Gato | ⚠️ Tóxico (ASPCA) | ... |
| Caballo | Sin dato | No asumir seguro |

«Sin dato» **no** significa seguro: escríbelo con palabras. Cita la ficha ASPCA y la fecha de consulta. Si hay exposición, la primera línea es contactar con urgencias veterinarias/toxicología; no induzcas el vómito.

### 10. Tabla comparativa (esquejes / métodos)

| Criterio | Agua | Sustrato mineral |
| --- | --- | --- |
| Velocidad relativa | ... | ... |
| Riesgo de podredumbre | ... | ... |
| Facilidad de trasplante | ... | ... |
| Cuándo elegirlo | ... | ... |

### 11. Candidatos de identificación

| Candidato | Nombre común | Rasgo distintivo | Confianza |
| --- | --- | --- | --- |
| *Philodendron hederaceum* | ... | ... | Media |
| *Epipremnum aureum* | ... | ... | Baja |

Solo con candidatos reales devueltos por `plantas_resolver_planta`; pide foto/descripción si no hay resolución suficiente.

### 12. Bloque de fuentes gráficas

Escribe en la respuesta algo como:

```markdown
**📷 Para ver fotos y mapas** (referencia de especie; el cultivar puede variar)
- [Fotos de Monstera deliciosa en Pl@ntNet Identify](https://identify.plantnet.org/es/k-world-flora/species/Monstera%20deliciosa%20Liebm./data) — galería por órganos con autor y licencia (de la especie, no del cultivar).
- [Pl@ntUse: Monstera deliciosa](https://plantuse.plantnet.org/en/Monstera_deliciosa) — usos, nombres populares y cultivares.
- [Mapa de observaciones en GBIF](https://www.gbif.org/species/2868241) — registros de distribución.
- [Rango nativo en POWO](https://powo.science.kew.org/taxon/urn:lsid:ipni.org:names:87478-1) — distribución nativa.

**📚 Guía visual oficial** (si existe y está verificada)
- [Título de la guía](URL) — fotos/diagramas de diagnóstico.
```

Estos enlaces son ejemplos de referencias devueltas por `plantas_ficha_planta`/`plantas_resolver_planta` para *Monstera deliciosa*; no los reutilices para otras especies ni construyas URLs a mano.

## Ejemplo compacto (diagnóstico)

```text
🔴 URGENTE — base blanda y hojas arrugadas: revisar raíces hoy.

Esquema orientativo (según tu descripción)
              hojas nuevas: ? [1]
                 \  |  /
             .---. \|/ .---.
            ( ✖✖ )--+--( ✖✖ )   [2] viejas: arrugadas
             '---'  /|\  '---'
                    \|/
              [3] base: ¿blanda? ¿olor?
              .-----------.
              | SUSTRATO  |      [4] húmedo: ?
              '-----------'
               /    |    \
              /     |     \       [5] raíces: ?? podredumbre
LEYENDA: ✖ síntoma visible   ? revisar / sin dato
```

| # | Hipótesis | Probabilidad | Cómo confirmar |
| --- | --- | --- | --- |
| 1 | Podredumbre radicular | Alta | Base blanda/olor + raíces oscuras al trasplantar |
| 2 | Estrés hídrico por raíz dañada | Media | La maceta pesa pero las hojas siguen arrugadas |

```text
HOY           DÍAS 1–3           SEMANAS 1–2         SEMANAS 3–6
|-------------|------------------|-------------------|------------->
Revisar y     Reposo en luz      Vigilar base y      Nueva hoja
cortar        indirecta          humedad             = recuperación
```

Después de este bloque van el plan numerado, qué evitar, señales de alarma y fuentes.

## Checklist final antes de enviar

- [ ] ¿La respuesta directa aparece antes del bloque visual?
- [ ] ¿El semáforo incluye palabras y plazo, no solo emoji?
- [ ] ¿Cada símbolo tiene leyenda y el dibujo cabe en ≤ 72 columnas?
- [ ] ¿El esquema marca `?` para lo que falta y no inventa síntomas?
- [ ] ¿La probabilidad es cualitativa (alta/media/baja), sin porcentajes inventados?
- [ ] ¿La línea de tiempo se corresponde con los pasos y rangos realistas?
- [ ] ¿Se usan como máximo 2–3 recursos y se evita el relleno?
- [ ] ¿Las tablas/diagramas no contradicen las fuentes ni sustituyen las citas?
- [ ] ¿Se añadieron 2–4 enlaces gráficos verificados (fotos, mapas o guía visual) con texto descriptivo?
- [ ] ¿Los enlaces proceden de las herramientas o se comprobaron, sin URLs inventadas, y se advirtió de que las fotos son de la especie y no necesariamente del cultivar?
