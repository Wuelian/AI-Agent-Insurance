import json
from datetime import date
from typing import Literal

from langchain.chat_models import init_chat_model
from langchain.tools import tool
from pydantic import BaseModel, Field

from perito_agent.prompts import BAREMO

import truststore
truststore.inject_into_ssl()
from dotenv import load_dotenv

load_dotenv()

# ---------------------------------------------------------------------------
# Rutas de datos
# ---------------------------------------------------------------------------

ruta_siniestros = "./data/db/siniestros_historico.json"
ruta_peritaciones = "./data/db/peritaciones.json"
ruta_peritos = "./data/db/agenda_peritos.json"

# ---------------------------------------------------------------------------
# Esquemas y modelos
# ---------------------------------------------------------------------------


class AnalisisFotos(BaseModel):
    """Resultado del análisis (simulado) de las fotos de un siniestro."""

    elementos_danados: list[str] = Field(
        description="Elementos o piezas dañadas, solo los que se deducen de los datos. "
        "Ejemplo: ['puerta del conductor', 'retrovisor izquierdo']"
    )
    gravedad: Literal["leve", "moderada", "grave"] = Field(
        description="leve: daños superficiales (rayones, pequeños golpes). "
        "moderada: hay que reparar o sustituir alguna pieza. "
        "grave: daños estructurales o en muchos elementos."
    )
    descripcion: str = Field(
        description="Descripción breve de los daños, como si se vieran en las fotos"
    )


llm = init_chat_model(
    "gemini-3.5-flash-lite",
    temperature=0,
)

llm_analisis_fotos = llm.with_structured_output(AnalisisFotos)

# ---------------------------------------------------------------------------
# Funciones auxiliares
# ---------------------------------------------------------------------------


def guardar_json(ruta: str, datos: list) -> None:
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(datos, f, ensure_ascii=False, indent=2)


def siguiente_id_peritacion(peritaciones: list[dict]) -> str:
    """Genera el siguiente id con el formato PER-AAAA-NNNN."""
    anio = date.today().year
    numeros = [
        int(p["id_peritacion"].split("-")[-1])
        for p in peritaciones
        if p.get("id_peritacion", "").startswith(f"PER-{anio}-")
    ]
    siguiente = max(numeros, default=0) + 1
    return f"PER-{anio}-{siguiente:04d}"


def obtener_especialidad(siniestro: dict) -> str | None:
    """Devuelve la especialidad del perito (auto, hogar o salud) según el tipo de siniestro.

    Devuelve None si el tipo no está en la tabla.
    """
    tipo_a_especialidad = {
        # Auto
        "danos_propios": "auto",
        "lunas": "auto",
        "robo_vehiculo": "auto",
        # Hogar
        "danos_agua": "hogar",
        "robo": "hogar",
        "rotura_cristales": "hogar",
        "incendio": "hogar",
        "danos_electricos": "hogar",
        # Salud
        "urgencias": "salud",
        "hospitalizacion": "salud",
        "fisioterapia": "salud",
    }
    return tipo_a_especialidad.get(siniestro["tipo"])


def obtener_importe_baremo(siniestro: dict, gravedad: str):
    """Devuelve el importe en euros según el baremo de valoración de daños."""
    tipo = siniestro["tipo"]
    return BAREMO[tipo][gravedad]

# ---------------------------------------------------------------------------
# Tools
# ---------------------------------------------------------------------------


@tool(description="Asigna un perito a un siniestro dado su número.")
def asignar_perito(numero_siniestro: str):
    s = None
    with open(ruta_siniestros, "r", encoding="utf-8") as f:
        siniestros = json.load(f)
        for siniestro in siniestros:
            if siniestro["numero_siniestro"] == numero_siniestro:
                s = siniestro
    if s is None:
        return {
            "error": "siniestro_no_encontrado",
            "mensaje": f"No existe ningún siniestro con el número {numero_siniestro}.",
        }

    with open(ruta_peritaciones, "r", encoding="utf-8") as f:
        peritaciones = json.load(f)
        for peritacion in peritaciones:
            if peritacion["numero_siniestro"] == numero_siniestro:
                return {
                    "error": "siniestro_ya_peritado",
                    "mensaje": f"El siniestro con el número {numero_siniestro} ya ha sido peritado.",
                }

    especialidad = obtener_especialidad(s)
    p = None
    fecha_visita = None
    with open(ruta_peritos, "r", encoding="utf-8") as f:
        peritos = json.load(f)
        for perito in peritos:
            if especialidad in perito["especialidad"] and perito["huecos_libres"]:
                p = perito
                fecha_visita = perito["huecos_libres"].pop(0)
                break
    if p is None:
        return {
            "error": "no_hay_peritos_disponibles",
            "mensaje": f"No hay peritos disponibles para la especialidad {especialidad}.",
        }

    peritacion = {
        "id_peritacion": siguiente_id_peritacion(peritaciones),
        "numero_siniestro": numero_siniestro,
        "id_perito": p["id_perito"],
        "estado": "pendiente_visita",
        "fecha_asignacion": date.today().isoformat(),
        "fecha_visita": fecha_visita,
        "fotos": [],
        "danios_observados": None,
        "elementos_danados": [],
        "gravedad": None,
        "importe_valorado": None,
        "informe": None,
        "notas": "",
    }
    peritaciones.append(peritacion)
    guardar_json(ruta_peritaciones, peritaciones)
    guardar_json(ruta_peritos, peritos)

    return {
        "resultado": "asignada",
        **peritacion,
        "nombre_perito": p["nombre"],
    }


@tool(description="Analiza las fotos del siniestro y devuelve un análisis de los daños observados.")
def analizar_fotos(numero_siniestro: str):
    s = None
    p = None
    with open(ruta_siniestros, "r", encoding="utf-8") as f:
        siniestros = json.load(f)
        for siniestro in siniestros:
            if siniestro["numero_siniestro"] == numero_siniestro:
                s = siniestro
    if s is None:
        return {
            "error": "siniestro_no_encontrado",
            "mensaje": f"No existe ningún siniestro con el número {numero_siniestro}.",
        }

    with open(ruta_peritaciones, "r", encoding="utf-8") as f:
        peritaciones = json.load(f)
        for peritacion in peritaciones:
            if peritacion["numero_siniestro"] == numero_siniestro:
                p = peritacion
    if p is None:
        return {
            "error": "peritacion_no_encontrada",
            "mensaje": f"No existe ninguna peritación para el siniestro con el número {numero_siniestro}.",
        }

    prompt = (
        "Eres un perito de seguros. Simula el análisis de las fotos de un siniestro "
        "a partir de sus datos. Describe solo los daños que se deducen de la "
        "descripción: no añadas piezas ni daños que no aparezcan.\n\n"
        f"Tipo de siniestro: {s['tipo']}\n"
        f"Descripción del asegurado: {s['descripcion']}"
    )
    analisis = llm_analisis_fotos.invoke(prompt)

    if not p["fotos"]:
        p["fotos"] = [f"{numero_siniestro}_foto1.jpg"]  # fotos simuladas
    p["danios_observados"] = analisis.descripcion
    p["elementos_danados"] = analisis.elementos_danados
    p["gravedad"] = analisis.gravedad
    guardar_json(ruta_peritaciones, peritaciones)

    return {
        "resultado": "analizada",
        "numero_siniestro": numero_siniestro,
        "id_peritacion": p["id_peritacion"],
        "elementos_danados": analisis.elementos_danados,
        "gravedad": analisis.gravedad,
        "descripcion": analisis.descripcion,
    }


@tool (description="Valora los daños del siniestro y estima un importe razonable en euros.")
def valorar_danos(numero_siniestro: str):
    # Valorar los daños del siniestro
    s = None
    p = None
    with open(ruta_siniestros, "r", encoding="utf-8") as f:
        siniestros = json.load(f)
        for siniestro in siniestros:
            if siniestro["numero_siniestro"] == numero_siniestro:
                s = siniestro
    if s is None:
        return {
            "error": "siniestro_no_encontrado",
            "mensaje": f"No existe ningún siniestro con el número {numero_siniestro}.",
        }

    with open(ruta_peritaciones, "r", encoding="utf-8") as f:
        peritaciones = json.load(f)
        for peritacion in peritaciones:
            if peritacion["numero_siniestro"] == numero_siniestro:
                p = peritacion
    if p is None:
        return {
            "error": "peritacion_no_encontrada",
            "mensaje": f"No existe ninguna peritación para el siniestro con el número {numero_siniestro}.",
        }

    if p["gravedad"] is None:
        return {
            "error": "fotos_no_analizadas",
            "mensaje": f"No se han analizado las fotos del siniestro con el número {numero_siniestro}.",
        }
    if p["importe_valorado"] is not None:
        return {
            "error": "siniestro_ya_valorado"
        }

    importe = obtener_importe_baremo(s, p["gravedad"])
    if importe is None:
        return {
            "error": "baremo_no_encontrado",
            "mensaje": f"No se ha encontrado un baremo de valoración para el tipo de siniestro {s['tipo']} y la gravedad {p['gravedad']}.",
        }

    p["importe_valorado"] = importe
    guardar_json(ruta_peritaciones, peritaciones)

    return {
        "resultado": "el siniestro ha sido valorado con un importe de",
        "importe": importe,
        "numero_siniestro": numero_siniestro,
        "id_peritacion": p["id_peritacion"],
    }


@tool (description="Emite un informe pericial del siniestro.")
def emitir_informe(numero_siniestro: str):
    s = None
    p = None
    with open(ruta_siniestros, "r", encoding="utf-8") as f:
        siniestros = json.load(f)
        for siniestro in siniestros:
            if siniestro["numero_siniestro"] == numero_siniestro:
                s = siniestro
    if s is None:
        return {
            "error": "siniestro_no_encontrado",
            "mensaje": f"No existe ningún siniestro con el número {numero_siniestro}.",
        }

    with open(ruta_peritaciones, "r", encoding="utf-8") as f:
        peritaciones = json.load(f)
        for peritacion in peritaciones:
            if peritacion["numero_siniestro"] == numero_siniestro:
                p = peritacion
    if p is None:
        return {
            "error": "peritacion_no_encontrada",
            "mensaje": f"No existe ninguna peritación para el siniestro con el número {numero_siniestro}.",
        }

    if p.get("informe"):
        return {
            "resultado": "informe_ya_emitido",
            "id_peritacion": p["id_peritacion"],
            "informe": p["informe"],
        }
    if not p.get("danios_observados"):
        return {
            "error": "faltan_danios",
            "mensaje": f"La peritación del siniestro {numero_siniestro} no tiene daños "
            "observados. Llama antes a analizar_fotos.",
        }
    if p.get("importe_valorado") is None:
        return {
            "error": "falta_valoracion",
            "mensaje": f"La peritación del siniestro {numero_siniestro} no tiene importe "
            "valorado. Llama antes a valorar_danos.",
        }

    prompt = (
        "Eres un perito de seguros. Redacta el informe pericial de un siniestro usando "
        "ÚNICAMENTE los datos que aparecen a continuación.\n"
        "Reglas:\n"
        "- No inventes datos, piezas, causas ni cifras que no aparezcan.\n"
        "- No escribas ningún importe: la valoración se añadirá aparte.\n"
        "- Estructura: resumen del siniestro, daños observados y conclusión.\n"
        "- Tono profesional y breve (máximo 120 palabras).\n\n"
        f"Número de siniestro: {s['numero_siniestro']}\n"
        f"Número de póliza: {s['numero_poliza']}\n"
        f"Tipo de siniestro: {s['tipo']}\n"
        f"Fecha del siniestro: {s['fecha']}\n"
        f"Descripción del asegurado: {s['descripcion']}\n"
        f"Fecha de la visita pericial: {p['fecha_visita']}\n"
        f"Daños observados por el perito: {p['danios_observados']}\n"
        f"Elementos dañados: {', '.join(p.get('elementos_danados', []))}\n"
        f"Gravedad de los daños: {p.get('gravedad')}\n"
    )
    texto = llm.invoke(prompt).content

    # La cifra la añade el código, nunca el LLM
    informe = f"{texto}\n\nImporte valorado: {p['importe_valorado']:.2f} €"

    p["informe"] = informe
    p["estado"] = "informe_emitido"
    guardar_json(ruta_peritaciones, peritaciones)

    return {
        "resultado": "informe_emitido",
        "id_peritacion": p["id_peritacion"],
        "numero_siniestro": numero_siniestro,
        "informe": informe,
    }


@tool(description="Consulta la peritación de un siniestro dado su número.")
def consultar_peritacion(numero_siniestro: str):
    with open(ruta_peritaciones, "r", encoding="utf-8") as f:
        peritaciones = json.load(f)
        for peritacion in peritaciones:
            if peritacion["numero_siniestro"] == numero_siniestro:
                return peritacion

    return {
        "error": "peritacion_no_encontrada",
        "mensaje": f"No existe ninguna peritación para el siniestro con el número {numero_siniestro}.",
    }