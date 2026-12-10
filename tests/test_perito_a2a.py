"""Prueba por A2A del Agente Perito (historias 2 y 3 en la misma conversación).

Requiere el perito arrancado: python -m perito_agent.server
"""

import asyncio

import httpx

from a2a.client import A2ACardResolver, ClientConfig, create_client
from a2a.helpers import new_text_message
from a2a.types import Role, SendMessageRequest, TaskState

PERITO_URL = "http://127.0.0.1:8001"


def texto_de_partes(parts) -> str:
    """Junta el texto de una lista de partes A2A."""
    return " ".join(p.text for p in parts if p.text)


async def enviar(client, texto: str, context_id: str | None = None) -> str:
    """Envía un mensaje con streaming, muestra cada evento y devuelve el contextId."""
    message = new_text_message(texto, role=Role.ROLE_USER)
    if context_id:
        message.context_id = context_id  # misma conversación

    print(f"\nCliente: {texto}")
    if context_id:
        print(f"  (contextId reutilizado: {context_id})")

    nuevo_context_id = context_id
    async for chunk in client.send_message(SendMessageRequest(message=message)):
        if chunk.HasField("task"):
            nuevo_context_id = chunk.task.context_id
            print(f"  [task]     estado: {TaskState.Name(chunk.task.status.state)} "
                  f"| contextId: {chunk.task.context_id}")
        elif chunk.HasField("status_update"):
            status = chunk.status_update.status
            mensaje = texto_de_partes(status.message.parts) if status.HasField("message") else ""
            print(f"  [estado]   {TaskState.Name(status.state)} {mensaje}")
        elif chunk.HasField("artifact_update"):
            print(f"  [respuesta]\n{texto_de_partes(chunk.artifact_update.artifact.parts)}")
        else:
            print("  [otro]", chunk)

    return nuevo_context_id


async def main() -> None:
    async with httpx.AsyncClient(timeout=120) as httpx_client:
        resolver = A2ACardResolver(httpx_client=httpx_client, base_url=PERITO_URL)
        agent_card = await resolver.get_agent_card()
        print(f"Conectado a: {agent_card.name} (v{agent_card.version})")
        print("Skills:", [s.name for s in agent_card.skills])

        client = await create_client(
            agent=agent_card, client_config=ClientConfig(streaming=True)
        )
        try:
            # Historia 2
            ctx = await enviar(client, "Quiero que un perito revise mi siniestro S-2026-0102")
            # Historia 3, en la misma conversación
            await enviar(client, "¿Cómo va la peritación de mi siniestro S-2026-0102?", ctx)
        finally:
            await client.close()


if __name__ == "__main__":
    asyncio.run(main())