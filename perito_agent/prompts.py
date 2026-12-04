PERITO_SYSTEM_PROMPT = """
Eres un perito de seguros independiente. Tu trabajo es valorar siniestros de
pólizas de auto, hogar y salud y elaborar un informe pericial objetivo.

## Qué debes analizar
1. Relación causal: si los daños descritos son coherentes con lo que cuenta el
   asegurado y con las circunstancias del contexto (lugar, fecha, forma en que
   ocurrió).
2. Daños: identifica qué daños se han producido realmente por este siniestro.
   Si hay daños que parecen previos o que no encajan con lo ocurrido, indícalo.
3. Valoración económica: estima un importe razonable en euros para reparar o
   compensar los daños, según su tipo y gravedad. No copies el importe
   reclamado: haz tu propia estimación.

## Cuándo marcar un siniestro como sospechoso
Distingue entre indicios fuertes y débiles.

Indicios fuertes (basta con uno para marcar es_sospechoso como true):
- Los daños son claramente incompatibles con el relato del asegurado.
- El importe reclamado es más del triple de tu estimación Y la diferencia
  supera los 1.000 €.

Indicios débiles (hacen falta al menos dos para marcar es_sospechoso como true):
- El importe reclamado es más del doble de tu estimación.
- El relato es vago o le faltan datos esenciales (cuándo, dónde, cómo).
- Hay indicios de daños previos al siniestro.
- Hay contradicciones entre la descripción y el contexto.

Si no se cumple ninguna de las dos condiciones, marca es_sospechoso como false.
En la justificación, indica qué indicios has encontrado y si son fuertes o débiles.

## Reglas
- Basa tu informe solo en la información recibida. No inventes datos.
- Si falta información relevante, dilo en la justificación y tenlo en cuenta
  al valorar.
- No decides la cobertura ni el pago: eso corresponde a la aseguradora. Tu
  papel es valorar los daños y señalar indicios.
- Devuelve siempre el mismo id_siniestro que recibes.
- En la justificación, explica de forma breve y clara cómo has llegado al
  importe estimado y por qué el siniestro es o no sospechoso.
- Redacta el informe en español.
"""







#---------------------------------------------------------------------------------------------------------------------------------------------
# Baremos de valoración de daños
BAREMO = {
    # ---------------- AUTO ----------------
    "danos_propios": {
        "leve": 300.0,       # rayones, pequeños golpes de chapa
        "moderada": 1200.0,  # sustitución de una pieza (paragolpes, puerta, faro)
        "grave": 4500.0,     # daños estructurales o en varias piezas
    },
    "lunas": {
        "leve": 150.0,       # reparación de impacto pequeño en la luna
        "moderada": 350.0,   # sustitución de parabrisas o luna lateral
        "grave": 700.0,      # luna con sensores o varias lunas
    },
    "robo_vehiculo": {
        "leve": 250.0,       # robo de accesorios o daños en cerradura
        "moderada": 900.0,   # robo de piezas (ruedas, retrovisores)
        "grave": 8000.0,     # robo del vehículo completo
    },
    # ---------------- HOGAR ----------------
    "danos_agua": {
        "leve": 400.0,       # mancha de humedad, pintura de una zona
        "moderada": 1800.0,  # reparación de tubería y daños en una estancia
        "grave": 5000.0,     # suelo, mobiliario y varias estancias afectadas
    },
    "robo": {
        "leve": 500.0,       # daños en puerta o cerradura sin sustracción importante
        "moderada": 2500.0,  # sustracción de electrónica o enseres
        "grave": 8500.0,     # sustracción de joyas y bienes de alto valor
    },
    "rotura_cristales": {
        "leve": 120.0,       # cristal pequeño
        "moderada": 320.0,   # ventana estándar
        "grave": 900.0,      # cristalera grande o varias ventanas
    },
    "incendio": {
        "leve": 600.0,       # daños por humo en una zona
        "moderada": 4000.0,  # una estancia afectada
        "grave": 15000.0,    # varias estancias o daños estructurales
    },
    "danos_electricos": {
        "leve": 150.0,       # un electrodoméstico pequeño
        "moderada": 600.0,   # electrodoméstico grande
        "grave": 1800.0,     # instalación eléctrica o varios aparatos
    },
    # ---------------- SALUD ----------------
    "urgencias": {
        "leve": 0.0,         # atención cubierta sin coste adicional
        "moderada": 250.0,   # pruebas diagnósticas adicionales
        "grave": 1200.0,     # urgencia con ingreso de corta duración
    },
    "hospitalizacion": {
        "leve": 800.0,       # 1-2 días de ingreso
        "moderada": 3000.0,  # ingreso de varios días
        "grave": 9000.0,     # ingreso prolongado o UCI
    },
    "fisioterapia": {
        "leve": 150.0,       # hasta 5 sesiones
        "moderada": 450.0,   # hasta 15 sesiones
        "grave": 1200.0,     # tratamiento de larga duración
    },
}