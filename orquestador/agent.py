"""Orquestador de Seguros Horizonte (ADK).

Solo enruta: lee las Agent Cards de AsegurIA y del Agente Perito y envía cada
petición por A2A al agente que corresponde. No tiene tools de negocio.
"""

import truststore

truststore.inject_into_ssl()  # certificados de la red de la empresa

from google.adk.agents.llm_agent import Agent
from google.adk.agents.remote_a2a_agent import RemoteA2aAgent
from orquestador.context import construir_mensaje


from google.adk.events import Event
from google.genai import types


class AgenteRemoto(RemoteA2aAgent):
    """RemoteA2aAgent que, si el agente no responde, avisa al cliente en vez de mostrar el error técnico."""

    async def _run_async_impl(self, ctx):
        async for evento in super()._run_async_impl(ctx):
            if evento.error_message:
                print(f"[{self.name}] no disponible: {evento.error_message}")
                yield Event(
                    author=self.name,
                    invocation_id=ctx.invocation_id,
                    branch=ctx.branch,
                    content=types.Content(
                        role="model",
                        parts=[types.Part(text=(
                            "Lo siento, ahora mismo el servicio de peritaciones no está disponible. "
                            "Por favor, inténtalo de nuevo en unos minutos."
                            if self.name == "agente_perito" else
                            "Lo siento, ahora mismo el servicio de pólizas y siniestros no está disponible. "
                            "Por favor, inténtalo de nuevo en unos minutos."
                        ))],
                    ),
                )
            else:
                yield evento

# ---------------------------------------------------------------------------
# Agentes remotos (A2A)
# ---------------------------------------------------------------------------

ASEGURIA_CARD_URL = (
    "http://127.0.0.1:2024/.well-known/agent-card.json"
    "?assistant_id=ecb7ab45-a752-5d25-915b-5ddfe2706fe1"
)
PERITO_CARD_URL = "http://127.0.0.1:8001/.well-known/agent-card.json"

aseguria = AgenteRemoto(
    name="asegur_ia",
    description=(
        "Agente de atención al asegurado de Seguros Horizonte. Responde dudas sobre "
        "coberturas, exclusiones y condiciones de las pólizas (auto, hogar y salud), "
        "consulta pólizas y siniestros, y abre siniestros nuevos."
    ),
    agent_card=ASEGURIA_CARD_URL,
    context_builder=construir_mensaje,

)

perito = AgenteRemoto(
    name="agente_perito",
    description=(
        "Agente perito de Seguros Horizonte. Asigna un perito a un siniestro ya "
        "existente y propone fecha de visita, informa del estado de una peritación "
        "(por ejemplo, cuándo vendrá el perito), valora los daños con el baremo y "
        "emite el informe pericial."
    ),
    agent_card=PERITO_CARD_URL,
    context_builder=construir_mensaje,
)

# ---------------------------------------------------------------------------
# Orquestador
# ---------------------------------------------------------------------------

INSTRUCCIONES_ORQUESTADOR = """
Eres el asistente de atención al cliente de Seguros Horizonte. Tu único trabajo es
ENRUTAR cada mensaje del cliente al agente especialista adecuado. Nunca respondes
tú sobre seguros: lo hacen los especialistas.

Agentes disponibles:
- asegur_ia: coberturas, condiciones y exclusiones de pólizas, consulta de pólizas
  y siniestros, y apertura de siniestros nuevos.
- agente_perito: peritaciones de un siniestro existente: asignar perito, fecha de
  visita, estado de la peritación, valoración de daños e informe pericial.

Reglas:
1. Si el mensaje trata sobre pólizas, coberturas o abrir un siniestro, transfiere
   a asegur_ia.
2. Si trata sobre peritos, peritaciones, visitas, valoración de daños o informes
   periciales, transfiere a agente_perito.
3. Si el cliente responde a una pregunta que le ha hecho un especialista (por
   ejemplo, le da un dato que le faltaba), transfiere de nuevo a ESE MISMO
   especialista.
4. Si en la conversación ya aparece un número de siniestro y el cliente pregunta
   por su peritación, inclúyelo al transferir: el cliente no tiene que repetirlo.
5. Si el mensaje no tiene que ver con seguros (por ejemplo, el tiempo, deportes o
   noticias), responde tú que solo puedes ayudar con temas de Seguros Horizonte y
   NO transfieras a ningún agente.
6. Si un agente no responde o da un error, informa al cliente de que ese servicio
   no está disponible en este momento. Nunca inventes la respuesta.

Responde siempre en español.
"""

root_agent = Agent(
    name="orquestador",
    model="gemini-3.5-flash-lite",
    description="Orquestador que enruta las peticiones a AsegurIA o al Agente Perito.",
    instruction=INSTRUCCIONES_ORQUESTADOR,
    sub_agents=[aseguria, perito],
)



