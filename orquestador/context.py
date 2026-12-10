from a2a.types import Part


def construir_mensaje(ctx, nombre_agente, convertidor):
    """Devuelve (partes del mensaje, context_id) para el agente remoto."""

    # 1. La pregunta del cliente: ADK la guarda en el contexto de la ejecución.
    pregunta = ctx.user_content.parts[0].text

    # 2. El contextId de ese agente, si ya hablamos con él, para que recuerde la conversación.
    context_id = None
    for evento in reversed(ctx.session.events):
        if evento.author == nombre_agente and evento.custom_metadata:
            context_id = evento.custom_metadata.get("a2a:context_id")
            break

    return [Part(text=pregunta)], context_id