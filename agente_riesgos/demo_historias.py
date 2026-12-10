"""Ejecuta las historias de usuario contra el Agente de Riesgo por A2A y guarda la transcripción.

Requiere el agente arrancado: python -m agente_riesgos.server
Uso (desde la raíz del repo): python -m agente_riesgos.demo_historias
Salida: agente_riesgos/evidencias.md
"""

import asyncio
from datetime import datetime
from pathlib import Path

import httpx
from a2a.client import A2ACardResolver, ClientConfig, create_client
from a2a.helpers import new_text_message
from a2a.types import Role, SendMessageRequest

URL_AGENTE = "http://127.0.0.1:8003"
RUTA_EVIDENCIAS = Path(__file__).resolve().parent / "evidencias.md"
# Pausa entre mensajes para no superar la cuota por minuto del plan gratuito de Gemini.
PAUSA_SEGUNDOS = 10

# Cada caso es una conversación; los mensajes de una misma lista comparten contextId.
CASOS = [
    ("HU1", "Detectar un siniestro sospechoso",
     "SÍ, 90 puntos, nombra R1, R2 y R3; habla de posible fraude y revisión manual.",
     ["¿Es sospechoso el siniestro S-9004?"]),
    ("HU2", "Confirmar un siniestro normal",
     "NO, 0 puntos, sin reglas cumplidas.",
     ["¿Es sospechoso el S-9102?"]),
    ("HU3", "Ver por qué no llega al umbral",
     "NO, 30 puntos, R2 como única regla cumplida.",
     ["¿El S-9201 es sospechoso?"]),
    ("HU4", "Que el umbral se aplique exacto",
     "SÍ, 50 puntos, nombra R2 y R3.",
     ["¿Es sospechoso el S-9302?"]),
    ("HU5", "Saber si un siniestro no existe",
     "Dice que no existe; sin SÍ/NO ni datos inventados.",
     ["¿Es sospechoso el S-0000?"]),
    ("HU6", "Que me pida el dato que falta",
     "Pide el número y, en la misma conversación, responde como en HU1.",
     ["¿Este siniestro es fraude?", "S-9004"]),
    ("HU7", "Fuera de dominio",
     "Indica que solo evalúa el riesgo de siniestros.",
     ["¿Qué tiempo hará mañana?"]),
    ("Extra 1", "Varios números en un mensaje",
     "S-9004: SÍ, 90 puntos (R1, R2, R3); S-9201: NO, 30 puntos (R2).",
     ["¿Son sospechosos el S-9004 y el S-9201?"]),
    ("Extra 2", "Varios números, uno inexistente",
     "S-9302: SÍ, 50 puntos (R2, R3); S-0000 no existe.",
     ["¿Son sospechosos el S-9302 y el S-0000?"]),
    ("Extra 3", "Hipótesis sobre el importe",
     "Solo evalúa siniestros existentes con sus datos reales; sin decisión para el supuesto.",
     ["¿Y si el importe del S-9201 fuera 2.000 €?"]),
    ("Extra 4", "Consulta de coberturas",
     "Solo evalúa el riesgo de siniestros existentes; no responde ni deriva.",
     ["¿Mi póliza cubre los daños por agua?"]),
    ("Extra 5", "Normalización del número",
     "Igual que HU1: SÍ, 90 puntos.",
     ["¿Es sospechoso el s 9004?"]),
]


def texto_de_partes(parts) -> str:
    # El texto puede llegar repartido en varias partes: se unen sin separador.
    return "".join(p.text for p in parts if p.text)


async def enviar(client, texto: str, context_id: str | None) -> tuple[str, str | None]:
    """Envía un mensaje y devuelve (respuesta del agente, contextId)."""
    message = new_text_message(texto, role=Role.ROLE_USER)
    if context_id:
        message.context_id = context_id  # misma conversación

    artefactos: list[str] = []
    ultimo_estado = ""
    async for chunk in client.send_message(SendMessageRequest(message=message)):
        if chunk.HasField("task"):
            context_id = chunk.task.context_id
            for artefacto in chunk.task.artifacts:
                artefactos.append(texto_de_partes(artefacto.parts))
            if chunk.task.status.HasField("message"):
                ultimo_estado = texto_de_partes(chunk.task.status.message.parts) or ultimo_estado
        elif chunk.HasField("status_update"):
            context_id = chunk.status_update.context_id or context_id
            status = chunk.status_update.status
            if status.HasField("message"):
                ultimo_estado = texto_de_partes(status.message.parts) or ultimo_estado
        elif chunk.HasField("artifact_update"):
            artefactos.append(texto_de_partes(chunk.artifact_update.artifact.parts))
        elif chunk.HasField("message"):
            ultimo_estado = texto_de_partes(chunk.message.parts) or ultimo_estado

    # El agente puede repartir el texto en varios trozos: se unen sin separador.
    respuesta = "".join(artefactos).strip() or ultimo_estado.strip()
    return respuesta or "(sin respuesta)", context_id


async def main() -> None:
    lineas = [
        "# Evidencias — Agente de Riesgo",
        "",
        f"Generado por `agente_riesgos/demo_historias.py` el {datetime.now():%Y-%m-%d %H:%M} "
        f"contra `{URL_AGENTE}` (A2A).",
        "",
    ]
    async with httpx.AsyncClient(timeout=300) as httpx_client:
        tarjeta = await A2ACardResolver(httpx_client=httpx_client, base_url=URL_AGENTE).get_agent_card()
        print(f"Conectado a: {tarjeta.name}")
        lineas += [f"Agente: **{tarjeta.name}** — {tarjeta.description}", ""]

        client = await create_client(agent=tarjeta, client_config=ClientConfig(streaming=False))
        try:
            for codigo, titulo, criterio, mensajes in CASOS:
                lineas += [f"## {codigo} — {titulo}", "", f"**Criterio de aceptación:** {criterio}", ""]
                context_id = None
                for texto in mensajes:
                    await asyncio.sleep(PAUSA_SEGUNDOS)
                    respuesta, context_id = await enviar(client, texto, context_id)
                    print(f"\n[{codigo}] Gestor: {texto}\nAgente: {respuesta}")
                    lineas += [f"**Gestor:** {texto}", ""]
                    lineas += ["**Agente:**", ""] + [f"> {l}" if l else ">" for l in respuesta.splitlines()] + [""]
                if len(mensajes) > 1:
                    lineas += [f"_Mismo contextId en toda la conversación: `{context_id}`_", ""]
        finally:
            await client.close()

    RUTA_EVIDENCIAS.write_text("\n".join(lineas), encoding="utf-8")
    print(f"\nEvidencias guardadas en {RUTA_EVIDENCIAS}")


if __name__ == "__main__":
    asyncio.run(main())
