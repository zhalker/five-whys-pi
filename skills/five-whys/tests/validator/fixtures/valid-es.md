# Porqués: el informe de demostración tarda más de lo previsto

Origen (otro; repo/ruta: demo/app; ejemplo interno de prueba) · Fecha: 2026-11-13 · Zona horaria: UTC · Entorno y versiones: PHP 8, MySQL 8 · Snapshot analizado: a1b2c3d · Ciclo: borrador · Versión 1 (inicial)

## Respuesta corta

La raíz demostrada es que el paso de recopilación lee los datos de uno en uno en vez de en bloque (A1.1), y de ahí el retardo. La acción principal es una contramedida de Mecanismo sobre ese paso.

## Cómo leer este informe

Este informe distingue tres niveles de certeza, y solo estos tres:

- **[DEMOSTRADO]** — verificado con evidencia. Todo lo demostrado enlaza por ancla a una o más entradas de la sección Evidencias (`[E3](#e3)`); si no hay evidencia, no puede estar demostrado y se degrada.
- **[INFERIDO/DEDUCIDO]** — consecuencia lógica de hechos o evidencias concretas; siempre nombra de qué deriva (F#/E#).
- **[HIPÓTESIS]** — explicación plausible aún no verificada. Nunca es una raíz: si una rama termina en hipótesis, su raíz queda "no determinada" y abre una pregunta abierta (Q#).

Además, cada contramedida declara su **profundidad** en un eje independiente de la certeza: `Síntoma` (tapa el caso concreto), `Mecanismo` (corrige la pieza que falla) o `Sistema` (cierra la clase de fallo).

Identificadores: `F#` hechos · `E#` evidencias · `A1, A1.1, …` nodos de rama (letra = familia) · `Q#` preguntas abiertas · `C#` contramedidas. El árbol (sección Árbol) muestra solo IDs y títulos cortos; el desarrollo está en Ramas.

## Problema

**Síntoma observable:** la generación del informe de demostración tarda varias veces más que en la iteración anterior.

**Reproducción mínima:** ejecutar la generación con un lote de ejemplo y medir la duración.

**Alcance:** el paso de recopilación y su orden de acceso. **Fuera de alcance:** el renderizado final y la red de entrega.

**Hallazgos previos conciliados:**
| Hallazgo previo (fuente) | Resolución |
|---|---|
| Nota de una conversación anterior: "parece lento por los cálculos" | Descartado — medido: el tiempo está en el acceso a datos, no en el cálculo (E2) |

## Hechos

| # | Hecho | Certeza | Evidencias |
|---|---|---|---|
| F1 | El paso de recopilación emite una consulta por cada elemento del lote | [DEMOSTRADO] | [E1](#e1) |
| F2 | El retardo crece con el tamaño del lote de forma lineal | [INFERIDO/DEDUCIDO] (deriva de F1/E2) | — |

## Árbol

```mermaid
flowchart TD
    S["«retraso del informe»"]
    A1["A1 «acceso a datos»"]
    A1_1["A1.1 «consulta por elemento»"]
    B1["B1 «lote grande»"]

    S --> A1
    A1 --> A1_1
    S --> B1

    classDef demostrado fill:#e6f4e6,stroke:#060,stroke-width:2px;
    classDef inferido fill:#fdf6e3,stroke:#b58900,stroke-dasharray:4 3;
    classDef hipotesis fill:#f2f2f2,stroke:#999,stroke-dasharray:2 4,color:#666;
    classDef raiz stroke:#c00,stroke-width:3px;

    class A1 demostrado;
    class A1_1 raiz;
    class B1 inferido;
```

> Las clases: `demostrado` (sólido, verde), `inferido` (discontinuo, ámbar), `hipótesis` (punteado, gris), `raiz` (borde rojo grueso). Marcar como `raiz` los nodos que concluyen como RAÍZ en Ramas.

## Ramas

Familias: **ocurrencia** ("¿por qué pasó?") · **detección** ("¿por qué no se vio?") · **alcance** ("¿por qué a este caso / con este impacto?"). Añadir o quitar familias según el caso.

### Rama A — ocurrencia: ¿por qué tarda la generación?

- **A1** ¿Por qué tarda? → el tiempo se concentra en la recopilación. [DEMOSTRADO] [E1](#e1)
  - **A1.1** ¿Por qué la recopilación tarda? → lee los datos de uno en uno. [INFERIDO/DEDUCIDO] (deriva de F1/E2)
  - **Parada A1.1:** accionable
  - > **RAÍZ A (accionable):** el paso de recopilación consulta los datos de uno en uno. [DEMOSTRADO] [E1](#e1)

### Rama B — detección: ¿por qué no se vio antes?

- **B1** ¿Por qué no se detectó? → los lotes de las pruebas previas eran pequeños. [HIPÓTESIS]
  - **Parada B1:** fuera de alcance — los registros de pruebas anteriores están excluidos del alcance acordado
  - > **RAÍZ B (no determinada):** termina en hipótesis → abre Q1. [HIPÓTESIS]

## Qué no es la causa

| Hipótesis descartada | Evidencia que la descarta |
|---|---|
| El cálculo final es la causa del retardo | [E2](#e2): el perfil señala el acceso a datos, no el cálculo |

## Preguntas abiertas

| # | Pregunta | Cómo verificarla | Qué rama/nodo bloquea |
|---|---|---|---|
| Q1 | ¿Los lotes históricos eran realmente pequeños? | Revisar registros de ejecuciones anteriores | B1 |

## Contramedidas

| # | Nodo | Acción | Profundidad | Viabilidad | Si solo se hace esto | Responsable | Fecha | Estado | Cómo se verifica |
|---|---|---|---|---|---|---|---|---|---|
| C1 | A1.1 | Agrupar las lecturas del paso de recopilación en una sola consulta | Mecanismo | posible | No cubre otros pasos lentos | equipo de demo | 2026-11-14 | propuesta | Medir la duración con el lote de ejemplo: baja dentro del umbral |

## Hallazgos colaterales

(opcional — borrar si no aplica; en este informe está vacío a propósito porque es un ejemplo mínimo.)

## Revisión independiente

Sin revisión independiente en esta versión inicial: pendiente de pedir al pasar a `revisado`.

## Fe de erratas

Sin erratas en la versión 1.

## Evidencias

- <a id="e1"></a> **E1** · tipo: código · referencia: `demo/app/recopilador.php:42@a1b2c3d` · capturada: 2026-11-13 10:30 UTC · persistente: no aplica (fuente estable en el snapshot).
- <a id="e2"></a> **E2** · tipo: medición · referencia: salida del perfil del lote de ejemplo · capturada: 2026-11-13 11:00 UTC · persistente: sí.
