# Tasks

## 1. Estructura y configuración

- [x] 1.1 Crear la carpeta `agente_riesgos/` con `__init__.py` vacío y verificar que `python -c "import agente_riesgos"` funciona desde la raíz
- [x] 1.2 Crear `agente_riesgos/requirements.txt` con `google-adk[a2a]` (versión mínima con `to_a2a`), `a2a-sdk`, `uvicorn`, `httpx`, `python-dotenv`, `truststore` y `pytest`, y verificar que `pip install -r agente_riesgos/requirements.txt` termina sin errores
- [x] 1.3 Crear `agente_riesgos/.env.example` con `GOOGLE_API_KEY=` sin valor y verificar con `git check-ignore agente_riesgos/.env` que el `.env` real queda ignorado

## 2. Reglas de riesgo (sin LLM)

- [x] 2.1 Crear `agente_riesgos/reglas.py` con las constantes `UMBRAL = 50` y `REGLAS` (R1 Frecuencia 40 pts / 3 previos / 365 días, R2 Importe alto 30 pts / > 3.000 €, R3 Repetición 20 pts / 180 días) y `RUTA_DATOS` calculada desde `__file__`; verificar que `RUTA_DATOS.exists()` es True al ejecutar desde otra carpeta
- [x] 2.2 Implementar `normalizar_numero()` («s-9004», «9004», «S 9004» → «S-9004»; texto sin número → None) y verificar con su test
- [x] 2.3 Implementar la función interna `evaluar(siniestro, siniestros)` con histórico de la misma póliza y fecha estrictamente anterior, R1 (≤ 365 días, cualquier tipo, ≥ 3), R2 (importe > 3.000) y R3 (mismo tipo, ≤ 180 días), motivos en orden R1-R3 con `regla`, `nombre`, `puntos` y `prueba`, y `sospechoso = puntuacion >= UMBRAL`; verificar con los tests de casos límite
- [x] 2.4 Implementar la tool `evaluar_riesgo(numero_siniestro)` con docstring (qué hace, su argumento, una llamada por número) que lee el JSON en solo lectura, normaliza el número y devuelve el resultado o `{"numero", "error"}` si no existe; verificar con los tests de la tabla
- [x] 2.5 Crear `tests/agente_riesgos/test_reglas.py` (sin `__init__.py`) con: S-9004 → SÍ/90/R1,R2,R3; S-9302 → SÍ/50/R2,R3; S-9201 → NO/30/R2; S-9102 → NO/0/sin motivos; S-0000 → error sin `sospechoso`; normalización; mismo día excluido; 365 y 180 días exactos cuentan; 3.000 € exactos no cuentan; constantes; JSON sin cambios tras evaluar. Verificar con `pytest tests/agente_riesgos` en verde

## 3. Agente conversacional

- [x] 3.1 Crear `agente_riesgos/agent.py` con `truststore`, `load_dotenv` del `.env` de la carpeta, y `root_agent` (`LlmAgent`, modelo `gemini-3.5-flash-lite`, tool única `evaluar_riesgo`) con la instrucción de D6, sin puntos, condiciones ni umbral en el texto; verificar que `python -c "from agente_riesgos.agent import root_agent"` funciona y que la instrucción no contiene «50», «3.000», «365» ni «180»
- [x] 3.2 Crear `agente_riesgos/server.py` con `to_a2a(root_agent, host="127.0.0.1", port=8003)` y uvicorn; verificar arrancando `python -m agente_riesgos.server` y que `http://127.0.0.1:8003/.well-known/agent-card.json` devuelve la Agent Card con nombre y descripción del Agente de Riesgo

## 4. Historias de usuario y evidencias

- [x] 4.1 Crear `agente_riesgos/demo_historias.py`: cliente A2A contra el puerto 8003 que envía HU1–HU7 (HU6 en dos mensajes con el mismo `contextId`) más los casos de varios números, hipótesis y coberturas, y escribe la transcripción en `agente_riesgos/evidencias.md`; verificar que el fichero se genera con el agente arrancado
- [x] 4.2 Revisar `agente_riesgos/evidencias.md` contra las specs: HU1 SÍ/90/R1-R3 con posible fraude y revisión manual; HU2 NO/0; HU3 NO/30/R2; HU4 SÍ/50/R2-R3; HU5 no existe sin SÍ/NO; HU6 pide el número y luego responde como HU1; HU7 solo evalúa riesgo de siniestros existentes; ninguna respuesta afirma fraude. Ajustar la instrucción si algo falla y regenerar

## 5. Documentación y comprobaciones finales

- [x] 5.1 Añadir al final de `README.md` una sección «Agente de Riesgo» con instalación, `.env`, arranque (`python -m agente_riesgos.server`, puerto 8003, Agent Card), tests (`pytest tests/agente_riesgos`), demo y ubicación del change y las specs (`openspec/changes/…` y, tras archivar, `openspec/specs/`); verificar que el resto del README no cambia con `git diff README.md`
- [x] 5.2 Verificar con `git status` que no hay cambios en `src/`, `perito_agent/`, `orquestador/`, `mcp_servers/`, `langgraph.json`, `requirements.txt` de la raíz, `pytest.ini`, tests existentes ni `data/`. Excepción: `langgraph.json` aparece modificado por un cambio propio del usuario (salto de línea final), ajeno a este change; no se restaura ni se incluye en sus commits
- [x] 5.3 Ejecutar `openspec validate add-agente-riesgo --strict` sin errores

## Workflow follow-up

- Commit y push del change antes de empezar la implementación (specs antes que código).
- Escribir la reflexión de media página en `agente_riesgos/REFLEXION.md` (qué aportó OpenSpec, qué se cambió al revisar, qué se haría distinto).
- Archivar el change (`openspec/changes/archive/`, specs a `openspec/specs/`), validar de nuevo y hacer commit y push.
