# AI_LOG.md — Proyecto ETL Genómico Mitocondrial
## Nivel 1 · Pipeline VCF → PostgreSQL · 2026

---

## 2026-03-01 — Infraestructura Docker

**Prompt usado:** Configuración de docker-compose.yml para pipeline ETL 
con PostgreSQL 15 y Dockerfile optimizado para Python.

**Output de IA:** Estructura de microservicios con dos servicios: 
db (PostgreSQL 15) y etl_app (Python con SQLAlchemy).

**Lo que cambié:** Verifiqué manualmente el orden de capas en el 
Dockerfile para que pip install aprovechara el caché de builds. 
Agregué volumes en PostgreSQL para persistencia de datos entre reinicios.

**Lo que escribí a mano:** Implementación de DATABASE_URL como variable 
de entorno en lugar de credenciales hardcodeadas. La IA generó la 
estructura pero la decisión de seguridad fue mía.

**Aprendizaje:** El orden de instrucciones en el Dockerfile no es 
arbitrario — lo que cambia menos frecuente va arriba para maximizar 
el cache de Docker.

---

## 2026-03-01 — Selección del Dataset

**Prompt usado:** Comandos para descargar dataset VCF real del 
NCBI/1000 Genomes.

**Output de IA:** Enlaces FTP que resultaron en errores 404 por rutas 
desactualizadas.

**Lo que cambié:** Navegué manualmente el servidor FTP de EBI/1000 
Genomes para encontrar las rutas actuales. Seleccioné 
ALL.chrMT.phase3_callmom-v0_4.20130502.genotypes.vcf.gz.

**Lo que escribí a mano:** La decisión de usar el cromosoma mitocondrial 
específicamente — es un dataset real y completo pero ligero (~201KB), 
lo que permite iteraciones rápidas sin comprometer el rigor 
bioinformático. La IA no tenía contexto de escala ni de qué cromosoma 
era apropiado para Nivel 1.

**Aprendizaje:** Las rutas FTP de servidores científicos cambian con 
las versiones. Siempre navegar manualmente antes de automatizar 
descargas.

---

## 2026-03-02 — Inspección del VCF y Conexión a PostgreSQL

**Prompt usado:** Métodos para inspeccionar archivo VCF comprimido y 
script Python para probar conexión a PostgreSQL con SQLAlchemy.

**Output de IA:** Uso de zgrep para leer .gz sin descomprimir y script 
de conexión con SQLAlchemy usando variables de entorno.

**Lo que cambié:** En lugar de una conexión pasiva, implementé un 
smoke test activo con SELECT version() para verificar que PostgreSQL 
realmente responde a queries, no solo que el contenedor existe.

**Lo que escribí a mano:** La validación de que SQLAlchemy 2.0.47 
estaba instalado dentro del contenedor antes de ejecutar el script. 
Verificación con docker exec antes de asumir que el entorno estaba listo.

**Aprendizaje:** Exists no significa ready. Un contenedor activo en 
docker ps no garantiza que el servicio interno está inicializado y 
aceptando conexiones.

---

## 2026-03-05 — Schema de PostgreSQL y Decisión de Normalización

**Prompt usado:** Schema para tabla de variantes genómicas basado en 
formato VCF multimuestra del proyecto 1000 Genomas.

**Output de IA:** Propuesta de 4 tablas separadas incluyendo tabla 
de cromosomas y tabla de genotipos individuales por muestra.

**Lo que cambié:** Eliminé la tabla de cromosomas — overengineering 
para el volumen de datos de Nivel 1 donde solo hay un cromosoma (MT). 
Fusioné esa información como columna en variantes_mt.

**Lo que escribí a mano:** La decisión de NO guardar genotipos 
individuales por muestra. El archivo es multimuestra con 2504 
individuos — una tabla de genotipos requeriría ~9.7 millones de filas 
(2504 × 3892 variantes) con diseño relacional avanzado. Para Nivel 1 
guardé solo AC del campo INFO como resumen agregado de la población.

**Aprendizaje:** La IA optimiza para el caso general normalizado. 
Yo optimizo para mi caso específico de escala y nivel del proyecto. 
Esa decisión la documento aquí porque en entrevista puedo explicar 
exactamente por qué tomé ese camino y qué sacrifiqué.

---

## 2026-03-05 — Parseo del Campo INFO y Mapeo de VT

**Prompt usado:** Parser del campo INFO del VCF para extraer VT y AC.

**Output de IA:** Parser genérico que asumía VT=SNP, VT=Indel en 
formato texto completo.

**Lo que cambié:** Inspeccionando el archivo real con zgrep descubrí 
que el campo VT usa códigos de una letra: S=SNP, M=MNP, I=Indel — 
no las palabras completas. La IA generó código que habría insertado 
NULL en variant_type para todas las variantes sin dar error.

**Lo que escribí a mano:** El diccionario de mapeo explícito 
tipo_mapa = {'S': 'SNP', 'M': 'MNP', 'I': 'Indel'} y la lógica 
de fallback para valores desconocidos.

**Aprendizaje:** La IA no conoce los quirks específicos de este 
archivo. La inspección manual del dato real antes de escribir el 
parser es el paso que la IA no puede hacer por mí.

---

## 2026-03-10 — Tabla de Individuos y Diseño Relacional

**Prompt usado:** Script para extraer nombres de muestras del header 
del VCF y cargarlos a PostgreSQL.

**Output de IA:** Script que lee la línea #CHROM, extrae columnas 
desde el índice 9 en adelante, e inserta cada nombre en tabla 
individuos con ON CONFLICT DO NOTHING.

**Lo que cambié:** Nada estructural — el script era correcto.

**Lo que escribí a mano:** La decisión de crear la tabla de individuos 
como entidad separada aunque en Nivel 1 no esté conectada a 
variantes_mt. La tabla existe como preparación para Nivel 2 donde 
la tabla de genotipos (variante_id, individuo_id, genotipo) conectará 
ambas. Documentar esa intención futura en el schema es una decisión 
de arquitectura que la IA no propuso — lo propuse yo con contexto 
del roadmap completo.

**Aprendizaje:** Un schema bien diseñado anticipa el crecimiento 
sin sobreingeniarlo. La tabla de individuos es una fila por persona 
ahora — en Nivel 2 se convierte en el puente de 9.7 millones de filas.