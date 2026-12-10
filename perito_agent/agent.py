import asyncio

import truststore
truststore.inject_into_ssl()

from langchain.agents import create_agent
from langgraph.checkpoint.memory import InMemorySaver

from perito_agent.prompts import PERITO_SYSTEM_PROMPT
from perito_agent.tools import TOOLS


class PeritoAgent:

    def __init__(self):
        self.agent = create_agent(
            model="google_genai:gemini-3.5-flash-lite",
            system_prompt=PERITO_SYSTEM_PROMPT,
            tools=TOOLS,
            checkpointer=InMemorySaver(),  # memoria de la conversación por thread_id
        )

    async def responder(self, texto: str, thread_id: str) -> str:
        """Envía el mensaje del cliente al agente y devuelve su respuesta en texto."""
        respuesta = await self.agent.ainvoke(
            {"messages": [{"role": "user", "content": texto}]},
            config={"configurable": {"thread_id": thread_id}},
        )
        return respuesta["messages"][-1].text


# Prueba del agente (sin A2A): historias 2 y 3 en la misma conversación
if __name__ == "__main__":

    async def main():
        agente = PeritoAgent()
        thread_id = "prueba-1"

        for mensaje in [
            "Quiero que un perito revise mi siniestro S-2026-0102",   # historia 2
            "¿Cómo va la peritación de mi siniestro S-2026-0102?",    # historia 3
        ]:
            print(f"\nCliente: {mensaje}")
            print(f"Perito: {await agente.responder(mensaje, thread_id)}")

    asyncio.run(main())