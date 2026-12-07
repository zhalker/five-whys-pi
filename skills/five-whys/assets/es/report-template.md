# Porqués: <síntoma en una línea>

Origen (<proyecto o tema>; repo/ruta: <path>; <ticket/cliente/sesión que lo originó>) · Fecha: <AAAA-MM-DD> · Zona horaria: <zona IANA, p. ej. UTC> · Entorno y versiones: <p. ej. versión del lenguaje y de la base de datos, rama/build> · Snapshot analizado: <commit/sha> · Ciclo: borrador · Versión 1 (inicial)

## Respuesta corta

<3-5 líneas: raíces encontradas y la acción principal que se propone.>

## Cómo leer este informe

Este informe distingue tres niveles de certeza, y solo estos tres:

- **[DEMOSTRADO]** — verificado con evidencia. Todo lo demostrado enlaza por ancla a una o más entradas de la sección Evidencias (`[E3](#e3)`); si no hay evidencia, no puede estar demostrado y se degrada.
- **[INFERIDO/DEDUCIDO]** — consecuencia lógica de hechos o evidencias concretas; siempre nombra de qué deriva (F#/E#).
- **[HIPÓTESIS]** — explicación plausible aún no verificada. Nunca es una raíz: si una rama termina en hipótesis, su raíz queda "no determinada" y abre una pregunta abierta (Q#).

Además, cada contramedida declara su **profundidad** en un eje independiente de la certeza: `Síntoma` (tapa el caso concreto), `Mecanismo` (corrige la pieza que falló) o `Sistema` (cierra la clase de fallo).

Identificadores: `F#` hechos · `E#` evidencias · `A1, A1.1, …` nodos de rama (letra = familia) · `Q#` preguntas abiertas · `C#` contramedidas. El árbol (sección Árbol) muestra solo IDs y títulos cortos; el desarrollo está en Ramas.

## Problema

**Síntoma observable:** <qué se ve, dónde y cuándo>.

**Reproducción mínima:** <pasos o comando más corto que lo provoca; si no es reproducible, decirlo>.

**Alcance:** <qué cubre este análisis>. **Fuera de alcance:** <qué queda excluido y por qué>.

**Hallazgos previos conciliados:**
| Hallazgo previo (fuente) | Resolución |
|---|---|
| <hallazgo de un informe/conversación anterior> | Incorporado (F<n>) / Descartado — <motivo> |

## Cronología

(opcional — borrar si no aplica)

| Hora (zona) | Evento | Evidencia |
|---|---|---|
| <HH:MM> | <evento> | <E#> |

## Hechos

| # | Hecho | Certeza | Evidencias |
|---|---|---|---|
| F1 | <hecho observable, una afirmación por fila> | [DEMOSTRADO] | [E1](#e1) |
| F2 | <deducción a partir de F1> | [INFERIDO/DEDUCIDO] (deriva de F1) | — |

## Árbol

```mermaid
flowchart TD
    S["«síntoma»"]
    A1["A1 «título corto»"]
    A1_1["A1.1 «título corto»"]
    B1["B1 «título corto»"]

    S --> A1
    A1 --> A1_1
    S --> B1

    classDef demostrado fill:#e6f4e6,stroke:#060,stroke-width:2px;
    classDef inferido fill:#fdf6e3,stroke:#b58900,stroke-dasharray:4 3;
    classDef hipotesis fill:#f2f2f2,stroke:#999,stroke-dasharray:2 4,color:#666;
    classDef raiz stroke:#c00,stroke-width:3px;

    class A1 demostrado;
    class A1_1,B1 inferido;
    class A1_1 raiz;
```

> Las clases: `demostrado` (sólido, verde), `inferido` (discontinuo, ámbar), `hipótesis` (punteado, gris), `raiz` (borde rojo grueso). Marcar como `raiz` los nodos que concluyen como RAÍZ en Ramas.

## Ramas

Familias: **ocurrencia** ("¿por qué pasó?") · **detección** ("¿por qué no se vio?") · **alcance** ("¿por qué a este caso / con este impacto?"). Añadir o quitar familias según el caso.

### Rama A — ocurrencia: <pregunta de la familia>

- **A1** ¿Por qué <síntoma>? → <respuesta breve>. [DEMOSTRADO] [E1](#e1)
  - **A1.1** ¿Por qué <causa de A1>? → <respuesta breve>. [INFERIDO/DEDUCIDO] (deriva de F1/E1)
  - **Parada A1.1:** accionable
  - > **RAÍZ A (accionable):** <enunciado de la raíz>. [DEMOSTRADO] [E1](#e1)
- **A2** ¿Por qué …? → <respuesta>. [HIPÓTESIS]
  - **Parada A2:** sin evidencia
  - > **RAÍZ A2 (no determinada):** termina en hipótesis → abre Q<n>. [HIPÓTESIS]

### Rama B — detección: <pregunta de la familia>

(opcional — borrar si no aplica)

- **B1** ¿Por qué <no se detectó>? → <respuesta>. [DEMOSTRADO] [E2](#e2)
  - **Parada B1:** accionable
  - > **RAÍZ B (accionable):** <enunciado>. [DEMOSTRADO] [E2](#e2)
- **B2** ¿Por qué …? → <respuesta>. [INFERIDO/DEDUCIDO] (deriva de F2)
  - **Parada B2:** fuera de nuestro control → ¿por qué nos afectó tanto? <respuesta>
  - > **RAÍZ B2 (accionable en la mitigación de impacto):** <enunciado>. [INFERIDO/DEDUCIDO] (deriva de F2)

### Rama C — alcance: <pregunta de la familia>

(opcional — borrar si no aplica)

- **C1** ¿Por qué …? → <respuesta>. [DEMOSTRADO] [E3](#e3)
  - **Parada C1:** accionable
  - > **RAÍZ C (accionable):** <enunciado>. [DEMOSTRADO] [E3](#e3)

## Qué no es la causa

| Hipótesis descartada | Evidencia que la descarta |
|---|---|
| <explicación plausible pero falsa> | [E4](#e4): <qué demuestra que no> |

## Preguntas abiertas

| # | Pregunta | Cómo verificarla | Qué rama/nodo bloquea |
|---|---|---|---|
| Q1 | <pregunta surgida de una rama sin evidencia> | <comando, consulta o experimento> | A2 |

## Contramedidas

| # | Nodo | Acción | Profundidad | Viabilidad | Si solo se hace esto | Responsable | Fecha | Estado | Cómo se verifica |
|---|---|---|---|---|---|---|---|---|---|
| C1 | A1.1 | <acción concreta> | Mecanismo | posible | <riesgo residual: qué no cubre> | <quién> | <AAAA-MM-DD> | propuesta | <prueba o comprobación que la valida> |
| C2 | B1 | <acción> | Síntoma | bloqueada — <motivo> | <…> | <quién> | <…> | descartada | <…> |
| C3 | B2 | <acción que mitiga el impacto> | Sistema | posible | <riesgo residual: qué no cubre> | <quién> | <AAAA-MM-DD> | propuesta | <prueba o comprobación que la valida> |
| C4 | C1 | <acción de alcance> | Mecanismo | posible | <riesgo residual: qué no cubre> | <quién> | <AAAA-MM-DD> | propuesta | <prueba o comprobación que la valida> |

## Hallazgos colaterales

(opcional — borrar si no aplica)

- <hallazgo no relacionado con la causa pero relevante: seguridad, datos, higiene del repo…, con certeza y evidencia si procede>.

## Respuesta al cliente

(opcional — borrar si no aplica; solo tickets de cliente. Separada del análisis interno, sin jerga ni datos internos.)

<Explicación en lenguaje llano del problema y su resolución, sin detalles de infraestructura, nombres de tablas ni rutas internas.>

## Revisión independiente

| Campo | Valor |
|---|---|
| Quién revisó | <revisor 1> (a ciegas: sin ver este análisis), <revisor 2> |
| Snapshot revisado | <commit/sha o hash del informe> |
| Rondas | <1ª ronda: <fecha>; rejuicio: <fecha>> |
| Hallazgos y resolución | <H-1: <hallazgo sobre un ID concreto> → <resuelto cómo / aceptado>> |
| Alcance de la aprobación | Aprobar este snapshot no certifica toda la teoría: cubre <qué se revisó>. |

## Fe de erratas

| Fecha | ID | Afirmación retirada | Corrección | Motivo |
|---|---|---|---|---|
| <AAAA-MM-DD> | A1 | ~~<afirmación incorrecta anterior>~~ | <qué se afirma ahora> | <hallazgo H-<n> de la revisión> |

## Evidencias

- <a id="e1"></a> **E1** · tipo: código · referencia: `path/al/fichero.php:123@<commit>` · capturada: <AAAA-MM-DD HH:MM zona> · persistente: no aplica (fuente estable en el snapshot).
- <a id="e2"></a> **E2** · tipo: log · referencia: `evidence/<slug>/<fichero>.log` (copia persistente en `reports/evidence/<slug>/`; el log original rota a los N días) · capturada: <fecha + zona> · persistente: sí.
- <a id="e3"></a> **E3** · tipo: medición · referencia: <comando y salida, o hash de la copia> · capturada: <fecha + zona> · persistente: <sí/no>.
- <a id="e4"></a> **E4** · tipo: doc · referencia: <ruta o URL> · capturada: <fecha + zona> · persistente: <…>.

> Nunca pegar secretos o credenciales aquí: referenciar solo su ubicación.
