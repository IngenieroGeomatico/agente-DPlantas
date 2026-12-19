# Nombres comunes, sinónimos y cultivares frecuentes

> Esta tabla es una **ayuda de desambiguación**; la fuente de verdad siempre es `plantas_resolver_planta` / `plantas_ficha_planta` (GBIF/COL/iNaturalist). Verifica antes de afirmar.

| Nombre común (es) | Nombre científico aceptado | Sinónimos o notas |
| --- | --- | --- |
| Costilla de Adán, Monstera | *Monstera deliciosa* | «Monstera variegata» = cultivar variegado de *M. deliciosa* (p. ej. 'Albo Variegata', 'Thai Constellation'), no una especie. *Monstera* var. *borsigiana* se trata como sinónimo de *M. deliciosa* en taxonomía aceptada. |
| Monstera adansonii, Monstera agujereada | *Monstera adansonii* | Antes *M. obliqua* mal aplicado; hay confusiones con *M. obliqua* y *M. acuminata*. |
| Singonio, «pata de ganso» | *Syngonium podophyllum* | Otros *Syngonium* cultivados: *S. erythrophyllum* (hojas rosadas/naranja), *S. wendlandii*, *S. auritum* («té de hoja»). |
| Pothos, potus, teléfono | *Epipremnum aureum* | Sinónimos: *Scindapsus aureus*, *Pothos aureus*. *Epipremnum pinnatum* es otra especie (con fenestraciones en adulto). |
| Cuna de Moisés | *Spathiphyllum wallisii* y otros *Spathiphyllum* | Especies hortícolas del género; no todas son *S. wallisii*. |
| Lengua de suegra, Sansevieria | *Dracaena trifasciata* | Sinónimo muy usado: *Sansevieria trifasciata*. Otras «sansevierias» cultivadas: *Dracaena cylindrica* (antes *S. cylindrica*), *D. parva* (antes *S. parva*). |
| Espada africana | *Dracaena trifasciata* | Mismo taxón que lengua de suegra. |
| Zamioculca | *Zamioculcas zamiifolia* | Familia Araceae. |
| Filodendro | *Philodendron* spp. | Género con muchas especies: *P. hederaceum* (corazón), *P. birkin*, *P. selloum* (ahora *Thaumatophyllum bipinnatifidum*), *P. micans*. |
| Calatea, calathea | *Goeppertia* spp. (antes *Calathea*) | Grupo Marantaceae; sensibles a fluoruros y sales. |
| Maranta, planta de la oración | *Maranta leuconeura* | Marantaceae. |
| Ficus hoja de violín | *Ficus lyrata* | Moraceae. |
| Árbol de caucho | *Ficus elastica* | Moraceae. |
| Ficus benjamina | *Ficus benjamina* | Moraceae. |
| Conjito, conejito, «cactus de Pascua» | *Rhipsalidopsis gaertneri* / *Schlumbergera* | *Schlumbergera truncata* = cactus de Acción de Gracias; *S. bridgesii* = cactus de Pascua; *Rhipsalidopsis gaertneri* = cactus de Pascua de primavera. |
| Santa Rita, cactus de Pascua | *Schlumbergera bridgesii* | Cactaceae, epífita. |
| Aloe vera | *Aloe vera* | Asphodelaceae. |
| Áloe | *Aloe* spp. | Distintas especies con cuidados parecidos. |
| Lavanda | *Lavandula angustifolia* | Lamiaceae; exterior mediterráneo. |
| Romero | *Salvia rosmarinus* | Antes *Rosmarinus officinalis*. |
| Albahaca | *Ocimum basilicum* | Lamiaceae. |
| Menta | *Mentha* spp. (p. ej. *M. spicata*, *M. × piperita*) | Híbridos frecuentes. |
| Tomate | *Solanum lycopersicum* | Antes *Lycopersicon esculentum*. |
| Pimiento | *Capsicum annuum* | Solanaceae. |
| Helecho de Boston | *Nephrolepis exaltata* | Nephrolepidaceae. |
| Culantrillo | *Adiantum* spp. | Pteridaceae. |
| Orquídea mariposa | *Phalaenopsis* spp. | Orchidaceae; híbridos comerciales. |
| Orquídea de bambú | *Dendrobium* spp. | Orchidaceae. |
| Anturio | *Anthurium andraeanum* | Araceae. |
| Difenbaquia | *Dieffenbachia seguine* (y otros *Dieffenbachia*) | Araceae, savia muy irritante. |
| Alocasia | *Alocasia* spp. | Araceae. |
| Colocasia, taro | *Colocasia esculenta* | Araceae. |
| Oreja de elefante | *Alocasia macrorrhizos*, *Colocasia esculenta*, *Alocasia odora*… | Nombre común polisémico: confirmar especie. |
| Begonia | *Begonia* spp. | Begoniaceae; muchas especies e híbridos. |
| Violeta africana | *Saintpaulia ionantha* (a menudo *Streptocarpus ionanthus*) | Gesneriaceae. |
| Guzmania, bromelia | *Guzmania* spp. | Bromeliaceae. |
| Vriesea | *Vriesea* spp. | Bromeliaceae. |
| Tillandsia, clavel del aire | *Tillandsia* spp. | Bromeliaceae epífitas. |
| Echeveria | *Echeveria* spp. | Crassulaceae. |
| Sansevieria enana | *Dracaena parva* | Antes *Sansevieria parva*. |
| Pilea, planta del dinero china | *Pilea peperomioides* | Urticaceae. |
| Trachycarpus, palmera de Fortune | *Trachycarpus fortunei* | Arecaceae; exterior. |
| Palmera areca | *Dypsis lutescens* | Antes *Chrysalidocarpus lutescens*. |
| Kentia | *Howea forsteriana* | Arecaceae. |

## Criterios de desambiguación

1. **Diferencia entre sinónimo y cultivar**: un sinónimo es un nombre científico antiguo del mismo taxón (*Sansevieria* → *Dracaena*); un cultivar es una selección hortícola (*Monstera deliciosa* 'Thai Constellation'). El cultivar no cambia la especie ni la toxicidad, pero sí puede cambiar el vigor, la luz necesaria y la sensibilidad a la variegación.
2. **Descriptor comercial intercalado**: en «singonio confetti» o «monstera variegata», el segundo término no es epíteto específico. `resolver_planta` lo devolverá en `cultivar_o_descriptor_no_resuelto`; menciónalo y explica que los cuidados se basan en la especie.
3. **Mismo nombre común, familias distintas**: si el nombre puede referirse a plantas de familias distintas, presenta los candidatos y pide foto antes de dar pautas (p. ej. «oreja de elefante», «lengua de vaca», «planta de la suerte»).
4. **Especies hortícolas de un género**: en *Spathiphyllum*, *Philodendron*, *Anthurium*, *Calathea/Goeppertia* o *Alocasia* suele ser más honesto hablar del género y sus cuidados generales que forzar una especie.
5. **Nombres científicos mal escritos**: tolera erratas menores (p. ej. «Monstera deliciosa» con tilde, «Sanseviera»); si la herramienta no resuelve, prueba con la grafía correcta probable y dilo.
