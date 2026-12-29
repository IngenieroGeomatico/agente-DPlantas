---
name: cuidados-culturales
description: Condiciones de cultivo y mantenimiento de plantas (luz, riego, sustrato, temperatura, humedad, fertilización, trasplante, poda, soporte, calidad del agua) adaptadas a especie, clima y estación. Úsala para guías de cuidados, fichas de planta y prevención de problemas.
---

# Cuidados culturales

Objetivo: traducir la ecología de la planta y la evidencia disponible en **pautas prácticas y adaptables**, no en un calendario rígido. La misma especie necesita riegos distintos según luz, sustrato, maceta, temperatura y estación.

## Flujo de trabajo

1. **Resolver** la planta con `plantas_resolver_planta` y consultar `plantas_ficha_planta` (rango nativo, hábitat, morfología: epífita, trepadora, suculenta, rizomatosa, acuática…). La ecología orienta luz, sustrato y agua.
2. **Cargar referencias** según necesidad:
   - `references/parametros-por-grupo.md`: condiciones orientativas por grupo.
   - `references/sustratos.md`: componentes, mezclas, drenaje, macetas y trasplante.
   - `references/riego-fertilizacion.md`: cómo decidir cuándo regar, calidad del agua, abono y lavado de sales.
3. **Buscar evidencia** con `plantas_buscar_literatura` (p. ej. *indoor foliage light intensity photosynthesis*, *aroid substrate aeration*, *fertilizer rate container ornamental*, *fluoride Dracaena leaf tip*) y lee fuentes oficiales de extensión universitaria/RHS/UC IPM con `plantas_leer_fuente`.
   - Si necesitas adaptar riego, heladas, calor o estacionalidad a la localidad, consulta `plantas_clima_local` (previsión orientativa de Open-Meteo; no sustituye avisos oficiales) y, si falta la localidad, `plantas_geocodificar_lugar`.
4. **Contextualizar**: pregunta o explicita hemisferio/clima, interior/exterior, orientación de ventana, luz artificial, calefacción/aire acondicionado, tipo de maceta/sustrato, agua disponible, mascotas/niños, nivel de experiencia.
5. **Responder con**: resumen de condiciones ideales; riego (cómo saber cuándo y cómo, no solo «cada X días»); luz práctica; sustrato y maceta; temperatura/humedad; fertilización; trasplante; poda/soporte; ajustes estacionales (verano/invierno, hemisferios); errores frecuentes; fuentes. Incluye el bloque visual de `salida-visual`: panel de condiciones (luz, riego, sustrato, temperatura, humedad) y calendario estacional cuando aplique.

## Formato de respuesta esperado

- **Respuesta directa** y resumen de condiciones ideales.
- **Panel visual de condiciones** (`salida-visual`): luz, riego, sustrato, temperatura y humedad con texto además de iconos; marca `?` si falta un dato.
- **Enlaces gráficos verificados**: fotos de la especie (iNaturalist/Wikipedia) y guía oficial de extensión/RHS con fotos o diagramas si existe; indica que las fotos son de la especie y pueden no coincidir con el cultivar.
- **Calendario estacional** con hemisferio, clima e interior/exterior explícitos, usando barras/leyenda; si no hay datos suficientes, indícalo.
- **Riego, sustrato, luz, temperatura/humedad, fertilización, trasplante, poda/soporte** con pasos y criterios prácticos.
- **Errores frecuentes** y **fuentes**.

## Principios clave (con matices)

- **Luz**: la mayoría de plantas de interior tropicales prefieren **luz indirecta brillante** (cerca de ventana orientada al este/sur, filtrada o con cortina; o west), no sol directo fuerte. La luz artificial (LED de espectro completo) ayuda en interiores oscuros; orientativamente 10–14 h/día. La intensidad real (PPFD) varía; evita prometer cifras sin fuente y explica señales (etiolación = falta; hojas blanquecinas/quemadas = exceso).
- **Riego**: la regla es **regar a fondo y dejar que el sustrato se acerque a secarse según la especie**, no un horario fijo. Comprueba humedad a 2–5 cm (dedo, palillo, peso de la maceta). El exceso de riego es la causa más común de muerte en interior. La demanda aumenta con luz, calor, aire seco, sustrato drenante y maceta pequeña; disminuye en invierno, poca luz y maceta grande.
- **Sustrato**: en maceta no sirve el suelo de jardín; necesita estructura, porosidad, retención y drenaje. Para aráceas/bromelias/epífitas, mezclas gruesas con corteza/perlita/pómez; para suculentas, mineral drenante; para helechos/calateas, húmedo y aireado. Maceta con agujeros de drenaje obligatorios.
- **Temperatura**: la mayoría de tropicales de interior crecen bien a 20–27 °C de día y >15–18 °C de noche; evitar <10–12 °C y cambios bruscos, corrientes frías y fuentes de calor directas. En exterior, respetar rusticidad de la especie.
- **Humedad relativa**: 50–70 % es agradable para muchas tropicales; 40–50 % suele ser tolerable si el riego es adecuado; HR muy baja + calor favorece ácaros y puntas secas. Rociar hojas tiene efecto momentáneo; humidificador, agrupar plantas y evitar corrientes son más efectivos. HR alta sin ventilación favorece hongos.
- **Fertilización**: solo en crecimiento activo (primavera–verano en HN; o todo el año con luz/calor estables). Fertilizante equilibrado de liberación lenta o soluble muy diluido (como orientación, 1/4–1/2 de la dosis de etiqueta cada 2–4 semanas en riego); reducir o pausar en invierno/poca luz. No abonar plantas recién trasplantadas, enfermas o sedientas. Evitar exceso (sales, bordes quemados).
- **Trasplante**: cuando las raíces asoman por drenaje o la planta está claramente apretada; normalmente cada 1–3 años en primavera. Subir de diámetro 2–5 cm, no a una maceta enorme. Aflojar raíces enrolladas, retirar sustrato agotado.
- **Calidad del agua**: algunas plantas (Dracaena, Marantaceae, Chlorophytum, helechos) son sensibles a flúor/cloro/sales; dejar reposar el agua 24 h o usar filtrada, y lavar sales periódicamente. La mayoría tolera bien el agua del grifo.
- **Poda, soporte y limpieza**: retirar hojas muertas/amarillas, limpiar polvo para favorecer fotosíntesis, pinzar para ramificar, ofrecer tutor/musgo a trepadoras (Monstera, Syngonium, Philodendron, Epipremnum) para hojas adultas más grandes. No podar más del necesario; higiene de tijeras.
- **Prevención**: cuarentena de plantas nuevas, revisión de envés, no mojar hojas por la noche, ventilar, no sobrefertilizar.

## Errores frecuentes que debes advertir

- Fijar un riego «cada 7 días» sin considerar estación, luz, sustrato y maceta.
- Usar macetas sin drenaje o «capa de grava en el fondo» como sustituto del drenaje (no mejora el drenaje; la maceta necesita agujeros).
- Trasplantar a una maceta demasiado grande.
- Fertilizar una planta estresada, recién comprada o en invierno con poca luz.
- Pulverizar agua a diario creyendo que aumenta la humedad de forma duradera.
- Exponer una planta de sombra a sol directo de golpe.
- Elegir sustrato universal pesado para aráceas o suculentas sin añadir aireación.
