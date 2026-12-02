from a2a.types import (
    AgentCapabilities,
    AgentCard,
    AgentInterface,
    AgentSkill,
)

import uvicorn

from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.routes import (
    create_agent_card_routes,
    create_jsonrpc_routes,
)
from a2a.server.tasks import InMemoryTaskStore
from perito_agent.executor import (
    PeritoAgentExecutor
)
from starlette.applications import Starlette



HOST = "127.0.0.1"
PORT = 9999


def main() -> None:
    skill = AgentSkill(
        id="valorar_siniestro",
        name="Valorar siniestro",
        description=(
            "Valora un siniestro de auto, hogar o salud y devuelve un informe pericial "
            "con el importe estimado, los daños, una justificación y si hay indicios "
            "de fraude. Recibe un JSON con id_siniestro, descripcion_asegurado, "
            "importe_reclamado, tipo_producto y contexto."
        ),
        input_modes=["application/json"],
        output_modes=["application/json"],
        tags=["seguros", "peritaje", "siniestros", "fraude"],
        examples=[
            '{"id_siniestro": 12345, "descripcion_asegurado": "Rayón en la puerta '
            'del coche en un parking", "importe_reclamado": 450.0, '
            '"tipo_producto": "auto", "contexto": "Parking de un centro comercial, '
            'el 10 de noviembre por la tarde"}'
        ],
    )

    public_agent_card = AgentCard(
        name="Agente Perito",
        description=(
            "Perito de seguros independiente que valora siniestros y elabora "
            "informes periciales para aseguradoras."
        ),
        version="0.1.0",
        default_input_modes=["application/json"],
        default_output_modes=["application/json"],
        capabilities=AgentCapabilities(streaming=True),
        supported_interfaces=[
            AgentInterface(
                protocol_binding="JSONRPC",
                url=f"http://{HOST}:{PORT}",
                protocol_version="1.0",
            )
        ],
        skills=[skill],
    )



    # The RequestHandler processes incoming requests and manages tasks
    request_handler = DefaultRequestHandler(
        # Agent executor handles the execution of the client requests
        agent_executor=PeritoAgentExecutor(),
        # The task_store is used to store and manage tasks
        task_store=InMemoryTaskStore(),
        # Public agent card for unauthenticated users
        agent_card=public_agent_card,
    )
    # Creating the routes for the A2A server
    # These routes handle the incoming requests from the clients
    # and the outgoing responses to the clients
    routes = []

    # Create routes for the agent card
    routes.extend(create_agent_card_routes(public_agent_card))

    # Create routes for the JSONRPC protocol
    # Alternatively, you can choose GRPC or HTTP_JSON as protocol bindings
    # based on your requirements
    routes.extend(create_jsonrpc_routes(request_handler, '/'))

    # Create a web app with the defined routes
    # Here we are using Starlette, a lightweight ASGI web framework to serve the agent
    # Alternatively, you can choose FastAPI or other ASGI frameworks
    app = Starlette(routes=routes)

    # Run the app
    # Uvicorn is a production-ready ASGI HTTP server
    uvicorn.run(app, host=HOST, port=PORT)

if __name__ == "__main__":
    main()