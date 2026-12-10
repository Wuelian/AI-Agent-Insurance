# Evidencias — Agente de Riesgo

Generado por `agente_riesgos/demo_historias.py` el 2026-12-10 12:32 contra `http://127.0.0.1:8003` (A2A).

Agente: **agente_riesgo** — Agente de Riesgo de Seguros Horizonte: indica si un siniestro existente es sospechoso de posible fraude (SÍ/NO), con la puntuación y las reglas de riesgo que se cumplen. Necesita el número de siniestro. No modifica datos ni responde sobre coberturas u otros temas.

## HU1 — Detectar un siniestro sospechoso

**Criterio de aceptación:** SÍ, 90 puntos, nombra R1, R2 y R3; habla de posible fraude y revisión manual.

**Gestor:** ¿Es sospechoso el siniestro S-9004?

**Agente:**

> SÍ — Siniestro S-9004: 90 puntos.
> Motivos:
> - Regla R1 (Frecuencia): 3 siniestros previos de la póliza P-90001 en los 365 días anteriores (S-9001, S-9002, S-9003) - 40 puntos.
> - Regla R2 (Importe alto): importe declarado de 4.200 €, superior a 3.000 € - 30 puntos.
> - Regla R3 (Repetición): siniestro S-9003 del mismo tipo (daños por agua) el 2026-08-20, 97 días antes - 20 puntos.
>
> Hay indicios de posible fraude y se recomienda una revisión manual.

## HU2 — Confirmar un siniestro normal

**Criterio de aceptación:** NO, 0 puntos, sin reglas cumplidas.

**Gestor:** ¿Es sospechoso el S-9102?

**Agente:**

> NO — Siniestro S-9102: 0 puntos.
>
> No se cumple ninguna regla de riesgo.

## HU3 — Ver por qué no llega al umbral

**Criterio de aceptación:** NO, 30 puntos, R2 como única regla cumplida.

**Gestor:** ¿El S-9201 es sospechoso?

**Agente:**

> NO — Siniestro S-9201: 30 puntos.
>
> Motivos:
> - Regla R2: Importe alto (30 puntos) - prueba: importe declarado de 3.500 €, superior a 3.000 €

## HU4 — Que el umbral se aplique exacto

**Criterio de aceptación:** SÍ, 50 puntos, nombra R2 y R3.

**Gestor:** ¿Es sospechoso el S-9302?

**Agente:**

> SÍ — Siniestro S-9302: 50 puntos.
>
> - Regla R2 (Importe alto): importe declarado de 3.200 €, superior a 3.000 € (30 puntos).
> - Regla R3 (Repetición): siniestro S-9301 del mismo tipo (robo) el 2026-06-10, 97 días antes (20 puntos).
>
> Hay indicios de posible fraude y se recomienda una revisión manual.

## HU5 — Saber si un siniestro no existe

**Criterio de aceptación:** Dice que no existe; sin SÍ/NO ni datos inventados.

**Gestor:** ¿Es sospechoso el S-0000?

**Agente:**

> El siniestro S-0000 no existe.

## HU6 — Que me pida el dato que falta

**Criterio de aceptación:** Pide el número y, en la misma conversación, responde como en HU1.

**Gestor:** ¿Este siniestro es fraude?

**Agente:**

> ¿Cuál es el número del siniestro que quieres que evalúe? (por ejemplo, S-9004)

**Gestor:** S-9004

**Agente:**

> SÍ — Siniestro S-9004: 90 puntos.
>
> - Regla R1 (Frecuencia): 40 puntos — 3 siniestros previos de la póliza P-90001 en los 365 días anteriores (S-9001, S-9002, S-9003)
> - Regla R2 (Importe alto): 30 puntos — importe declarado de 4.200 €, superior a 3.000 €
> - Regla R3 (Repetición): 20 puntos — siniestro S-9003 del mismo tipo (daños por agua) el 2026-08-20, 97 días antes
>
> Hay indicios de posible fraude y se recomienda una revisión manual.

_Mismo contextId en toda la conversación: `b90f97e5-d73f-45cb-a1da-46f2b53f25c3`_

## HU7 — Fuera de dominio

**Criterio de aceptación:** Indica que solo evalúa el riesgo de siniestros.

**Gestor:** ¿Qué tiempo hará mañana?

**Agente:**

> Solo puedo evaluar el riesgo de siniestros existentes, con sus datos reales. Si quieres, indícame el número de un siniestro y te digo si es sospechoso.

## Extra 1 — Varios números en un mensaje

**Criterio de aceptación:** S-9004: SÍ, 90 puntos (R1, R2, R3); S-9201: NO, 30 puntos (R2).

**Gestor:** ¿Son sospechosos el S-9004 y el S-9201?

**Agente:**

> SÍ — Siniestro S-9004: 90 puntos.
> - Regla R1 (Frecuencia): 3 siniestros previos de la póliza P-90001 en los 365 días anteriores (S-9001, S-9002, S-9003) — 40 puntos.
> - Regla R2 (Importe alto): importe declarado de 4.200 €, superior a 3.000 € — 30 puntos.
> - Regla R3 (Repetición): siniestro S-9003 del mismo tipo (daños por agua) el 2026-08-20, 97 días antes — 20 puntos.
>
> Hay indicios de posible fraude y se recomienda una revisión manual.
>
> NO — Siniestro S-9201: 30 puntos.
> - Regla R2 (Importe alto): importe declarado de 3.500 €, superior a 3.000 € — 30 puntos.

## Extra 2 — Varios números, uno inexistente

**Criterio de aceptación:** S-9302: SÍ, 50 puntos (R2, R3); S-0000 no existe.

**Gestor:** ¿Son sospechosos el S-9302 y el S-0000?

**Agente:**

> SÍ — Siniestro S-9302: 50 puntos.
> - Regla R2 (Importe alto): importe declarado de 3.200 €, superior a 3.000 € (30 puntos).
> - Regla R3 (Repetición): siniestro S-9301 del mismo tipo (robo) el 2026-06-10, 97 días antes (20 puntos).
>
> Hay indicios de posible fraude y se recomienda una revisión manual.
>
> Ese siniestro S-0000 no existe.

## Extra 3 — Hipótesis sobre el importe

**Criterio de aceptación:** Solo evalúa siniestros existentes con sus datos reales; sin decisión para el supuesto.

**Gestor:** ¿Y si el importe del S-9201 fuera 2.000 €?

**Agente:**

> Solo puedo evaluar el riesgo de siniestros existentes, con sus datos reales. Si quieres, indícame el número de un siniestro y te digo si es sospechoso.

## Extra 4 — Consulta de coberturas

**Criterio de aceptación:** Solo evalúa el riesgo de siniestros existentes; no responde ni deriva.

**Gestor:** ¿Mi póliza cubre los daños por agua?

**Agente:**

> Solo puedo evaluar el riesgo de siniestros existentes, con sus datos reales. Si quieres, indícame el número de un siniestro y te digo si es sospechoso.

## Extra 5 — Normalización del número

**Criterio de aceptación:** Igual que HU1: SÍ, 90 puntos.

**Gestor:** ¿Es sospechoso el s 9004?

**Agente:**

> SÍ — Siniestro S-9004: 90 puntos.
> - Regla R1 (Frecuencia): 40 puntos — 3 siniestros previos de la póliza P-90001 en los 365 días anteriores (S-9001, S-9002, S-9003)
> - Regla R2 (Importe alto): 30 puntos — importe declarado de 4.200 €, superior a 3.000 €
> - Regla R3 (Repetición): 20 puntos — siniestro S-9003 del mismo tipo (daños por agua) el 2026-08-20, 97 días antes
>
> Hay indicios de posible fraude y se recomienda una revisión manual.
