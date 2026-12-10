"""Expone el Agente de Riesgo por A2A en el puerto 8003.

Arranque (desde la raíz del repo): python -m agente_riesgos.server
Agent Card: http://127.0.0.1:8003/.well-known/agent-card.json

No se conecta a otros agentes ni se registra en el orquestador.
"""

import uvicorn
from google.adk.a2a.utils.agent_to_a2a import to_a2a

from agente_riesgos.agent import root_agent

HOST = "127.0.0.1"
PORT = 8003

# to_a2a genera la Agent Card a partir del agente y guarda cada contextId
# de A2A como una sesión en memoria (necesario para pedir el número y seguir).
app = to_a2a(root_agent, host=HOST, port=PORT)


def main() -> None:
    uvicorn.run(app, host=HOST, port=PORT)


if __name__ == "__main__":
    main()
