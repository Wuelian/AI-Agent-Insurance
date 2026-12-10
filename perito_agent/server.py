import uvicorn
from starlette.applications import Starlette

from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.routes import create_agent_card_routes, create_jsonrpc_routes
from a2a.server.tasks import InMemoryTaskStore
from a2a.types import (
    AgentCapabilities,
    AgentCard,
    AgentInterface,
    AgentSkill,
)

from perito_agent.executor import PeritoAgentExecutor

HOST = "127.0.0.1"
PORT = 8001


def main() -> None:
    # --- Skills: lo que el orquestador lee para decidir cuándo enviarle algo ---
    skill_solicitar = AgentSkill(
        id="solicitar_peritacion",
        name="Solicitar peritación",
        description=(
            "Asigna un perito a un siniestro existente y propone fecha de visita. "
            "También valora los daños con el baremo oficial y emite el informe pericial "
            "cuando se solicita. Necesita el número de siniestro."
        ),
        input_modes=["text/plain"],
        output_modes=["text/plain"],
        tags=["seguros", "peritaje", "perito", "valoración", "informe pericial"],
        examples=[
            "Quiero que un perito revise mi siniestro S-2026-0102",
            "Valora los daños del siniestro S-2026-0102 y emite el informe",
        ],
    )

    skill_consultar = AgentSkill(
        id="consultar_peritacion",
        name="Consultar peritación",
        description=(
            "Informa del estado de la peritación de un siniestro: perito asignado, "
            "fecha de visita, valoración e informe. Necesita el número de siniestro."
        ),
        input_modes=["text/plain"],
        output_modes=["text/plain"],
        tags=["seguros", "peritaje", "estado", "consulta"],
        examples=[
            "¿Cómo va la peritación de mi siniestro S-2026-0102?",
            "¿Cuándo vendrá el perito?",
        ],
    )

    # --- Agent Card ---
    public_agent_card = AgentCard(
        name="Agente Perito",
        description=(
            "Agente perito de Seguros Horizonte: asigna peritos a siniestros, consulta "
            "el estado de las peritaciones, valora los daños con el baremo oficial y "
            "emite informes periciales. No gestiona coberturas, pólizas ni la apertura "
            "de siniestros."
        ),
        version="0.2.0",
        default_input_modes=["text/plain"],
        default_output_modes=["text/plain"],
        capabilities=AgentCapabilities(streaming=True),
        supported_interfaces=[
            AgentInterface(
                protocol_binding="JSONRPC",
                url=f"http://{HOST}:{PORT}",
                protocol_version="1.0",
            )
        ],
        skills=[skill_solicitar, skill_consultar],
    )

    # --- Servidor A2A ---
    request_handler = DefaultRequestHandler(
        agent_executor=PeritoAgentExecutor(),
        task_store=InMemoryTaskStore(),
        agent_card=public_agent_card,
    )

    routes = []
    routes.extend(create_agent_card_routes(public_agent_card))  # /.well-known/agent-card.json
    routes.extend(create_jsonrpc_routes(request_handler, "/"))  # endpoint JSON-RPC

    app = Starlette(routes=routes)
    uvicorn.run(app, host=HOST, port=PORT)


if __name__ == "__main__":
    main()