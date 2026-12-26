---
name: reproduccion-esquejes
description: Planes de reproducción de plantas (esquejes de tallo, hoja, raíz, división, acodos, semillas), mejor época según clima/hemisferio, agua vs sustrato mineral, enraizamiento y trasplante. Úsala para cualquier pregunta de esquejar, propagar o multiplicar plantas.
---

# Reproducción y esquejes

Objetivo: dar un **plan de propagación adaptado a la especie, el cultivar, el clima/hemisferio y el objetivo** (número de plantas, rapidez, menor riesgo) con pasos, tiempos y errores a evitar.

## Flujo de trabajo

1. **Resolver la planta y el cultivar** con `plantas_resolver_planta`; si es cultivar (p. ej. *Syngonium podophyllum* 'Confetti') explícalo y consulta `plantas_ficha_planta` para ecología/hábito (trepadora, rizomatosa, suculenta, leñosa, epífita…).
2. **Cargar esta skill** y las referencias:
   - `references/esquejes-por-grupo.md` para el grupo botánico y tipo de material.
   - `references/agua-vs-sustrato.md` para comparar métodos y transición.
   - `references/casos-frecuentes.md` para Singonio 'Confetti' y esquejes de rescate de Monstera sin raíces.
3. **Buscar evidencia** con `plantas_buscar_literatura` (inglés + nombre científico + *propagation*, *stem cuttings*, *rooting substrate*, *IBA*, *rooting media*). Las pruebas específicas por cultivar son escasas: usa estudios de la especie/grupo y fuentes de extensión/RHS; distingue evidencia de práctica hortícola.
4. **Preguntar o explicitar**:
   - Hemisferio/ciudad o clima y si está en interior o exterior → estación de crecimiento.
   - De dónde saldrá el material (madre sana, tallo joven vs lignificado), cuántos esquejes quiere, si tiene prisa, luz disponible y temperatura interior.
   - Si hay mascotas/niños (savia irritante de aráceas, toxicidad).
5. **Proponer el plan**: método principal + alternativa, útil/cultivo, por qué; cuándo (meses según hemisferio); preparación y saneamiento; sustrato/contenedor; condiciones (luz, temperatura, humedad, aire); cuidados durante el enraizamiento; plazos orientativos; trasplante/aclimatación; errores frecuentes; cómo distinguir éxito de fracaso.

## Principios clave

- **Un esqueje de tallo necesita un nodo con yema** para generar tallo/hojas nuevas. Las hojas sin nodo (aunque tengan peciolo) no forman planta en la mayoría de aráceas; las excepciones (esquejes de hoja con nervio o peciolo en begonias, sansevierias, suculentas, violetea africana) se detallan en la referencia.
- **La época importa, pero el ambiente manda**: en el hemisferio norte, primavera–principios de verano (marzo–junio) es el óptimo al aire libre/interior sin climatizar; en hemisferio sur, septiembre–diciembre. En interior con temperatura estable (≈20–26 °C) y buena luz (natural o artificial) se puede esquejar casi todo el año, aunque en invierno con poca luz el enraizamiento es más lento y aumenta el riesgo de podredumbre. Evita <18 °C y corrientes frías.
- **Calor de fondo** (esterilla de propagación ≈22–25 °C en la base) y **luz indirecta brillante** aceleran el enraizamiento en especies tropicales; evita sol directo fuerte.
- **Humedad alta con ventilación**: domo, bolsa con aire o propagador; aire húmedo reduce transpiración, pero el exceso sin ventilación favorece hongos.
- **Higiene**: herramientas desinfectadas (alcohol 70 %), recipientes limpios, sustrato estéril/aireado; en aráceas retirar la savia lechosa (irritante) con agua y usar guantes.
- **Hormona de enraizamiento (IBA/ANA)**: útil en leñosas y esquejes difíciles; no imprescindible en aráceas fáciles; usar según etiqueta y no en exceso (puede inhibir/dañar).
- **No abonar** esquejes sin raíces; cuando haya raíces y crecimiento activo, fertilización muy diluida.
- **No prometer porcentajes de éxito** ni tiempos exactos: da rangos y condiciones.

## Formato de respuesta esperado

- **Recomendación directa** (mejor método y mejor época para su caso).
- **Bloque visual** (`salida-visual`): línea de tiempo del esqueje (día 0 → semanas) y tabla comparativa agua vs sustrato mineral (velocidad, riesgo de podredumbre, facilidad de trasplante, cuándo elegir cada método).
- **Enlaces gráficos verificados**: fotos de la especie/esqueje (iNaturalist) y guía oficial de propagación con imágenes o diagramas si existe; 2–4 enlaces con texto descriptivo.
- **Comparativa** agua vs sustrato mineral cuando aplique (ventajas, inconvenientes, velocidad relativa, riesgo de podredumbre, facilidad de trasplante).
- **Materiales** y **pasos numerados** (día 0, semana 1–2, etc.).
- **Condiciones ambientales** (luz, temperatura, HR, cambios de agua/ventilación).
- **Cuándo y cómo trasplantar** y acclimatar.
- **Errores comunes** y **señales de éxito/problema**.
- **Fuentes** (DOI/URL).
