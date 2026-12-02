
import asyncio

from langchain.agents import create_agent
from perito_agent.schemas import Siniestro,InformeSiniestro
from perito_agent.prompts import PERITO_SYSTEM_PROMPT
import truststore
truststore.inject_into_ssl()


class PeritoAgent:

    def __init__(self):    
        self.agent = create_agent(
            model="google_genai:gemini-3.5-flash-lite",   # con prefijo del proveedor (o un objeto llm ya creado)
            system_prompt=PERITO_SYSTEM_PROMPT,
            response_format=InformeSiniestro,                       # opcional: salida estructurada con Pydantic
        )
            # 1. Crear el LLM
        # 2. Definir el system prompt (rol de perito)
        # 3. Prepararlo para devolver InformeSiniestro (salida estructurada)


    async def valorar(self, siniestro: Siniestro) -> InformeSiniestro:
        mensaje = (
            "Valora el siguiente siniestro y elabora un informe pericial:\n"
            f"{siniestro.model_dump_json(indent=2)}"
        )

        agent_response = await self.agent.ainvoke(
            {"messages": [{"role": "user", "content": mensaje}]}
        )

        return agent_response["structured_response"]



#Prueba de que funciona la valoracion de un siniestro
if __name__ == "__main__":

    siniestro = Siniestro(
        id_siniestro=12345,
        descripcion_asegurado="El coche sufrió un accidente en la autopista, con daños en la parte delantera.",
        importe_reclamado=2500.0,
        tipo_producto="auto",
        contexto="El accidente ocurrió el 15 de marzo de 2024, alrededor de las 14:30, en la autopista A-1, cerca de Madrid. El asegurado afirma que otro vehículo invadió su carril y colisionó con su coche."
    )


    respuesta = asyncio.run(PeritoAgent().valorar(siniestro = siniestro))
    print (respuesta)