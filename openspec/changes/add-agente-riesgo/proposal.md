# Proposal: Agente de Riesgo

## Why

Los gestores de Seguros Horizonte necesitan saber de forma rápida y homogénea si un siniestro presenta indicios de posible fraude antes de tramitarlo. Hoy no existe ningún agente que lo evalúe, y dejar el criterio al LLM daría respuestas variables y difíciles de justificar. Se crea un **Agente de Riesgo** independiente que responde SÍ/NO con unas reglas fijas y explica qué reglas se cumplen.

## What Changes

- Nuevo agente conversacional **Agente de Riesgo** que, ante «¿es sospechoso el siniestro S-XXXX?», responde **SÍ** o **NO**, la puntuación total y cada regla cumplida con sus puntos y la prueba que la justifica.
- La decisión la toma código determinista con tres reglas (R1 Frecuencia 40 pts, R2 Importe alto 30 pts, R3 Repetición 20 pts) y un umbral de 50 puntos. El LLM solo extrae el número de siniestro y redacta la respuesta.
- Atención de casos límite: siniestro inexistente, número que falta (se pide y se responde en la misma conversación), varios números en un mensaje y preguntas fuera de dominio (incluidas hipótesis y coberturas).
- Exposición por A2A en el puerto 8003 con su Agent Card publicada. No se conecta a otros agentes ni se registra en el orquestador.
- Lectura de un fichero de datos propio y de solo lectura (`data/db/siniestros_riesgo.json`, ya existente).

### Carpetas y ficheros que se crean

- `agente_riesgos/` (carpeta nueva en la raíz del repo):
  - `__init__.py`
  - `reglas.py`: constantes de reglas y umbral, carga de datos, normalización del número y función de evaluación.
  - `agent.py`: agente con su única herramienta de evaluación y sus instrucciones.
  - `server.py`: exposición por A2A en el puerto 8003 con Agent Card.
  - `demo_historias.py`: cliente A2A que ejecuta las 7 historias de usuario y guarda la transcripción.
  - `evidencias.md`: transcripciones de las 7 historias de usuario, generadas por `demo_historias.py`.
  - `requirements.txt`: dependencias propias del agente.
  - `.env.example`: `GOOGLE_API_KEY=` sin valor.
- `tests/agente_riesgos/` (subcarpeta nueva, sin `__init__.py` para no chocar con el paquete `agente_riesgos`):
  - `test_reglas.py`: pruebas de la evaluación sin LLM.

No se crea la carpeta `docs/`.

### Ficheros que se modifican

- `README.md`: solo se **añade** una sección al final (cómo arrancar el agente y dónde están el change y las specs).

### Lo que NO se modifica

- `src/`, `perito_agent/`, `orquestador/`, `mcp_servers/`, `langgraph.json`, el `requirements.txt` de la raíz, `pytest.ini` ni ningún test existente.
- `data/db/siniestros_riesgo.json` (solo lectura) ni ningún otro fichero de `data/` (no se usa `siniestros_historico.json`).

## Capabilities

### New Capabilities

- `evaluacion-riesgo`: reglas de riesgo R1–R3, umbral de 50 puntos y respuesta SÍ/NO con puntuación y motivos (HU1–HU4).
- `atencion-consultas`: tratamiento de siniestro inexistente, número que falta, varios números en un mensaje y preguntas fuera de dominio (HU5–HU7).

### Modified Capabilities

_Ninguna._

## Impact

- **Código nuevo:** carpeta `agente_riesgos/` y `tests/agente_riesgos/`; ningún agente existente cambia.
- **Dependencias:** solo en `agente_riesgos/requirements.txt` (Google ADK con extra A2A, uvicorn, python-dotenv, truststore, pytest).
- **Red:** nuevo servicio local en el puerto 8003 (los existentes usan otros puertos; el perito usa el 8001).
- **Configuración:** `agente_riesgos/.env` con `GOOGLE_API_KEY`, ya cubierto por la regla `.env` del `.gitignore`.
- **Datos:** lectura de `data/db/siniestros_riesgo.json`; nunca se escribe.
