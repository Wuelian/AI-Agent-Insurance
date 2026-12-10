"""Pruebas de las reglas del Agente de Riesgo, sin LLM.

Ejecutar solo esta carpeta: pytest tests/agente_riesgos
"""

import hashlib

import pytest

from agente_riesgos.reglas import (
    REGLAS,
    RUTA_DATOS,
    UMBRAL,
    evaluar,
    evaluar_riesgo,
    normalizar_numero,
)


def reglas_de(resultado: dict) -> list[str]:
    return [m["regla"] for m in resultado["motivos"]]


def puntos_de(resultado: dict) -> dict:
    return {m["regla"]: m["puntos"] for m in resultado["motivos"]}


# --- Constantes -------------------------------------------------------------

def test_constantes():
    assert UMBRAL == 50
    assert REGLAS["R1"]["puntos"] == 40
    assert REGLAS["R2"]["puntos"] == 30
    assert REGLAS["R3"]["puntos"] == 20


def test_ruta_datos_existe():
    assert RUTA_DATOS.exists()
    assert RUTA_DATOS.name == "siniestros_riesgo.json"


# --- Tabla de resultados esperados (HU1–HU4) --------------------------------

def test_s9004_si_90_r1_r2_r3():
    r = evaluar_riesgo("S-9004")
    assert r["sospechoso"] is True
    assert r["puntuacion"] == 90
    assert reglas_de(r) == ["R1", "R2", "R3"]
    assert puntos_de(r) == {"R1": 40, "R2": 30, "R3": 20}
    pruebas = [m["prueba"] for m in r["motivos"]]
    assert "3 siniestros previos" in pruebas[0]
    assert "4.200 €" in pruebas[1]
    assert "S-9003" in pruebas[2] and "daños por agua" in pruebas[2]


def test_s9302_si_50_r2_r3():
    r = evaluar_riesgo("S-9302")
    assert r["sospechoso"] is True
    assert r["puntuacion"] == 50
    assert reglas_de(r) == ["R2", "R3"]
    assert "3.200 €" in r["motivos"][0]["prueba"]
    assert "S-9301" in r["motivos"][1]["prueba"] and "robo" in r["motivos"][1]["prueba"]


def test_s9201_no_30_r2():
    r = evaluar_riesgo("S-9201")
    assert r["sospechoso"] is False
    assert r["puntuacion"] == 30
    assert reglas_de(r) == ["R2"]
    assert "3.500 €" in r["motivos"][0]["prueba"]


def test_s9102_no_0_sin_motivos():
    r = evaluar_riesgo("S-9102")
    assert r["sospechoso"] is False
    assert r["puntuacion"] == 0
    assert r["motivos"] == []


# --- Siniestro inexistente (HU5) --------------------------------------------

@pytest.mark.parametrize("entrada", ["S-0000", "abc", ""])
def test_inexistente_devuelve_error_sin_decision(entrada):
    r = evaluar_riesgo(entrada)
    assert "error" in r
    assert "no existe" in r["error"]
    for clave in ("sospechoso", "puntuacion", "motivos"):
        assert clave not in r


# --- Normalización ----------------------------------------------------------

@pytest.mark.parametrize("entrada", ["S-9004", "s-9004", "9004", "S 9004", " S9004 "])
def test_normalizar_numero(entrada):
    assert normalizar_numero(entrada) == "S-9004"


@pytest.mark.parametrize("entrada", ["", "siniestro", "P-90001", None])
def test_normalizar_numero_invalido(entrada):
    assert normalizar_numero(entrada) is None


@pytest.mark.parametrize("entrada", ["s-9004", "9004", "S 9004"])
def test_evaluar_riesgo_con_variantes(entrada):
    r = evaluar_riesgo(entrada)
    assert r["numero"] == "S-9004"
    assert r["sospechoso"] is True
    assert r["puntuacion"] == 90


# --- Casos límite con datos en memoria --------------------------------------

def sin(numero, fecha, tipo="robo", importe=100, poliza="P-1"):
    return {"numero": numero, "poliza": poliza, "fecha": fecha, "tipo": tipo, "importe": importe}


def test_mismo_dia_no_cuenta():
    evaluado = sin("S-4", "2026-06-01")
    datos = [
        sin("S-1", "2026-03-01", tipo="lunas"),
        sin("S-2", "2026-04-01", tipo="lunas"),
        sin("S-3", "2026-06-01"),  # mismo día y mismo tipo: no cuenta ni para R1 ni para R3
        evaluado,
    ]
    r = evaluar(evaluado, datos)
    assert r["motivos"] == []
    assert r["puntuacion"] == 0


def test_r1_365_dias_exactos_cuenta():
    evaluado = sin("S-4", "2026-06-01")
    datos = [
        sin("S-1", "2025-06-01", tipo="lunas"),  # exactamente 365 días antes
        sin("S-2", "2025-12-01", tipo="lunas"),
        sin("S-3", "2026-01-01", tipo="lunas"),
        evaluado,
    ]
    r = evaluar(evaluado, datos)
    assert reglas_de(r) == ["R1"]
    assert r["puntuacion"] == 40
    assert r["sospechoso"] is False


def test_r1_366_dias_no_cuenta():
    evaluado = sin("S-4", "2026-06-01")
    datos = [
        sin("S-1", "2025-05-31", tipo="lunas"),  # 366 días antes
        sin("S-2", "2025-12-01", tipo="lunas"),
        sin("S-3", "2026-01-01", tipo="lunas"),
        evaluado,
    ]
    assert evaluar(evaluado, datos)["motivos"] == []


def test_r1_no_cuenta_otras_polizas():
    evaluado = sin("S-4", "2026-06-01")
    datos = [
        sin("S-1", "2026-01-01", tipo="lunas", poliza="P-2"),
        sin("S-2", "2026-02-01", tipo="lunas", poliza="P-2"),
        sin("S-3", "2026-03-01", tipo="lunas", poliza="P-2"),
        evaluado,
    ]
    assert evaluar(evaluado, datos)["motivos"] == []


def test_r3_180_dias_exactos_cuenta():
    evaluado = sin("S-2", "2026-06-30")
    datos = [sin("S-1", "2026-01-01"), evaluado]  # exactamente 180 días antes, mismo tipo
    r = evaluar(evaluado, datos)
    assert reglas_de(r) == ["R3"]
    assert "S-1" in r["motivos"][0]["prueba"]


def test_r3_181_dias_no_cuenta():
    evaluado = sin("S-2", "2026-07-01")
    datos = [sin("S-1", "2026-01-01"), evaluado]  # 181 días antes
    assert evaluar(evaluado, datos)["motivos"] == []


def test_r2_3000_exactos_no_cuenta():
    evaluado = sin("S-1", "2026-06-01", importe=3000)
    assert evaluar(evaluado, [evaluado])["motivos"] == []


def test_r2_por_encima_de_3000_cuenta():
    evaluado = sin("S-1", "2026-06-01", importe=3000.01)
    assert reglas_de(evaluar(evaluado, [evaluado])) == ["R2"]


def test_umbral_exacto_es_si():
    evaluado = sin("S-2", "2026-06-01", importe=3500)
    datos = [sin("S-1", "2026-05-01"), evaluado]  # R2 (30) + R3 (20) = 50
    r = evaluar(evaluado, datos)
    assert r["puntuacion"] == UMBRAL
    assert r["sospechoso"] is True


# --- Solo lectura -----------------------------------------------------------

def test_json_sin_cambios_tras_evaluar():
    antes = hashlib.sha256(RUTA_DATOS.read_bytes()).hexdigest()
    for numero in ("S-9004", "S-9302", "S-9201", "S-9102", "S-0000"):
        evaluar_riesgo(numero)
    assert hashlib.sha256(RUTA_DATOS.read_bytes()).hexdigest() == antes


# --- Docstring de la tool ---------------------------------------------------

def test_docstring_de_la_tool():
    doc = evaluar_riesgo.__doc__
    assert doc and "numero_siniestro" in doc
