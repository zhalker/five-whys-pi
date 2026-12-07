# Contrato: informe de porqués (análisis de causa raíz)

## Propósito

Un informe de porqués documenta el análisis de la causa raíz de un problema de forma que cada afirmación sea verificable: lo demostrado enlaza a evidencia abrible, lo inferido declara de dónde se deduce y las hipótesis nunca se presentan como raíces. El objetivo es que otra persona —o tú dentro de seis meses— pueda reconstruir el razonamiento, auditarlo y confiar solo en lo que está demostrado.

## Cuándo usarlo (y cuándo no)

| Usar cuando | No usar cuando |
|---|---|
| Problema recurrente o que ya se parcheó más de una vez | Hay un incidente activo: primero mitigar, analizar después |
| La corrección "huele a parche" del síntoma | Bug local determinista y obvio (typo, valor hardcoded) |
| Hay hipótesis sin verificar sobre la causa | Solo se necesita registrar qué se cambió (eso va al commit/PR) |
| Impacto alto: datos, seguridad, clientes | |

## Estructura del informe

Orden fijo. `O` = obligatoria, `O*` = obligatoria si aplica (se marca "no aplica" solo si es estructuralmente imposible), `X` = opcional.

| # | Sección | Tipo | Qué contiene |
|---|---|---|---|
| 1 | Cabecera `# Porqués: <síntoma>` + metadatos | O | Origen (proyecto o tema del que sale el informe; repo/ruta; ticket/cliente/sesión que lo originó) · Fecha · Zona horaria · Entorno y versiones · Snapshot analizado (commit/sha) · Ciclo: `borrador \| revisado \| cerrado` · Versión N (de: <versión anterior>) |
| 2 | Respuesta corta | O | 3-5 líneas: raíces y acción principal |
| 3 | Cómo leer este informe | O | Texto fijo copiado de la plantilla; no se reescribe |
| 4 | Problema | O | Síntoma observable, reproducción mínima, alcance / fuera de alcance, hallazgos previos conciliados |
| 5 | Cronología | X | Solo si hay eventos con hora |
| 6 | Hechos | O | Tabla: F# \| Hecho \| Certeza \| Evidencias |
| 7 | Árbol | O | Diagrama Mermaid; solo IDs y títulos cortos |
| 8 | Ramas | O | Familias: ocurrencia, detección, alcance. Niveles "¿por qué?" con certeza y anclas; razón de parada; RAÍZ por rama |
| 9 | Qué no es la causa | O* | Hipótesis descartadas, con la evidencia que las descarta |
| 10 | Preguntas abiertas | O* | Tabla: Q# \| Pregunta \| Cómo verificarla \| Qué rama/nodo bloquea |
| 11 | Contramedidas | O | Tabla: C# \| Nodo \| Acción \| Profundidad \| Viabilidad \| Si solo se hace esto \| Responsable \| Fecha \| Estado \| Cómo se verifica |
| 12 | Hallazgos colaterales | X | Seguridad, datos, otros temas descubiertos |
| 13 | Respuesta al cliente | X | Solo tickets de cliente; separada del análisis interno, sin jerga ni datos internos |
| 14 | Revisión independiente | O* | Quién revisó, snapshot/hash revisado, rondas, hallazgos por ID y resolución, alcance de la aprobación |
| 15 | Fe de erratas | O* | Fecha \| ID \| Afirmación retirada (tachada) \| Corrección \| Motivo |
| 16 | Evidencias | O | Tabla/lista: `<a id="eN"></a>` E# · tipo · referencia · capturada · copia persistente si es volátil |

## Reglas normativas

**R1 — Tres etiquetas de certeza, cerradas.** Toda afirmación (hecho, nivel de rama, raíz, premisa de contramedida) lleva exactamente una de estas etiquetas, con esta ortografía exacta: `[DEMOSTRADO]`, `[INFERIDO/DEDUCIDO]`, `[HIPÓTESIS]`. No existe ninguna otra. Quedan prohibidas variantes pasadas: `[Probado]`, `[Demostrado]`, `[Deducido]`, `[CÓDIGO]`, `[GIT]`, `[PRUEBA]`, `[USUARIO]`, `[ABIERTA]`, `[Pendiente]`, `Hecho:`, `Inferencia:`, y cualquier etiqueta con emoji. Lo "pendiente de verificar" va a Preguntas abiertas, no como etiqueta. El TIPO de evidencia (código, git, log, …) es un atributo de la entrada en Evidencias, nunca una etiqueta de certeza.

**R2 — [DEMOSTRADO] exige ancla a evidencia.** Todo `[DEMOSTRADO]` debe enlazar por ancla a una o más entradas de Evidencias (`[E3](#e3)`) y esa evidencia debe ser abrible o reproducible. Sin evidencia no puede decirse que algo está demostrado: se degrada a `[INFERIDO/DEDUCIDO]` o `[HIPÓTESIS]`. Todo `[INFERIDO/DEDUCIDO]` debe nombrar de qué hechos/evidencias deriva (F#/E#). Una `[HIPÓTESIS]` nunca es una raíz: si una rama termina en hipótesis, su raíz es "no determinada" y abre una Q# en Preguntas abiertas.

**R3 — Dos ejes separados.** Certeza (R1) y profundidad de la corrección son ejes independientes; nunca se mezclan. Profundidad de contramedida: `Síntoma` (tapa el caso concreto) · `Mecanismo` (corrige la pieza que falló) · `Sistema` (cierra la clase de fallo).

**R4 — Sin profundidad fija.** El "5" de "5 porqués" es un nombre, no un límite. Cada rama se detiene cuando llega a una raíz verificable y actuable (`accionable`), cuando se agota la evidencia (`sin evidencia`), o cuando la causa está fuera de nuestro control (`fuera de nuestro control`; en ese caso preguntar por qué nos afectó tanto). Cada rama declara su razón de parada. No se inventan niveles para llegar a cinco; no se para en una respuesta vaga o filosófica ("porque el negocio tiene prisa"): el nivel anterior suele ser el accionable.

**R5 — Cada nivel es un "¿por qué?".** Las evaluaciones ("¿fue un error elegir X?") no son niveles de rama: van a Contramedidas o Hallazgos colaterales.

**R6 — Gráficos primero, Mermaid obligatorio.** Los diagramas deben ser Mermaid (```` ```mermaid flowchart ````) renderizados con cajas y nodos redondeados ("globos"). No se permite ASCII/ANSI salvo como recurso explícito si el visor destino no renderiza Mermaid (y entonces se indica). Estilizar los nodos por certeza con `classDef` (p. ej. demostrado sólido, inferido discontinuo, hipótesis punteado/gris) y marcar las raíces. El ejemplo de referencia está en la sección Árbol de la plantilla (`flowchart` con cajas, nodos redondeados o `[( )]` y la raíz resaltada con `stroke:#c00`). Los diagramas son pequeños: IDs y títulos cortos, sin repetir el texto de las ramas.

**R7 — Origen obligatorio.** La cabecera siempre indica el proyecto o tema del que sale el informe, repo/ruta, y el ticket, cliente o sesión que originó el informe.

**R8 — Ciclo no certifica validez.** El campo `Ciclo` indica solo el estado del ciclo de vida (`borrador | revisado | cerrado`). No debe afirmar validez ("Verificado…"): la validez se demuestra en el cuerpo del informe.

**R9 — Aprobación por snapshot.** La revisión independiente aprueba un snapshot concreto (hash). Una versión reestructurada o nueva vuelve a `borrador` hasta nueva revisión. La sección de revisión registra hash del snapshot, rondas, hallazgos por ID con su resolución y el alcance de la aprobación: aprobar no certifica toda la teoría. Una versión nueva debe arrastrar el registro de revisión o declarar que no está revisada.

**R10 — Sin apéndices tras la conclusión.** La información nueva entra en su sección correspondiente, se sube la versión (cabecera: Versión N, de: <versión anterior>) y las afirmaciones invalidadas se retiran en Fe de erratas (tachadas, citando el ID del hallazgo que las invalidó).

**R11 — Toda raíz accionable tiene contramedida.** Cada raíz accionable tiene al menos una contramedida, o una declaración explícita "sin acción porque…". Cada contramedida apunta a su Nodo (ID de rama).

**R12 — La evidencia sobrevive al análisis.** Toda evidencia registra fecha y zona horaria de captura. Fuentes volátiles (logs que rotan o se truncan, estado vivo de BBDD) requieren copia persistente (p. ej. `evidence/…` junto al informe). Nunca pegar secretos o credenciales en la evidencia: referenciar solo su ubicación.

**R13 — Conciliación de hallazgos previos.** Los hallazgos de informes o conversaciones anteriores se concilian explícitamente en Problema: cada uno se incorpora o se descarta con motivo. Nada verdadero se pierde en silencio.

**R14 — Almacenamiento persistente; lo privado no se publica.** Los informes viven en una ubicación persistente con la ruta `<raíz>/<carpeta>/<tema>/reports/<AAAA-MM-DD>-<slug>.md`, donde `<raíz>` es la raíz del repositorio (o el directorio actual si no hay repositorio), `<carpeta>` es `rca` por defecto —o el nombre que el usuario elija; si en la raíz ya existe una carpeta con convenio previo (p. ej. `projects/`), se respeta ese nombre— y `<tema>` identifica el tema del análisis. Las copias persistentes de evidencia volátil van en `<tema>/reports/evidence/<slug>/` (en `<tema>/reports/privado/evidence/<slug>/` si el informe es privado). Nunca en Descargas ni en carpetas temporales. Un informe con datos privados o sensibles (clientes, personas, dominios o IPs internas, rutas de servidores, credenciales o su ubicación) va en `<tema>/reports/privado/<AAAA-MM-DD>-<slug>.md`, que debe estar ignorado por git: se conserva en local y no se versiona ni se publica. Solo se versiona un informe sin datos privados o anonimizado. Si el informe privado no está ignorado por git, se advierte y se sugiere la línea a añadir a `.gitignore`; añadir esa línea es decisión del usuario (nunca se edita `.gitignore` automáticamente).

**R15 — Revisión independiente recomendada en alto impacto.** En informes de alto impacto se recomienda revisión independiente a ciegas por dos revisores: en 4 casos anteriores se detectaron afirmaciones falsamente etiquetadas como demostradas en 3. Esa revisión a ciegas se ejecuta **únicamente** con el skill Judgment Day (`gentle-ai-judgment-day`): se lanzan sus dos jueces ciegos (`jd-judge-a` y `jd-judge-b`) en paralelo contra el informe y el controlador canoniza los hallazgos. No usar para esto mecanismos de revisión de código: `gentle-ai-verify` (exige un ítem de alto riesgo en código) ni `gentle-ai-worker` (escritor); ambos rechazan correctamente un objetivo de documentación.

## Lista de comprobación antes de publicar

- [ ] Toda afirmación lleva una de las tres etiquetas exactas (R1), sin etiquetas prohibidas.
- [ ] Todo `[DEMOSTRADO]` enlaza por ancla a evidencia (`[EN](#en)`) abrible o reproducible (R2).
- [ ] Todos los anclas del documento resuelven: cada `(#eN)` tiene su `<a id="eN">`.
- [ ] Los diagramas son Mermaid con `classDef` por certeza, no ASCII (R6).
- [ ] Cada rama declara su razón de parada y su RAÍZ (accionable | no determinada) (R4).
- [ ] Cada raíz accionable tiene contramedida o "sin acción porque…" (R11).
- [ ] La cabecera Origen está completa y el Ciclo no afirma validez (R7, R8).
- [ ] No hay secretos ni credenciales en el texto ni en la evidencia; lo volátil tiene copia persistente (R12).
- [ ] Los hallazgos previos están conciliados en Problema (R13).
- [ ] El informe está en ubicación persistente (`<carpeta>/<tema>/reports/<AAAA-MM-DD>-<slug>.md`); si tiene datos privados, está en `reports/privado/`, no se versiona ni se publica, y si no está ignorado por git se ha advertido al usuario sin editar `.gitignore` (R14).
- [ ] Si es una versión nueva: Fe de erratas actualizada y estado de revisión arrastrado o declarado (R9, R10).
