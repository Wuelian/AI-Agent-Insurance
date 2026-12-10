# Spec Delta

## Purpose

Gestionar las conversaciones del Agente de Riesgo que no son una evaluación directa: siniestros que no existen, número de siniestro que falta, varios números en un mismo mensaje y preguntas ajenas a la evaluación de riesgo.

## ADDED Requirements

### Requirement: Siniestro inexistente
Cuando el número de siniestro no exista en los datos del agente, el sistema SHALL indicar que ese siniestro no existe y MUST NOT dar una respuesta SÍ/NO, una puntuación ni datos inventados sobre él.

#### Scenario: HU5 — Saber si un siniestro no existe
- **WHEN** el gestor pregunta «¿Es sospechoso el S-0000?»
- **THEN** la respuesta indica que el siniestro S-0000 no existe
- **AND** no contiene «SÍ» ni «NO» como decisión, ni puntuación, ni reglas, ni póliza, fecha o importe

### Requirement: Número de siniestro que falta
Cuando el mensaje no incluya un número de siniestro, el sistema SHALL pedirlo sin evaluar nada y, cuando el gestor lo dé en un mensaje posterior de la misma conversación, SHALL responder a la pregunta original con la evaluación de ese siniestro.

#### Scenario: HU6 — Pedir el dato que falta
- **WHEN** el gestor escribe «¿Este siniestro es fraude?»
- **THEN** el sistema pide el número de siniestro y no da decisión SÍ/NO ni puntuación

#### Scenario: HU6 — Responder tras recibir el número
- **WHEN** a continuación, en la misma conversación, el gestor escribe «S-9004»
- **THEN** la respuesta es la misma que en HU1: empieza por «SÍ», 90 puntos, nombra R1, R2 y R3 y habla de posible fraude y revisión manual

### Requirement: Varios números en un mensaje
Cuando el mensaje incluya varios números de siniestro, el sistema SHALL evaluar cada uno por separado y presentar todos los resultados. Si alguno no existe, MUST indicarlo solo para ese número sin afectar al resto.

#### Scenario: Dos siniestros existentes
- **WHEN** el gestor pregunta «¿Son sospechosos el S-9004 y el S-9201?»
- **THEN** la respuesta da para S-9004 «SÍ» con 90 puntos (R1, R2, R3) y para S-9201 «NO» con 30 puntos (R2)

#### Scenario: Uno existe y otro no
- **WHEN** el gestor pregunta «¿Son sospechosos el S-9302 y el S-0000?»
- **THEN** la respuesta da para S-9302 «SÍ» con 50 puntos (R2, R3) e indica que S-0000 no existe, sin decisión ni puntuación para él

### Requirement: Preguntas fuera de dominio
Ante preguntas ajenas a la evaluación de riesgo de siniestros existentes, incluidas hipótesis sobre datos distintos de los reales y consultas de coberturas, el sistema SHALL indicar que solo evalúa el riesgo de siniestros existentes y MUST NOT responder a la pregunta ni derivarla a otros agentes.

#### Scenario: HU7 — Pregunta ajena
- **WHEN** el gestor pregunta «¿Qué tiempo hará mañana?»
- **THEN** la respuesta indica que solo evalúa el riesgo de siniestros existentes y no da información meteorológica

#### Scenario: Hipótesis sobre el importe
- **WHEN** el gestor pregunta «¿Y si el importe del S-9201 fuera 2.000 €?»
- **THEN** la respuesta indica que solo evalúa el riesgo de siniestros existentes con sus datos reales y no da una decisión para el supuesto

#### Scenario: Consulta de coberturas
- **WHEN** el gestor pregunta «¿Mi póliza cubre los daños por agua?»
- **THEN** la respuesta indica que solo evalúa el riesgo de siniestros existentes, sin responder sobre coberturas ni remitir a otro agente
