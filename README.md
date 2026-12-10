# AI-Agent-asegur-ia-langgraph-agent

## Agente de Riesgo

Agente que responde **SÍ** o **NO** a «¿es sospechoso el siniestro S-XXXX?», con la puntuación y las reglas de riesgo cumplidas. La decisión la toma código Python (`agente_riesgos/reglas.py`: reglas R1–R3 y umbral de 50 puntos); el LLM (Gemini, con Google ADK) solo entiende la pregunta y redacta la respuesta. Lee `data/db/siniestros_riesgo.json` en solo lectura y no se conecta a otros agentes.

### Instalación

Desde la raíz del repo, con su propio entorno virtual:

```powershell
python -m venv agente_riesgos/.venv
agente_riesgos/.venv/Scripts/activate
pip install -r agente_riesgos/requirements.txt
```

Copiar `agente_riesgos/.env.example` a `agente_riesgos/.env` y rellenar `GOOGLE_API_KEY` (el `.env` está ignorado por Git).

### Arranque (A2A, puerto 8003)

```powershell
python -m agente_riesgos.server
```

- Agent Card: <http://127.0.0.1:8003/.well-known/agent-card.json>
- Endpoint JSON-RPC: `http://127.0.0.1:8003/`

### Tests y demo

```powershell
pytest tests/agente_riesgos              # reglas sin LLM
python -m agente_riesgos.demo_historias  # con el agente arrancado: HU1–HU7 por A2A
```

La demo guarda la transcripción en `agente_riesgos/evidencias.md`. Espera unos segundos entre mensajes para no superar la cuota por minuto del plan gratuito de Gemini.

### Change y specs (OpenSpec)

- Change: `openspec/changes/add-agente-riesgo/` (`proposal.md`, `design.md`, `tasks.md` y `specs/`); una vez archivado, en `openspec/changes/archive/`.
- Specs: `evaluacion-riesgo` y `atencion-consultas`, en `openspec/changes/add-agente-riesgo/specs/` y, tras archivar, en `openspec/specs/`.
- Validación: `openspec validate add-agente-riesgo --strict`.
