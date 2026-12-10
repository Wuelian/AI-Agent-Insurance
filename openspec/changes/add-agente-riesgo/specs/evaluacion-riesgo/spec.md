# Spec Delta

## Purpose

Determinar si un siniestro existente es sospechoso de posible fraude aplicando unas reglas fijas con puntos y un umbral, y comunicar al gestor la decisión SÍ/NO con la puntuación y los motivos que la justifican.

## ADDED Requirements

### Requirement: Histórico comparable
Para evaluar un siniestro, el sistema MUST considerar únicamente los siniestros de la misma póliza con fecha estrictamente anterior a la del siniestro evaluado. Los siniestros del mismo día, posteriores o de otras pólizas MUST NOT contar para ninguna regla. Las ventanas de días se cuentan hacia atrás desde la fecha del siniestro evaluado.

#### Scenario: Solo cuenta el histórico anterior de la misma póliza
- **WHEN** se evalúa S-9004 (póliza P-90001, 2026-11-25)
- **THEN** el histórico considerado es S-9001, S-9002 y S-9003, y no incluye ningún siniestro de P-90002, P-90003 ni P-90004

#### Scenario: Un siniestro del mismo día no cuenta
- **WHEN** se evalúa un siniestro y su póliza tiene otro siniestro con la misma fecha
- **THEN** ese otro siniestro no cuenta para R1 ni para R3

### Requirement: Regla R1 — Frecuencia
El sistema SHALL sumar 40 puntos cuando la póliza tenga 3 o más siniestros previos, de cualquier tipo, en los 365 días anteriores a la fecha del siniestro evaluado, sin contar el propio siniestro evaluado. Un siniestro de hace exactamente 365 días MUST contar.

#### Scenario: Tres siniestros previos en el último año
- **WHEN** se evalúa S-9004 (2026-11-25) y P-90001 tiene S-9001 (2026-02-10), S-9002 (2026-05-15) y S-9003 (2026-08-20)
- **THEN** R1 se cumple con 40 puntos y su prueba indica 3 siniestros previos

#### Scenario: Siniestro previo fuera de la ventana
- **WHEN** se evalúa S-9102 (2026-10-05) y el único previo de P-90002 es S-9101 (2025-03-01), de hace más de 365 días
- **THEN** R1 no se cumple

#### Scenario: Límite exacto de 365 días
- **WHEN** la póliza tiene 3 siniestros previos y el más antiguo es de hace exactamente 365 días
- **THEN** R1 se cumple con 40 puntos

### Requirement: Regla R2 — Importe alto
El sistema SHALL sumar 30 puntos cuando el importe declarado del siniestro evaluado sea estrictamente mayor que 3.000 €. Un importe de exactamente 3.000 € MUST NOT cumplir la regla.

#### Scenario: Importe superior a 3.000 €
- **WHEN** se evalúa S-9201 con importe 3.500 €
- **THEN** R2 se cumple con 30 puntos y su prueba indica el importe de 3.500 €

#### Scenario: Importe de exactamente 3.000 €
- **WHEN** se evalúa un siniestro con importe de 3.000 €
- **THEN** R2 no se cumple

### Requirement: Regla R3 — Repetición
El sistema SHALL sumar 20 puntos cuando la póliza tenga otro siniestro previo del mismo tipo en los 180 días anteriores a la fecha del siniestro evaluado. Un siniestro de hace exactamente 180 días MUST contar. La prueba MUST identificar el siniestro relacionado y su tipo.

#### Scenario: Siniestro previo del mismo tipo
- **WHEN** se evalúa S-9302 (robo, 2026-09-15) y P-90004 tiene S-9301 (robo, 2026-06-10)
- **THEN** R3 se cumple con 20 puntos y su prueba cita S-9301 y el tipo robo

#### Scenario: Límite exacto de 180 días
- **WHEN** la póliza tiene un siniestro previo del mismo tipo de hace exactamente 180 días
- **THEN** R3 se cumple con 20 puntos

### Requirement: Umbral de decisión
El sistema SHALL sumar los puntos de las reglas cumplidas y decidir SÍ (sospechoso) cuando el total sea de 50 puntos o más, y NO cuando sea menor de 50. La decisión MUST tomarla siempre la lógica de reglas, nunca el modelo de lenguaje.

#### Scenario: Umbral exacto
- **WHEN** un siniestro suma exactamente 50 puntos
- **THEN** la decisión es SÍ

#### Scenario: Por debajo del umbral
- **WHEN** un siniestro suma 30 puntos
- **THEN** la decisión es NO

### Requirement: Formato de la respuesta
La respuesta SHALL empezar por «SÍ» o «NO» en mayúsculas, seguida de la puntuación total y de cada regla cumplida con su nombre, sus puntos y su prueba (número de siniestros previos, importe o siniestro relacionado con su tipo), aunque el total no llegue al umbral. Si no se cumple ninguna regla, MUST indicarlo.

#### Scenario: HU1 — Detectar un siniestro sospechoso
- **WHEN** el gestor pregunta «¿Es sospechoso el siniestro S-9004?»
- **THEN** la respuesta empieza por «SÍ», indica 90 puntos y nombra R1 (40 puntos, 3 siniestros previos), R2 (30 puntos, 4.200 €) y R3 (20 puntos, S-9003, daños por agua)
- **AND** habla de posible fraude y recomienda revisión manual

#### Scenario: HU2 — Confirmar un siniestro normal
- **WHEN** el gestor pregunta «¿Es sospechoso el S-9102?»
- **THEN** la respuesta empieza por «NO», indica 0 puntos y que no se cumple ninguna regla

#### Scenario: HU3 — Ver por qué no llega al umbral
- **WHEN** el gestor pregunta «¿El S-9201 es sospechoso?»
- **THEN** la respuesta empieza por «NO», indica 30 puntos y nombra R2 (30 puntos, 3.500 €) como única regla cumplida

#### Scenario: HU4 — Umbral aplicado exacto
- **WHEN** el gestor pregunta «¿Es sospechoso el S-9302?»
- **THEN** la respuesta empieza por «SÍ», indica 50 puntos y nombra R2 (30 puntos, 3.200 €) y R3 (20 puntos, S-9301, robo)
- **AND** habla de posible fraude y recomienda revisión manual

### Requirement: Lenguaje prudente sobre fraude
El sistema MUST NOT afirmar que un cliente comete fraude. Solo cuando la decisión es SÍ SHALL hablar de «posible fraude» y recomendar «revisión manual»; cuando la decisión es NO MUST NOT mencionar posible fraude ni revisión manual.

#### Scenario: Respuesta SÍ sin afirmar fraude
- **WHEN** se evalúa S-9004
- **THEN** la respuesta menciona «posible fraude» y «revisión manual» y no contiene afirmaciones como «es un fraude» o «el cliente ha cometido fraude»

#### Scenario: Respuesta NO sin alusión a fraude
- **WHEN** se evalúa S-9201
- **THEN** la respuesta no menciona posible fraude ni revisión manual

### Requirement: Sin motivos inventados
El sistema MUST NOT añadir motivos, reglas, datos ni criterios propios que no salgan de las reglas R1–R3 y del fichero de siniestros del agente.

#### Scenario: Solo motivos de las reglas
- **WHEN** se evalúa S-9201
- **THEN** el único motivo citado es R2, sin valoraciones adicionales sobre la descripción, el cliente o el tipo de siniestro

### Requirement: Solo lectura
El sistema MUST NOT modificar siniestros, pedir peritaciones ni contactar con otros agentes al evaluar un siniestro.

#### Scenario: La evaluación no altera los datos
- **WHEN** se evalúan S-9004, S-9302, S-9201 y S-9102
- **THEN** el fichero de siniestros del agente queda idéntico al de antes de las evaluaciones

### Requirement: Normalización del número de siniestro
El sistema SHALL aceptar el número de siniestro con distintas grafías y normalizarlo al formato «S-NNNN» antes de buscarlo, de forma determinista y fuera del modelo de lenguaje.

#### Scenario: Variantes del número
- **WHEN** se evalúa con «s-9004», «9004» o «S 9004»
- **THEN** el resultado es el mismo que con «S-9004»: SÍ, 90 puntos
