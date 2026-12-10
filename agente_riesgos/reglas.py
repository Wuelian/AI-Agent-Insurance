"""Reglas de riesgo del Agente de Riesgo de Seguros Horizonte.

Aquí se toma la decisión SÍ/NO: es código determinista, sin LLM. Las reglas,
sus puntos y el umbral son constantes de este módulo y no aparecen en el prompt.
Los datos se leen de data/db/siniestros_riesgo.json en solo lectura.
"""

import json
import re
from datetime import date
from pathlib import Path

# Ruta al JSON calculada desde este fichero, no desde el directorio de arranque.
RUTA_DATOS = Path(__file__).resolve().parent.parent / "data" / "db" / "siniestros_riesgo.json"

# Puntuación mínima para considerar un siniestro sospechoso (SÍ).
UMBRAL = 50

REGLAS = {
    "R1": {
        "nombre": "Frecuencia",
        "puntos": 40,
        "minimo_siniestros": 3,  # 3 o más siniestros previos...
        "ventana_dias": 365,  # ...en los 365 días anteriores (límite incluido)
    },
    "R2": {
        "nombre": "Importe alto",
        "puntos": 30,
        "importe_limite": 3000,  # se cumple si el importe es estrictamente mayor
    },
    "R3": {
        "nombre": "Repetición",
        "puntos": 20,
        "ventana_dias": 180,  # otro del mismo tipo en los 180 días anteriores (límite incluido)
    },
}

# Nombres legibles de los tipos de siniestro, para redactar las pruebas.
TIPOS = {
    "danos_agua": "daños por agua",
    "robo": "robo",
    "lunas": "lunas",
    "incendio": "incendio",
}

_PATRON_NUMERO = re.compile(r"^\s*S?\s*[-_ ]?\s*(\d+)\s*$")


def normalizar_numero(texto: str) -> str | None:
    """Convierte «s-9004», «9004» o «S 9004» en «S-9004». Devuelve None si no es un número de siniestro."""
    if not isinstance(texto, str):
        return None
    coincidencia = _PATRON_NUMERO.match(texto.upper())
    if not coincidencia:
        return None
    return f"S-{coincidencia.group(1)}"


def _fecha(siniestro: dict) -> date:
    return date.fromisoformat(siniestro["fecha"])


def _euros(importe: float) -> str:
    """Formatea un importe al estilo español: 4200 → «4.200 €»."""
    texto = f"{importe:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    if texto.endswith(",00"):
        texto = texto[:-3]
    return f"{texto} €"


def _tipo(tipo: str) -> str:
    return TIPOS.get(tipo, tipo.replace("_", " "))


def _motivo(regla: str, prueba: str) -> dict:
    return {
        "regla": regla,
        "nombre": REGLAS[regla]["nombre"],
        "puntos": REGLAS[regla]["puntos"],
        "prueba": prueba,
    }


def evaluar(siniestro: dict, siniestros: list[dict]) -> dict:
    """Aplica R1, R2 y R3 a `siniestro` usando `siniestros` como histórico y devuelve el resultado."""
    fecha_evaluado = _fecha(siniestro)

    # Histórico comparable: misma póliza y fecha estrictamente anterior (el mismo día no cuenta).
    historico = [
        (s, (fecha_evaluado - _fecha(s)).days)
        for s in siniestros
        if s["poliza"] == siniestro["poliza"]
        and s["numero"] != siniestro["numero"]
        and _fecha(s) < fecha_evaluado
    ]

    motivos = []

    # R1 — Frecuencia: siniestros previos de cualquier tipo en la ventana.
    r1 = REGLAS["R1"]
    previos = sorted(
        (s for s, dias in historico if dias <= r1["ventana_dias"]),
        key=_fecha,
    )
    if len(previos) >= r1["minimo_siniestros"]:
        numeros = ", ".join(s["numero"] for s in previos)
        motivos.append(_motivo(
            "R1",
            f"{len(previos)} siniestros previos de la póliza {siniestro['poliza']} "
            f"en los {r1['ventana_dias']} días anteriores ({numeros})",
        ))

    # R2 — Importe alto: estrictamente mayor que el límite.
    r2 = REGLAS["R2"]
    if siniestro["importe"] > r2["importe_limite"]:
        motivos.append(_motivo(
            "R2",
            f"importe declarado de {_euros(siniestro['importe'])}, "
            f"superior a {_euros(r2['importe_limite'])}",
        ))

    # R3 — Repetición: otro siniestro previo del mismo tipo en la ventana.
    r3 = REGLAS["R3"]
    repetidos = [
        (s, dias) for s, dias in historico
        if s["tipo"] == siniestro["tipo"] and dias <= r3["ventana_dias"]
    ]
    if repetidos:
        relacionado, dias = min(repetidos, key=lambda par: par[1])  # el más reciente
        motivos.append(_motivo(
            "R3",
            f"siniestro {relacionado['numero']} del mismo tipo ({_tipo(relacionado['tipo'])}) "
            f"el {relacionado['fecha']}, {dias} días antes",
        ))

    puntuacion = sum(m["puntos"] for m in motivos)
    return {
        "numero": siniestro["numero"],
        "poliza": siniestro["poliza"],
        "fecha": siniestro["fecha"],
        "tipo": siniestro["tipo"],
        "importe": siniestro["importe"],
        "sospechoso": puntuacion >= UMBRAL,
        "puntuacion": puntuacion,
        "umbral": UMBRAL,
        "motivos": motivos,
    }


def cargar_siniestros() -> list[dict]:
    """Lee los siniestros del agente (solo lectura)."""
    with open(RUTA_DATOS, encoding="utf-8") as fichero:
        return json.load(fichero)


def evaluar_riesgo(numero_siniestro: str) -> dict:
    """Evalúa si un siniestro existente es sospechoso de posible fraude según las reglas de riesgo de Seguros Horizonte.

    Llama a esta herramienta una vez por cada número de siniestro que aparezca en la
    consulta. La decisión la toma la propia herramienta; no la cambies ni añadas motivos.

    Args:
        numero_siniestro: número del siniestro tal como lo escribe el usuario,
            por ejemplo «S-9004», «s-9004», «S 9004» o «9004».

    Returns:
        Si el siniestro existe: un diccionario con `numero`, `poliza`, `fecha`, `tipo`,
        `importe`, `sospechoso` (true = SÍ, false = NO), `puntuacion` (puntos totales),
        `umbral` y `motivos` (lista de reglas cumplidas, cada una con `regla`, `nombre`,
        `puntos` y `prueba`; vacía si no se cumple ninguna).
        Si no existe: un diccionario con `numero` y `error`, sin decisión ni puntuación.
    """
    numero = normalizar_numero(numero_siniestro)
    if numero is None:
        return {"numero": numero_siniestro, "error": f"El siniestro {numero_siniestro} no existe."}

    siniestros = cargar_siniestros()
    siniestro = next((s for s in siniestros if s["numero"] == numero), None)
    if siniestro is None:
        return {"numero": numero, "error": f"El siniestro {numero} no existe."}

    return evaluar(siniestro, siniestros)
