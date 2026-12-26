---
name: plagas-enfermedades
description: Identificación y manejo integrado (IPM) de plagas y enfermedades en plantas (ácaros, trips, cochinilla algodonosa, cochinillas, pulgones, orugas, mosquita del sustrato, hongos, bacterias, podredumbre). Incluye tratamientos culturales, biológicos y químicos con seguridad y normativa.
---

# Plagas y enfermedades

Objetivo: confirmar el agente causante, aplicar **manejo integrado de plagas (IPM)**: prevenir → vigilar → tratar lo justo con el método menos disruptivo → reevaluar. No recetes pesticidas a ciegas ni mezclas caseras peligrosas.

## Flujo de trabajo

1. **Resolver la planta** (`plantas_resolver_planta`) y consultar `plantas_ficha_planta` si ayuda a conocer su sensibilidad.
2. **Diagnosticar el agente** con los signos de la persona/foto: revisa envés, nuevos brotes, base, sustrato. Pregunta dónde apareció, desde cuándo, si hay otras plantas afectadas, si está en exterior o interior, mascotas/niños.
3. **Cargar la referencia** `references/plagas-tratamientos.md` para el agente concreto.
4. **Buscar evidencia** con `plantas_buscar_literatura` (inglés: *Tetranychus urticae control ornamental*, *fungus gnats biological control*, *thrips management greenhouse*, *root rot Pythium*) y fuentes oficiales de extensión/UC IPM/RHS con `plantas_leer_fuente`.
5. **Proponer plan IPM por niveles**:
   - **Aislamiento y saneamiento**: cuarentena, retirar hojas muy afectadas, lavar/limpiar hojas, limpiar platos y herramientas, ventilar.
   - **Cultural**: reducir humedad del sustrato (sciaridae), aumentar HR y lavar follaje (ácaros), mejorar luz/aire, fertilización equilibrada (evitar exceso de N que atrae pulgones), evitar hojas mojadas (hongos).
   - **Biológico**: trampas cromáticas, nematodos entomopatógenos, ácaros depredadores, *Bacillus thuringiensis israelensis* (Bti) para larvas de sciaridae, *Bacillus thuringiensis kurstaki* (Btk) para orugas de lepidópteros, insectos beneficiosos en exterior/jardín.
   - **Químico/biorracional**: jabón potásico, aceite hortícola/neem, azufre, cobre (solo usos autorizados), etc., con etiqueta, dosis, cobertura del envés, intervalos y rotación de modos de acción. Preferir productos registrados para uso doméstico/ornamental en el país de la persona.
   - **Seguimiento**: repetir según ciclo de vida (p. ej. cada 5–7 días durante 3–4 aplicaciones para interrumpir generaciones), revisar nuevas hojas, no declarar victoria con una sola aplicación.
6. **Salida visual**: usa `salida-visual` para incluir un mapa de inspección (haz/envés/tallo/sustrato), el semáforo de urgencia y una tabla del plan IPM por niveles (cultural → biológico → químico autorizado) con repeticiones/intervalos.
7. **Seguridad**: guantes, mascarilla si hay nebulización, ventilar, no aplicar en floración/abejas en exterior, mantener mascotas y niños fuera hasta secar, no mezclar productos (puede haber incompatibilidades), no aplicar aceite/jabón a pleno sol o plantas sedientas. No reutilizar envases de uso agrícola profesional. Respetar plazo de reentrada y normativa local.

## Diagnóstico rápido de agentes frecuentes

| Agente | Signos | Notas |
| --- | --- | --- |
| **Ácaros (araña roja, *Tetranychus urticae*)** | Punteado fino amarillo-blanquecino en haz, envés con telarañas finas, hojas bronceadas, caída; favorecido por aire seco y calor | Arañas diminutas (no insectos): muchos acaricidas no los controlan; jabón/aceite cada 5–7 días; humedad y lavado de hojas |
| **Trips (*Frankliniella occidentalis*, *Thrips tabaci*)** | Rayas plateadas, puntos negros (excrementos), hojas nuevas deformes, flores manchadas | Móviles y escurridizos; trampas azules; jabón/aceite/spinosad si autorizado; depredadores; repetir |
| **Cochinilla algodonosa (*Planococcus citri*)** | Masas blancas algodonosas en axilas, envés y nervios; melaza y negrilla | Retirar con bastoncillo y alcohol 70 % (probar en hoja), jabón potásico/aceite; sistémico si autorizado y no hay mascotas/abejas |
| **Cochinillas (escudo blando/duro)** | Escamas marrones/beige inmóviles en tallo/hojas; melaza/negrilla | Raspar con cuidado, aceite hortícola; repetir; revisar tallos |
| **Pulgones** | Colonias verdes/negras/amarillas en brotes tiernos; melaza; hormigas | Lavado con agua, jabón potásico; en exterior, enemigos naturales |
| **Orugas (larvas de Lepidoptera: polillas/mariposas)** | Hojas mordidas desde borde o agujeros circulares desde el centro/envés; excrementos oscuros (frass) en hojas/tallos; orugas visibles (a menudo verdes, camufladas, más activas al anochecer); brotes y flores dañados | Retiro manual nocturno, inspección de envés/huevos, malla antiinsectos, evitar exceso de N; Btk (*B. thuringiensis* kurstaki) sobre larvas jóvenes que ingieran la hoja; spinosad solo si autorizado y sin exposición a abejas |
| **Mosquita del sustrato (Sciaridae)** | Adultos negros pequeños que corren por la maceta; larvas transparentes en sustrato húmedo; plántulas débiles | Secar los 2–3 cm superiores entre riegos, sustrato aireado, trampas amarillas, Bti/nematodos; evitar sustratos muy retentivos |
| **Cochinilla radical** | Masas blancas en raíces, crecimiento lento, marchitez | Trasplantar limpiando raíces, retirar sustrato, maceta limpia, revisar riego |
| **Oídio** | Polvo blanco harinoso en hojas | Ventilación, retirar hojas muy afectadas, azufre/bicarbonato solo según etiqueta y compatibilidad; evitar mojar hojas |
| **Botritis/mildiu/gris** | Manchas marrones con esporas grises, tejido blando | Aislar, cortar, reducir humedad foliar, ventilación; fungicida autorizado si necesario |
| **Manchas foliares bacterianas/fúngicas** | Manchas con halo, bordes acuosos, puntitos negros | Retirar hojas, no mojar hojas, desinfectar herramientas; cobre autorizado puede ayudar en algunos hongos/bacterias pero no en todos |
| **Podredumbre de raíz/base** | Base blanda, olor, raíces negras/marrones huecas | Ver skill `diagnostico-problemas` y `recuperacion-podredumbre.md`; no es un problema de «plaguicida» |

## Notas sobre productos (ver referencia para detalle)

- **Jabón potásico** y **aceite hortícola/neem**: contacto, eficaces contra muchos insectos y ácaros de cuerpo blando; requieren cobertura y repetición; pueden quemar hojas sensibles (helechos, flores, hojas jóvenes) o en sol/calor; no aplicar a plantas sedientas.
- **Tierra de diatomeas**: insecticida mecánico de contacto; solo eficaz seca; poco práctica en interior con humedad; precauciones respiratorias.
- **Bti** (*Bacillus thuringiensis israelensis*): específico para larvas de dípteros (mosquita del sustrato); no daña abejas ni ácaros; aplicar regularmente mientras haya adultos.
- **Btk** (*Bacillus thuringiensis kurstaki*): específico para orugas de lepidópteros; debe ser ingerido (cobertura del haz y envés), actúa mejor en larvas jóvenes, se degrada con UV/lluvia; repetir según eclosión. No confundir con Bti.
- **Peróxido de hidrógeno 3 % diluido** en riego: práctica hortícola con evidencia limitada; puede dañar raíces finas y no sustituye el control cultural/Bti.
- **Alcohol isopropílico 70 %**: contacto puntual sobre cochinilla algodonosa/cochinillas; evaporación rápida; probar en hoja sensible; inflamable.
- **Spinosad, abamectina, imidacloprid, etc.**: productos con registro y etiqueta; no dar dosis caseras; imidacloprid es altamente tóxico para abejas y potencialmente para mascotas; uso solo donde esté autorizado.
- **Oxicloruro de cobre**: fungicida/bactericida de contacto para algunos usos agrícolas; **no** es tratamiento de podredumbre radical en maceta, mancha/materiales, puede ser fitotóxico en plantas sensibles y no está indicado en interior doméstico.

## Errores frecuentes

- Aplicar jabón/aceite a pleno sol, con calor o sobre planta deshidratada → quemaduras foliares.
- Repetir una sola aplicación que mata adultos pero no huevos/larvas.
- Mezclar productos sin comprobar compatibilidad.
- Diagnosticar cualquier mancha foliar como «hongo» y pulverizar sin retirar hojas/mejorar ventilación.
- Tratar podredumbre avanzada con pulverizaciones foliares.
- Usar insecticida de uso agrícola profesional en casa, o productos no autorizados en el país.
- Olvidar aislar la planta y propagar la plaga a la colección.

## Salida visual esperada

- **Mapa de inspección** ASCII/Unicode indicando dónde mirar (haz, envés, brotes nuevos, tallo, sustrato) y con `?` lo que no se ha podido comprobar.
- **Tabla de agente probable → signos clave → tratamiento escalonado** (cultural, biológico, químico solo si está autorizado) con intervalos de repetición.
- **Semáforo de urgencia** con palabras y plazo, y **panel de mejora/alarma** con cuándo reevaluar.
- **Enlaces gráficos**: 2–4 enlaces verificados (fotos de la especie/plaga en iNaturalist, ficha UC IPM o guía de extensión con fotos) usando las URLs devueltas o comprobadas; no inventes enlaces ni uses imágenes sueltas sin origen.
- Sigue las plantillas de `salida-visual`; no uses solo color/emoji y no inventes dosis, productos ni plazos sin fuente.
