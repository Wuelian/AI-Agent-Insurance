# Design: Agente de Riesgo

## Context

Motivación y alcance en `proposal.md`; comportamiento en `specs/evaluacion-riesgo` y `specs/atencion-consultas`.

Situación actual relevante para el diseño:

- El repo ya tiene un agente Google ADK (`orquestador/`, modelo `gemini-3.5-flash-lite`, `truststore` para los certificados de la red de la empresa) y un agente A2A (`perito_agent/server.py`, puerto 8001, Agent Card en `/.well-known/agent-card.json`).
- `pytest.ini` en la raíz define `pythonpath = .` y `testpaths = tests`; `tests/` no tiene `__init__.py`.
- `.gitignore` ya ignora `.env` en cualquier carpeta, así que `agente_riesgos/.env` queda fuera de Git sin tocar `.gitignore`.
- `data/db/siniestros_riesgo.json` existe con los 9 siniestros del enunciado.

## Goals / Non-Goals

**Goals:**

- Decisión SÍ/NO 100 % determinista, comprobable con tests sin LLM.
- Un único punto de verdad para reglas, puntos y umbral (constantes en código).
- Conversación multi-turno (HU6) y varios números por mensaje sin lógica extra en código.
- Arranque independiente del directorio de trabajo.

**Non-Goals:**

- Registrar el agente en el orquestador o llamar a otros agentes.
- Persistir sesiones entre reinicios del servidor (memoria en proceso es suficiente).
- Escribir en los datos o usar otros JSON de `data/db/`.

## Decisions

### D1. Separar reglas (`reglas.py`) del agente (`agent.py`)

`reglas.py` contiene `UMBRAL = 50`, `REGLAS` (id, nombre, puntos, ventana/límite), la carga del JSON, `normalizar_numero()` y `evaluar_riesgo()`. No importa nada de ADK ni del LLM, así que los tests lo prueban en aislamiento. `agent.py` solo importa `evaluar_riesgo` y la registra como tool.

*Alternativa descartada:* todo en `agent.py`; obligaría a tener ADK y clave en los tests de reglas.

### D2. Contrato de la tool `evaluar_riesgo(numero_siniestro: str) -> dict`

Docstring en español que explica qué hace, que acepta el número tal cual lo escribe el usuario y que hay que llamarla una vez por número.

- Éxito: `{"numero": "S-9004", "poliza": "P-90001", "fecha": "2026-11-25", "tipo": "danos_agua", "importe": 4200, "sospechoso": true, "puntuacion": 90, "umbral": 50, "motivos": [{"regla": "R1", "nombre": "Frecuencia", "puntos": 40, "prueba": "3 siniestros previos en los 365 días anteriores (S-9001, S-9002, S-9003)"}, ...]}`
- Inexistente o número no reconocible: `{"numero": "S-0000", "error": "El siniestro S-0000 no existe."}` (sin `sospechoso`, `puntuacion` ni `motivos`).
- `motivos` en orden fijo R1, R2, R3; lista vacía si no se cumple ninguna.
- La `prueba` la redacta el código (texto en español con el dato concreto), así el LLM no tiene que inventar la justificación.

### D3. Cálculo de reglas

- Histórico = siniestros con la misma `poliza` y `fecha < fecha_evaluado` (fechas `date.fromisoformat`). Mismo día excluido.
- `dias = (fecha_evaluado - fecha_previo).days`.
- R1: `len([p for p in historico if dias <= 365]) >= 3` → 40.
- R2: `importe > 3000` → 30.
- R3: algún previo con `tipo == tipo_evaluado` y `dias <= 180` → 20; la prueba cita el más reciente.
- `sospechoso = puntuacion >= UMBRAL`.

Comprobación con los datos: S-9004 = 40+30+20 = 90 (SÍ); S-9302 = 30+20 = 50 (SÍ; S-9301 a 97 días); S-9201 = 30 (NO); S-9102 = 0 (NO; S-9101 a 583 días).

### D4. Normalización del número en código

`normalizar_numero(texto)`: mayúsculas y extracción de los dígitos con regex `^\s*S?\s*[-_ ]?\s*(\d+)\s*$` → `S-<dígitos>`. «s-9004», «9004», «S 9004» → «S-9004». Si no encaja, se devuelve el error de «no existe» con el texto original. El LLM solo copia lo que el usuario escribió.

### D5. Ruta de datos relativa al fichero

`RUTA_DATOS = Path(__file__).resolve().parent.parent / "data" / "db" / "siniestros_riesgo.json"`. Se abre en modo lectura en cada evaluación (son 9 registros; evita estado cacheado y garantiza que nunca se escribe).

### D6. Prompt (instrucción) sin reglas ni umbral

La instrucción del `LlmAgent` dice: rol (evaluar el riesgo de siniestros existentes de Seguros Horizonte); llamar siempre a la tool, una vez por cada número que aparezca; si no hay número, pedirlo; empezar por «SÍ»/«NO» según `sospechoso`, dar `puntuacion` y listar cada motivo con regla, puntos y prueba tal cual; solo si `sospechoso` es true, hablar de «posible fraude» y recomendar «revisión manual»; nunca afirmar fraude; si hay `error`, decir que no existe sin SÍ/NO; fuera de dominio (incluidas hipótesis y coberturas) responder que solo evalúa el riesgo de siniestros existentes, sin derivar. No contiene puntos, condiciones ni el número 50.

*Alternativa descartada:* que el LLM decida con las reglas en el prompt; incumple la regla de proyecto y no es reproducible.

### D7. Exposición A2A con `to_a2a`

`server.py` construye la app con `google.adk.a2a.utils.agent_to_a2a.to_a2a(root_agent, host="127.0.0.1", port=8003)` y la lanza con uvicorn. `to_a2a` genera y publica la Agent Card en `/.well-known/agent-card.json` a partir del nombre, descripción y tools del agente, y mapea el `contextId` de A2A a una sesión ADK en memoria, lo que da la continuidad que necesita HU6. Arranque: `python -m agente_riesgos.server` desde la raíz.

*Alternativa descartada:* servidor A2A manual como `perito_agent/server.py` con executor propio; más código sin beneficio para este alcance.

### D8. Modelo y configuración

Modelo `gemini-3.5-flash-lite` (el mismo que el orquestador) como constante en `agent.py`. `load_dotenv` carga `agente_riesgos/.env` por ruta relativa al fichero. `.env.example` solo con `GOOGLE_API_KEY=`. `truststore.inject_into_ssl()` como en el orquestador.

### D9. Tests y evidencias

- `tests/agente_riesgos/test_reglas.py` (sin `__init__.py`: con él, pytest importaría el directorio como paquete `agente_riesgos` y taparía el del agente). Prueba `evaluar_riesgo` con S-9004, S-9302, S-9201, S-9102 (decisión, puntos y reglas exactas), S-0000 (error, sin decisión), normalización («s-9004», «9004», «S 9004»), constantes (`UMBRAL == 50`, puntos de `REGLAS`) y que el JSON no cambia tras evaluar. Casos límite (mismo día, 365/180 días exactos, 3.000 € exactos) con datos en memoria pasados a una función interna `evaluar(siniestro, siniestros)` para no tocar el JSON.
- Se ejecutan solo con `pytest tests/agente_riesgos`.
- `agente_riesgos/demo_historias.py`: cliente A2A (mismo patrón que `tests/test_perito_a2a.py`) que envía los mensajes de HU1–HU7 (HU6 con el mismo `contextId`) y escribe la transcripción en `agente_riesgos/evidencias.md` (ruta calculada desde `__file__`, igual que en D5).

## Risks / Trade-offs

- [El LLM reformula o omite un motivo] → la tool entrega `prueba` ya redactada y la instrucción exige listarlas todas; se verifica en las evidencias.
- [El LLM responde a hipótesis llamando a la tool con datos reales y contestando otra cosa] → instrucción explícita para hipótesis; escenario dedicado en las evidencias.
- [Cambios de API de ADK en `to_a2a`] → fijar versión mínima de `google-adk[a2a]` en `requirements.txt` y probar el arranque y la Agent Card.
- [Puerto 8003 ocupado] → constante `PORT` en `server.py`; documentado en el README.
- [Sesiones en memoria se pierden al reiniciar] → aceptable: HU6 ocurre dentro de una misma ejecución.
