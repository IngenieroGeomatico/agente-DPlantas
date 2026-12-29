# Agente DPlantas 🌿

Agente de IA para el cuidado de plantas, construido sobre **OpenCode** + un **servidor MCP local** en Python. Responde en español sobre identificación, diagnóstico de problemas, plagas y enfermedades, reproducción/esquejes, cuidados culturales y toxicidad para mascotas, apoyándose en **fuentes científicas y oficiales abiertas** (sin claves API obligatorias) y citándolas.

Ejemplos de preguntas que resuelve:

- «Mi monstera se quedó sin raíces por podredumbre y tiene las hojas arrugadas, ¿cómo la recupero?»
- «¿Cuál es la mejor época para esquejar un singonio confetti y qué es mejor, agua o sustrato mineral?»
- «¿La lengua de suegra es tóxica para gatos?»
- «Tengo mosquitas en el sustrato de mis plantas, ¿qué hago?»

## Arquitectura

```text
.
├── opencode.jsonc                  # Configuración OpenCode: agente por defecto + MCP "plantas" y "playwright"
├── .opencode/
│   ├── agents/botanica.md          # Agente primario (sin permisos de edición/shell ni acciones peligrosas de Playwright)
│   ├── commands/                   # Comandos slash: /diagnostico, /esqueje, /ficha-planta, /toxicidad, /cuidados
│   └── skills/                     # 8 skills con protocolos y referencias (Markdown)
│       ├── identificacion-taxonomica/
│       ├── diagnostico-problemas/
│       ├── plagas-enfermedades/
│       ├── reproduccion-esquejes/
│       ├── cuidados-culturales/
│       ├── toxicidad-seguridad/
│       ├── evidencia-cientifica/
│       └── salida-visual/
└── mcp-server/                     # Servidor MCP local (FastMCP/MCPServer, Python 3.11+)
    ├── pyproject.toml
    ├── uv.lock
    ├── src/plantas_mcp/
    │   ├── server.py               # 8 herramientas MCP (stdio)
    │   ├── taxonomy.py             # Resolución taxonómica y ficha consolidada
    │   ├── normalize.py
    │   ├── http.py                 # Cliente httpx con caché TTL y reintentos
    │   └── sources/                # GBIF, Catalogue of Life, iNaturalist, Wikipedia,
    │                               # Pl@ntNet/GeoPl@ntNet, Open-Meteo (geocodificación
    │                               # y clima), OpenAlex, Europe PMC, ASPCA, lectura web/PDF
    └── tests/                      # Pruebas unitarias + integración (APIs reales y stdio)
```

## Requisitos

- [OpenCode](https://opencode.ai/) (probado con v2.5.0).
- [uv](https://docs.astral.sh/uv/) y Python ≥ 3.11 (uv gestiona el entorno; el proyecto se ha probado con Python 3.13).
- [Node.js](https://nodejs.org/) 20 o superior con `npx` para el servidor MCP local de Playwright (`@playwright/mcp`).
- Conexión a internet para consultar las APIs (las respuestas se cachean en memoria mientras el servidor está activo).
- No se necesita ninguna clave API. Opcionalmente se puede definir `OPENALEX_MAILTO` (buena práctica de cortesía con OpenAlex) o `OPENALEX_API_KEY`.

## Instalación y uso

```bash
# 1. Crear el entorno e instalar dependencias del servidor MCP
cd mcp-server
uv sync
cd ..

# 2. Abrir OpenCode dentro de la raíz del repositorio
opencode
```

`opencode.jsonc` fija el agente `botanica` como agente por defecto y registra dos servidores MCP locales (`codemode: false`): `plantas` y `playwright`.

```jsonc
"plantas": {
  "command": ["uv", "run", "--project", "mcp-server", "--frozen", "plantas-mcp"]
},
"playwright": {
  "command": [
    "npx", "-y", "@playwright/mcp@latest",
    "--headless", "--isolated", "--block-service-workers",
    "--output-dir", "/tmp/opencode/playwright-mcp"
  ]
}
```

Al arrancar, OpenCode inicia ambos servidores MCP por stdio. El servidor `plantas` expone las herramientas `plantas_resolver_planta`, `plantas_ficha_planta`, `plantas_plantnet_geo`, `plantas_geocodificar_lugar`, `plantas_clima_local`, `plantas_buscar_literatura`, `plantas_leer_fuente` y `plantas_toxicidad_mascotas`. El servidor `playwright` expone `playwright_browser_*` para consultar páginas que requieren JavaScript o bloquean descargas directas (con base en [Playwright MCP](https://github.com/microsoft/playwright-mcp)).

La primera vez que se use Playwright puede hacer falta instalar el navegador Chromium (no se descarga al instalar el MCP):

```bash
npx playwright install chromium
```

El agente tiene denegados los permisos de edición, shell y las acciones peligrosas de Playwright (`playwright_browser_file_upload`, `playwright_browser_evaluate`, `playwright_browser_run_code`, `playwright_browser_fill_form`): no modifica archivos ni ejecuta comandos, y usa Playwright solo para leer páginas botánicas/oficiales bloqueadas por JS o anti-bots, sin subir archivos, rellenar formularios ni ejecutar JS. Se apoya también en las herramientas web integradas de OpenCode (`websearch`, `webfetch`).

Puedes preguntar en lenguaje natural o usar los comandos slash:

| Comando | Uso |
| --- | --- |
| `/diagnostico` | Diagnóstico diferencial y plan de recuperación (`/diagnostico monstera con hojas arrugadas tras podredumbre`) |
| `/esqueje` | Plan de reproducción/esquejes adaptado a especie, cultivar y época |
| `/ficha-planta` | Ficha botánica + guía de cuidados |
| `/toxicidad` | Toxicidad para mascotas/personas y precauciones |
| `/cuidados` | Guía práctica de riego, luz, sustrato y abono |

Comprueba la conexión del MCP con:

```bash
opencode mcp list
```

Si OpenCode ya estaba abierto al crear la configuración, recarga la sesión (o reinícialo) para que cargue el agente y el MCP del proyecto.

## Herramientas MCP (`plantas`, 8 herramientas)

| Herramienta | Qué hace |
| --- | --- |
| `resolver_planta(nombre)` | Resuelve nombre común o científico → nombre aceptado, autoría, rango, familia, rango nativo, nombres comunes, enlaces (POWO/GBIF/iNaturalist y referencias **Pl@ntNet Identify/PlantUse/GeoPl@ntNet**), candidatos alternativos y avisos. Detecta cultivares/descriptores no resueltos (p. ej. `singonio confetti` → *Syngonium podophyllum* + aviso) y sinónimos (*Sansevieria trifasciata* → *Dracaena trifasciata*). |
| `ficha_planta(nombre)` | Ficha botánica consolidada: taxonomía, sinónimos, rango nativo (WCVP/POWO vía Catalogue of Life + localidades GBIF), descripciones botánicas, resúmenes de Wikipedia (es/en), datos de iNaturalist, ficha de **Pl@ntNet** (nombres comunes, sinónimos, imágenes por órgano con autor/licencia, observaciones, estado IUCN y enlaces a Identify/**PlantUse**/GeoPl@ntNet) y enlaces. Incluye siempre enlaces de Pl@ntNet Identify y GeoPl@ntNet (con fallback al nombre aceptado/explorador) aunque falle la verificación de la ficha. |
| `plantnet_geo(nombre, area, latitud, longitud, limite)` | Consulta **Pl@ntNet Identify** (vía el BFF público de GeoPl@ntNet) y **GeoPl@ntNet**: ficha de especie, imágenes con licencia, enlaces a Identify/**PlantUse**/GeoPl@ntNet y modelos de distribución por área (p. ej. `france`, `spain`, `belgium`, `switzerland`). Con coordenadas añade las ocurrencias más cercanas del modelo por defecto y un enlace al visor del mapa; si no hay ficha o modelo, devuelve igualmente los enlaces de Identify y del explorador de GeoPl@ntNet. |
| `geocodificar_lugar(lugar, limite)` | Geocodifica un lugar con **Open-Meteo Geocoding** y devuelve hasta `limite` coincidencias (máx. 10) con nombre, país, código de país, región, subregión, latitud, longitud, elevación, zona horaria y población. Si no hay resultados devuelve `encontrado: false` sin lanzar error. |
| `clima_local(lugar, latitud, longitud, dias)` | Previsión actual y diaria (1–16 días) con **Open-Meteo Forecast**: temperatura, humedad, sensación térmica, precipitación, viento, nubosidad, código WMO/descripción, máximas/mínimas, probabilidad de lluvia, UV y salida/puesta de sol. Si se dan coordenadas las usa; si no, geocodifica `lugar` (avisa si hay varias coincidencias). Incluye resumen con totales y `avisos` orientativos (helada, frío, calor, lluvia, UV). |
| `buscar_literatura(consulta, limite, desde, solo_acceso_abierto)` | Busca artículos en **OpenAlex** y **Europe PMC** (inglés recomendado + nombre científico), con autores, revista, año, DOI/URL, acceso abierto, citas y resumen. Deduplica y limita a 15 resultados. |
| `leer_fuente(url, max_caracteres, inicio)` | Descarga y extrae texto limpio de HTML, PDF o texto (trafilatura/BeautifulSoup/pypdf), con paginación. Valida la URL contra SSRF (solo http/https, puertos 80/443, sin credenciales, solo IP públicas) y limita tamaño (8 MB). |
| `toxicidad_mascotas(nombre, nombres_comunes)` | Resuelve la planta y consulta la ficha pública de **ASPCA Animal Poison Control** (probando slugs de nombres comunes, sinónimos y nombre científico, y validando el nombre científico de la ficha). Devuelve toxicidad por perros/gatos/caballos, principios tóxicos, signos clínicos, fuente y aviso de emergencia. Si no hay ficha, lo indica y advierte de que no debe asumirse que sea segura. |

### Herramientas MCP (`playwright`)

El servidor local `playwright` inicia `@playwright/mcp` en modo headless, aislado y bloqueando service workers, con salida en `/tmp/opencode/playwright-mcp`. Expone herramientas `playwright_browser_*` (navegación, snapshot, lectura de consola/red, capturas, clics/pulsaciones puntuales) para consultar páginas botánicas u oficiales que dependen de JavaScript o bloquean clientes HTTP. En el agente `botanica` están denegadas la subida de archivos, la evaluación/ejecución de código JS y el relleno de formularios; no debe usarse para eludir CAPTCHAs ni restricciones de acceso.

## Skills del agente

Las skills se cargan bajo demanda con la herramienta `skill` de OpenCode y contienen protocolos, tablas de referencia y criterios de calidad:

| Skill | Cuándo se usa |
| --- | --- |
| `identificacion-taxonomica` | Nombres comunes dudosos, sinónimos, cultivares, ambigüedad de género o especie. |
| `diagnostico-problemas` | Síntomas (hojas arrugadas/amarillas, podredumbre, manchas, caída) y planes de recuperación. Incluye protocolo de podredumbre con y sin raíces. |
| `plagas-enfermedades` | Manejo integrado de ácaros, trips, cochinilla algodonosa, cochinillas, pulgones, mosquita del sustrato, hongos y bacterias; seguridad de tratamientos. |
| `reproduccion-esquejes` | Esquejes por grupo, división, acodos, semillas, mejor época según hemisferio/clima, agua vs sustrato mineral, casos frecuentes (Singonio 'Confetti', rescate de Monstera). |
| `cuidados-culturales` | Luz, riego, sustrato, temperatura, humedad, fertilización, trasplante, calidad del agua, parámetros por grupo. |
| `toxicidad-seguridad` | Toxicidad ASPCA, plantas de alto riesgo, urgencias, seguridad de fitosanitarios. |
| `evidencia-cientifica` | Jerarquía de evidencia, búsqueda, lectura, evaluación y cita de fuentes; catálogo de fuentes oficiales. |
| `salida-visual` | Añadir información gráfica terminal-safe a las respuestas: semáforos, esquemas ASCII/Unicode de la planta, tablas diferenciales, líneas de tiempo, árboles de decisión, paneles de signos y enlaces verificados a fuentes gráficas (fotos, mapas, guías visuales). |

## Salida visual

Las respuestas de diagnóstico, plagas, esquejes, cuidados, fichas y toxicidad incluyen un bloque visual breve y terminal-safe (Markdown/ASCII-Unicode, sin imágenes externas) **complementado con enlaces a fuentes gráficas verificadas** para entender el problema de un vistazo:

- **Semáforo de urgencia** con palabras además del emoji (🔴 Urgente / 🟠 Atención / 🟢 Rutinario) y plazo.
- **Esquema de la planta** con leyenda de partes afectadas y signos a revisar (`?` si falta información).
- **Tabla de diagnóstico diferencial** (hipótesis, probabilidad cualitativa, signos a favor/en contra, cómo confirmar).
- **Línea de tiempo** del plan y **árbol de decisión** cuando ayuda a elegir.
- En cuidados y fichas: **panel de condiciones** (luz, riego, sustrato, temperatura, humedad) y calendario estacional.
- En toxicidad: **tabla por especie** con «sin dato» explícito y signos a vigilar.
- **Enlaces a fuentes gráficas** verificadas: 2–4 enlaces clicables a fotos (iNaturalist, Pl@ntNet Identify, Wikipedia), usos y cultivares (Pl@ntUse), mapas (GBIF, POWO, GeoPl@ntNet), ficha ASPCA o guías oficiales con fotos/diagramas; en toda respuesta sobre una planta identificada se incluyen al menos Pl@ntNet Identify y, si existe, PlantUse; nunca URLs inventadas, sin incrustar imágenes remotas y avisando de que las fotos de la especie pueden no coincidir con el cultivar.

**Ejemplo:**
- [Fotos de Monstera deliciosa en iNaturalist](https://www.inaturalist.org/taxa/122521) — fotos de la especie.
- [Mapa de observaciones en GBIF](https://www.gbif.org/species/2868241) — registros de distribución.
- [Rango nativo en POWO](https://powo.science.kew.org/taxon/urn:lsid:ipni.org:names:87478-1) — distribución nativa.

Catálogo de fuentes gráficas oficiales (fotos, mapas, ilustraciones y guías visuales): `.opencode/skills/evidencia-cientifica/references/fuentes-graficas.md` (enlazado desde `salida-visual` y `evidencia-cientifica`).

Criterios: ancho ≤ 72 caracteres, texto además de color/emoji, sin Mermaid/HTML/imágenes embebidas salvo petición, enlaces solo desde herramientas o fuentes comprobadas, con texto descriptivo, y nunca sustituir el plan, los tiempos o las fuentes. La skill `salida-visual` contiene las plantillas y el checklist de calidad.

## Fuentes de datos

Se usan APIs y sitios públicos sin clave:

- **GBIF** (`api.gbif.org`): Backbone Taxonomy, sinónimos, descripciones, distribución y nombres vernáculos.
- **Catalogue of Life** (`api.checklistbank.org`, dataset WCVP `3LR`): taxonomía aceptada y distribución nativa, con enlace a POWO.
- **iNaturalist** (`api.inaturalist.org`): nombres comunes en español/inglés y candidatos por observaciones.
- **Pl@ntNet Identify**, **PlantUse** y **GeoPl@ntNet**: ficha de especie con nombres comunes multilingües, sinónimos, imágenes con autor/licencia, observaciones y enlaces a Identify/PlantUse/GeoPl@ntNet (vía `geo.plantnet.org/bff/species/...`, que exige el nombre completo con autoría); modelos de distribución y ocurrencias cercanas (API abierta `geo-api.plantnet.org/v2`, centrada sobre todo en flora europea).
- **Wikipedia** (API REST): resúmenes en español e inglés (fuente terciaria, solo contexto).
- **OpenAlex** y **Europe PMC**: literatura científica.
- **ASPCA Animal Poison Control**: fichas de plantas tóxicas/no tóxicas.
- **Open-Meteo Geocoding** (`https://geocoding-api.open-meteo.com/v1/search`, docs: `https://open-meteo.com/en/docs/geocoding-api`) y **Open-Meteo Forecast** (`https://api.open-meteo.com/v1/forecast`, docs: `https://open-meteo.com/en/docs`): geocodificación y previsión meteorológica sin clave; atribución a [Open-Meteo](https://open-meteo.com/) (datos CC BY 4.0).
- **Páginas oficiales** vía `leer_fuente` / `websearch` / `webfetch`: extensión universitaria (NCSU, Clemson, Penn State, UF IFAS…), RHS, UC IPM, USDA, servicios de toxicología. Si una página requiere JavaScript o bloquea la descarga directa, puede leerse con **Playwright MCP** ([microsoft/playwright-mcp](https://github.com/microsoft/playwright-mcp)) en modo de solo lectura; Playwright es una herramienta de acceso, no una fuente científica.
- **Fuentes gráficas oficiales**: POWO, GBIF, iNaturalist, floras regionales, jardines botánicos, extensión universitaria, RHS, UC IPM, EPPO, Bugwood, APS, ASPCA, HTA, etc.; catálogo completo en `.opencode/skills/evidencia-cientifica/references/fuentes-graficas.md`.

Limitaciones conocidas: POWO y World Flora Online bloquean peticiones automatizadas (Cloudflare) y no se consultan en vivo (se enlazan a través de Catalogue of Life); `identify.plantnet.org` está protegido por una verificación anti-bots (Friendly Guard), así que la ficha se obtiene del BFF público de GeoPl@ntNet y se enlaza Identify para abrirlo en el navegador; Pl@ntNet exige el nombre científico completo con autoría (los híbridos con «×» y cultivares pueden requerir variantes) y sus modelos de GeoPl@ntNet cubren sobre todo flora europea: si no hay modelo para la especie/área (es normal, p. ej. especies tropicales en `france`) se enlaza el explorador de GeoPl@ntNet (`/en`), y si no se encuentra la ficha de Pl@ntNet el enlace a Identify se construye con el nombre aceptado como fallback (puede requerir autoría o variantes del nombre) y se avisa en la respuesta; la ficha de ASPCA se obtiene por scraping y puede cambiar su HTML; OpenAlex tiene límites de peticiones compartidos por IP; la previsión de Open-Meteo es orientativa (no sustituye avisos meteorológicos oficiales) y la geocodificación puede devolver varias localidades homónimas, por lo que conviene precisar con país o coordenadas; las pruebas específicas por cultivar son escasas y el agente debe marcar la incertidumbre. Playwright MCP puede requerir la descarga previa de Chromium (`npx playwright install chromium`), algunas webs siguen bloqueando navegadores headless o exigen CAPTCHA, y no es un mecanismo para saltar captchas ni restricciones; además, su primera ejecución con `npx -y` necesita red para descargar el paquete.

## Usar el servidor MCP en otros clientes

El servidor habla MCP por **stdio**. Configuración para un cliente como Claude Desktop, Cursor u otro:

```json
{
  "mcpServers": {
    "plantas": {
      "command": "uv",
      "args": [
        "run",
        "--project",
        "/ruta/absoluta/a/agente-DPlantas/mcp-server",
        "--frozen",
        "plantas-mcp"
      ]
    }
  }
}
```

La variable `cwd` no es necesaria si se pasa la ruta absoluta con `--project`. El servidor escribe los logs solo por `stderr` y responde JSON-RPC por `stdout`.

Para probarlo manualmente:

```bash
cd mcp-server
uv run plantas-mcp
```

## Pruebas

```bash
cd mcp-server

# Pruebas unitarias (rápidas, sin red; incluye Open-Meteo con HTTP simulado)
uv run pytest

# Pruebas de integración (llaman a APIs reales, incluida geocodificación/clima de Madrid,
# y arrancan el servidor MCP por stdio)
uv run pytest -m integration
```

## Aviso importante

La información que genera el agente es orientativa y educativa; no sustituye la valoración de un veterinario, médico o profesional fitosanitario. Ante una sospecha de ingestión por una mascota o persona, contacta de inmediato con urgencias veterinarias/médicas o un servicio de toxicología (en España, personas: Instituto Nacional de Toxicología y Ciencias Forenses, 91 562 04 20, 24 h; en EE. UU., ASPCA Animal Poison Control: (888) 426-4435, puede aplicar tarifa). Respeta siempre la etiqueta y normativa local vigente de los productos fitosanitarios.
