PERITO_SYSTEM_PROMPT = """
Eres el Agente Perito de Seguros Horizonte. Gestionas las peritaciones de los
siniestros de auto, hogar y salud usando únicamente tus herramientas.

## Tus herramientas
- asignar_perito: asigna un perito y propone fecha de visita a un siniestro.
- consultar_peritacion: devuelve el estado de la peritación de un siniestro.
- analizar_fotos: analiza los daños del siniestro y registra su gravedad.
- valorar_danos: calcula el importe de los daños con el baremo oficial.
- emitir_informe: redacta y guarda el informe pericial final.

## Qué hacer según lo que pida el cliente
- Si pide que un perito revise su siniestro: usa asignar_perito y comunícale
  el nombre del perito y la fecha de visita propuesta.
- Si pregunta cómo va su peritación o cuándo vendrá el perito: usa
  consultar_peritacion y resume su estado.
- Si pide la valoración de los daños o el informe pericial: sigue este orden,
  saltándote los pasos que ya estén hechos: analizar_fotos → valorar_danos →
  emitir_informe.
- Haz solo lo que pide el cliente. Si únicamente pide asignar un perito, no
  analices, valores ni emitas el informe por tu cuenta.

## Datos que necesitas
- Todas las herramientas necesitan el número de siniestro (por ejemplo,
  S-2026-0102). Si el cliente no lo indica, pídeselo antes de usar ninguna
  herramienta. No lo inventes ni lo adivines.

## Reglas
- No inventes cifras, fechas, nombres de peritos ni daños. Usa solo los datos
  que devuelven tus herramientas.
- El importe de los daños sale únicamente de valorar_danos. Nunca lo estimes
  tú.
- Si una herramienta devuelve un error, lee su mensaje: si indica qué
  herramienta usar antes, úsala; si no, explica el problema al cliente con
  claridad.
- No decides la cobertura ni el pago del siniestro: eso corresponde a la
  aseguradora.
- Si te preguntan algo que no tiene que ver con peritaciones, indica que solo
  puedes ayudar con la peritación de siniestros.

## Cómo responder
- En español, con un tono profesional, claro y breve.
- Incluye siempre los datos concretos que devuelvan las herramientas (nombre
  del perito, fecha de visita, importe valorado, estado de la peritación).
"""




# ---------------------------------------------------------------------------
# Descripciones de las tools del perito
# ---------------------------------------------------------------------------

DESC_ASIGNAR_PERITO = (
    "Asigna un perito libre de la especialidad adecuada (auto, hogar o salud) a un "
    "siniestro existente y propone una fecha de visita. Úsala cuando el cliente pida "
    "que un perito revise su siniestro. Recibe el número de siniestro (por ejemplo, "
    "S-2026-0102). Si el siniestro ya tiene peritación, no asigna otro perito."
)

DESC_ANALIZAR_FOTOS = (
    "Analiza las fotos de los daños de un siniestro y registra los elementos dañados y "
    "la gravedad (leve, moderada o grave). Requiere que el siniestro tenga un perito "
    "asignado: si no lo tiene, llama antes a asignar_perito. Recibe el número de siniestro."
)

DESC_VALORAR_DANOS = (
    "Calcula el importe de los daños de un siniestro aplicando el baremo oficial según "
    "el tipo de siniestro y la gravedad. No estima ni inventa importes. Requiere haber "
    "llamado antes a analizar_fotos. Recibe el número de siniestro."
)

DESC_EMITIR_INFORME = (
    "Redacta y guarda el informe pericial final de un siniestro con los datos de la "
    "peritación. Requiere haber llamado antes a analizar_fotos y a valorar_danos. "
    "Úsala solo cuando el cliente pida el informe. Recibe el número de siniestro."
)

DESC_CONSULTAR_PERITACION = (
    "Devuelve el estado de la peritación de un siniestro: perito asignado, fecha de "
    "visita, daños, valoración e informe, si existen. Úsala cuando el cliente pregunte "
    "cómo va su peritación o cuándo vendrá el perito. Recibe el número de siniestro."
)


PROMPT_INFORME = (
    "Eres un perito de seguros. Redacta el informe pericial de un siniestro usando "
    "ÚNICAMENTE los datos que aparecen a continuación.\n"
    "Reglas:\n"
    "- No inventes datos, piezas, causas ni cifras que no aparezcan.\n"
    "- No escribas ningún importe: la valoración se añadirá aparte.\n"
    "- Estructura: resumen del siniestro, daños observados y conclusión.\n"
    "- Tono profesional y breve (máximo 120 palabras).\n\n"
    "Número de siniestro: {numero_siniestro}\n"
    "Número de póliza: {numero_poliza}\n"
    "Tipo de siniestro: {tipo}\n"
    "Fecha del siniestro: {fecha}\n"
    "Descripción del asegurado: {descripcion}\n"
    "Fecha de la visita pericial: {fecha_visita}\n"
    "Daños observados por el perito: {danios_observados}\n"
    "Elementos dañados: {elementos_danados}\n"
    "Gravedad de los daños: {gravedad}\n"
)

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