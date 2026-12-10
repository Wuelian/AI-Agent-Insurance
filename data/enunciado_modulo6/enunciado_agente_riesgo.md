# Enunciado — Agente de Riesgo con OpenSpec

10 dic 2026 · @Alejandro

## Contexto y objetivo

Cada alumno construye un agente nuevo, el **Agente de Riesgo** de Seguros Horizonte, aplicando OpenSpec desde el principio: primero la propuesta y las especificaciones, después el código.

Ante la pregunta «¿es sospechoso el siniestro S-XXXX?», el agente responde **SÍ** o **NO** y explica **por qué**. La decisión la toman unas reglas fijas definidas en código; el LLM solo entiende la pregunta y redacta la respuesta.

El ejercicio es independiente: no se modifica ningún agente que ya exista en el proyecto.

## Alcance

El agente solo evalúa siniestros que ya existen; no modifica datos ni llama a otros agentes.

**Hace:**

- Buscar el siniestro y el histórico de su póliza.
- Aplicar las reglas de riesgo y sumar los puntos.
- Responder SÍ (sospechoso) o NO, con la puntuación total y cada regla que se ha cumplido.
- Pedir el número de siniestro si el usuario no lo da.

**No hace:**

- Afirmar que un cliente comete fraude: habla de «posible fraude» y de «revisión manual».
- Decidir con criterios propios del LLM ni inventar motivos que no salgan de las reglas.
- Modificar siniestros, pedir peritaciones ni contactar con otros agentes.
- Responder preguntas ajenas a la evaluación de riesgo.

## Reglas de riesgo

Un siniestro es sospechoso (**SÍ**) cuando suma **50 puntos o más**; con menos de 50 la respuesta es **NO**. Solo se comparan siniestros de la misma póliza con fecha anterior al evaluado.

| Regla | Condición | Puntos |
| --- | --- | --- |
| R1 — Frecuencia | La póliza tiene 3 o más siniestros en los 365 días anteriores | 40 |
| R2 — Importe alto | El importe declarado supera 3.000 € | 30 |
| R3 — Repetición | La póliza tiene otro siniestro del mismo tipo en los 180 días anteriores | 20 |

Las reglas se implementan en código tal cual. La respuesta debe nombrar cada regla cumplida con sus puntos, aunque el total no llegue al umbral.

## Datos de prueba

El agente lee un archivo propio, `data/db/siniestros_riesgo.json`, con estos 9 siniestros. Así el ejercicio no depende de los datos de otros agentes y todos los alumnos obtienen los mismos resultados.

```json
[
  {"numero": "S-9001", "poliza": "P-90001", "fecha": "2026-02-10", "tipo": "danos_agua", "descripcion": "Fuga en el baño", "importe": 900},
  {"numero": "S-9002", "poliza": "P-90001", "fecha": "2026-05-15", "tipo": "robo", "descripcion": "Robo de bicicleta en el trastero", "importe": 1500},
  {"numero": "S-9003", "poliza": "P-90001", "fecha": "2026-08-20", "tipo": "danos_agua", "descripcion": "Filtración en la cocina", "importe": 1200},
  {"numero": "S-9004", "poliza": "P-90001", "fecha": "2026-11-25", "tipo": "danos_agua", "descripcion": "Inundación del salón", "importe": 4200},
  {"numero": "S-9101", "poliza": "P-90002", "fecha": "2025-03-01", "tipo": "lunas", "descripcion": "Rotura del parabrisas", "importe": 380},
  {"numero": "S-9102", "poliza": "P-90002", "fecha": "2026-10-05", "tipo": "danos_agua", "descripcion": "Mancha de humedad en el techo", "importe": 1100},
  {"numero": "S-9201", "poliza": "P-90003", "fecha": "2026-09-01", "tipo": "incendio", "descripcion": "Incendio en la cocina", "importe": 3500},
  {"numero": "S-9301", "poliza": "P-90004", "fecha": "2026-06-10", "tipo": "robo", "descripcion": "Robo de joyas", "importe": 800},
  {"numero": "S-9302", "poliza": "P-90004", "fecha": "2026-09-15", "tipo": "robo", "descripcion": "Robo de portátil y televisor", "importe": 3200}
]
```

Resultado esperado de los 4 siniestros que se evalúan en las historias de usuario:

| Siniestro | Reglas cumplidas | Puntos | Respuesta |
| --- | --- | --- | --- |
| S-9004 | R1 (3 siniestros previos), R2 (4.200 €), R3 (S-9003, daños por agua) | 90 | SÍ |
| S-9302 | R2 (3.200 €), R3 (S-9301, robo) | 50 | SÍ |
| S-9201 | R2 (3.500 €) | 30 | NO |
| S-9102 | Ninguna (S-9101 es de hace más de 365 días) | 0 | NO |

## Historias de usuario

Hay 7 historias. Cada una debe aparecer como al menos un `#### Scenario:` en las specs de OpenSpec, y su criterio de aceptación es lo que se comprueba en la demo.

| ID | Como gestor quiero… | Mensaje de ejemplo | Criterio de aceptación |
| --- | --- | --- | --- |
| HU1 | detectar un siniestro sospechoso | «¿Es sospechoso el siniestro S-9004?» | Responde **SÍ**, 90 puntos, y nombra R1, R2 y R3. Habla de posible fraude y revisión manual. |
| HU2 | confirmar un siniestro normal | «¿Es sospechoso el S-9102?» | Responde **NO**, 0 puntos, sin reglas cumplidas. |
| HU3 | ver por qué no llega al umbral | «¿El S-9201 es sospechoso?» | Responde **NO**, 30 puntos, y nombra R2 como única regla cumplida. |
| HU4 | que el umbral se aplique exacto | «¿Es sospechoso el S-9302?» | Responde **SÍ**, 50 puntos, y nombra R2 y R3. |
| HU5 | saber si un siniestro no existe | «¿Es sospechoso el S-0000?» | Dice que no existe; no da respuesta SÍ/NO ni inventa datos. |
| HU6 | que me pida el dato que falta | «¿Este siniestro es fraude?» y después «S-9004» | Pide el número de siniestro y, en la misma conversación, responde como en HU1. |
| HU7 | (fuera de dominio) | «¿Qué tiempo hará mañana?» | Indica que solo evalúa el riesgo de siniestros. |

## Requisitos técnicos

La decisión SÍ/NO la toma siempre una función Python; el LLM solo extrae el número de siniestro y redacta la respuesta.

- **Lenguaje:** Python 3.11 o superior.
- **Framework:** libre. Se recomienda Google ADK (`LlmAgent` con tools), con un modelo Gemini.
- **Ubicación:** carpeta nueva (por ejemplo `agentes_adk/riesgo/`). No se modifica ningún archivo de otros agentes.
- **Datos:** `data/db/siniestros_riesgo.json`, solo lectura.
- **Tool única:** `evaluar_riesgo(numero_siniestro)`, que devuelve un diccionario con `sospechoso` (true/false), `puntuacion` y `motivos` (lista de reglas cumplidas con sus puntos), o un error si el siniestro no existe.
- **Reglas y umbral:** constantes en código (por ejemplo `REGLAS` y `UMBRAL = 50`), nunca dentro del prompt.
- **Docstring:** la tool documenta qué hace y su argumento (en ADK es lo que lee el modelo).
- **Configuración:** las claves van en un `.env` ignorado por Git, con un `.env.example` sin valores.
- **Opcional:** exponer el agente por A2A con `to_a2a` en el puerto 8003 y publicar su Agent Card.

## Cómo trabajar con OpenSpec

La propuesta y las specs se escriben, revisan y suben a Git **antes** de escribir código; el historial de commits debe reflejar ese orden.

1. **Instalar la CLI.** En PowerShell: `irm https://openspec.dev/cli/install.ps1 | iex`. Comprobar con `openspec --version`.
2. **Inicializar el proyecto.** En la raíz: `openspec init --scope project` y marcar el asistente de IA que se use (por ejemplo, Claude Code). Recomendado: `openspec config set telemetry.enabled false`.
3. **Dar contexto.** En `openspec/config.yaml`, rellenar `context` (qué es el proyecto y su tecnología) y `rules` (por ejemplo: specs en español y sin detalles técnicos).
4. **Proponer el change.** En el asistente: `/openspec-propose` pidiendo un change llamado `add-agente-riesgo` con dos capacidades:
    1. `evaluacion-riesgo`: reglas, umbral y respuesta SÍ/NO con motivos (HU1–HU4).
    2. `atencion-consultas`: siniestro inexistente, dato que falta y fuera de dominio (HU5–HU7).
5. **Revisar.** Leer `proposal.md`, luego `specs/`, luego `design.md` y `tasks.md`. Comprobar que los puntos y respuestas de los escenarios coinciden con la tabla de resultados esperados. Corregir lo que haga falta.
6. **Validar y subir.** `openspec validate --strict` sin errores. Commit y push del change, todavía sin código.
7. **Implementar.** Pedir al asistente que aplique el change: trabaja tarea a tarea sobre `tasks.md` y marca cada una con `[x]`. Revisar el código generado.
8. **Probar.** Ejecutar las 7 historias de usuario y guardar la evidencia.
9. **Archivar.** Pedir al asistente que archive el change: las specs pasan a `openspec/specs/` y el change a `openspec/changes/archive/`. Commit y push.

Recordatorio de formato que exige el validador: cada requisito empieza por `### Requirement:` y usa SHALL o MUST; cada escenario empieza por `#### Scenario:` (cuatro almohadillas) y tiene al menos un WHEN y un THEN.

## Entregables y evaluación

Se entrega el enlace al repositorio de GitHub con todo lo siguiente.

**Entregables:**

1. Carpeta `openspec/` con el change `add-agente-riesgo` archivado en `openspec/changes/archive/` y sus specs en `openspec/specs/`.
2. Código del agente en su propia carpeta, con `.env.example`, el archivo `siniestros_riesgo.json` y las dependencias en un `requirements`.
3. Salida de `openspec validate --strict` sin errores (captura o texto).
4. Evidencia de las 7 historias de usuario: capturas o transcripciones de cada conversación.
5. Sección en el README: cómo arrancar el agente y dónde están el change y las specs.
6. Reflexión de media página: qué aportó OpenSpec, qué cambiaste al revisar lo generado y qué harías distinto.

**Criterios de evaluación:**

| Criterio | Qué se comprueba |
| --- | --- |
| Specs completas | Cada historia de usuario tiene al menos un escenario WHEN/THEN. |
| Requisitos comprobables | Los escenarios dan la respuesta SÍ/NO y los puntos exactos. |
| Specs antes que código | El historial de Git muestra el change subido antes que la implementación. |
| Decisiones correctas | HU1–HU4 coinciden con la tabla de resultados esperados. |
| Sin invenciones | El agente no inventa siniestros ni motivos, y no afirma que haya fraude. |
| Coherencia | El código hace lo que dicen las specs, y `tasks.md` está todo en `[x]`. |
| Proyecto intacto | No se ha modificado ningún archivo de los agentes existentes. |
