import asyncio
import json

import httpx

from a2a.client import A2ACardResolver, ClientConfig, create_client
from a2a.helpers import new_text_message
from a2a.types import Role, SendMessageRequest

PERITO_URL = "http://127.0.0.1:9999"

# Datos de prueba: un caso normal y uno que debería salir sospechoso
SINIESTRO_NORMAL = {
    "id_siniestro": 12345,
    "descripcion_asegurado": "Rayón en la puerta del coche en un parking",
    "importe_reclamado": 450.0,
    "tipo_producto": "auto",
    "contexto": "Parking de un centro comercial, el 10 de noviembre por la tarde",
}

SINIESTRO_SOSPECHOSO = {
    "id_siniestro": 12346,
    "descripcion_asegurado": "Rayón pequeño en la puerta del coche en un parking",
    "importe_reclamado": 8000.0,
    "tipo_producto": "auto",
    "contexto": "No recuerda la fecha ni el parking donde ocurrió",
}


async def enviar_siniestro(client, siniestro: dict) -> None:
    # 1. Convertir el siniestro a texto JSON y meterlo en un mensaje A2A
    texto = json.dumps(siniestro, ensure_ascii=False)
    message = new_text_message(texto, role=Role.ROLE_USER)
    request = SendMessageRequest(message=message)

    # 2. Enviar y mostrar cada evento que llega (estados y Artifact)
    print(f"\n=== Siniestro {siniestro['id_siniestro']} ===")
    async for chunk in client.send_message(request):
        print(chunk)


async def main() -> None:
    async with httpx.AsyncClient(timeout=60) as httpx_client:
        # 3. Descubrir al perito: leer su Agent Card
        resolver = A2ACardResolver(httpx_client=httpx_client, base_url=PERITO_URL)
        agent_card = await resolver.get_agent_card()
        print(f"Conectado a: {agent_card.name} (v{agent_card.version})")

        # 4. Crear el cliente A2A a partir de la card (con streaming)
        client = await create_client(
            agent=agent_card,
            client_config=ClientConfig(streaming=True),
        )

        try:
            await enviar_siniestro(client, SINIESTRO_NORMAL)
            await enviar_siniestro(client, SINIESTRO_SOSPECHOSO)
        finally:
            await client.close()


if __name__ == "__main__":
    asyncio.run(main())