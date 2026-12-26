# Contrato de Datos y Arquitectura — A-Maze-ing

## 1. Propósito

Este documento define las fronteras entre configuración, generación, exportación y visualización del proyecto. El generador disponible en `mazegen-1.0.0/` sirve como referencia de integración y como ejemplo del trabajo de los compañeros; no fija los nombres de métodos, clases ni atributos que deba tener nuestro generador.

La aplicación se ejecutará en terminal y dibujará el laberinto con caracteres y secuencias ANSI. La representación ANSI pertenece a la capa de visualización y no forma parte del modelo de datos ni del archivo de salida.

## 2. Responsabilidades

| Capa | Responsabilidad | No debe asumir |
|---|---|---|
| Configuración | Leer el archivo, convertir valores y validar sintaxis y reglas de configuración. | Conocer detalles internos del algoritmo o del dibujo ANSI. |
| Adaptador de generación | Traducir la configuración validada a los parámetros que acepte el generador del proyecto. | Pasar al generador opciones de presentación o de escritura de archivos. |
| Generador | Crear el laberinto y exponer su estructura, extremos y solución. | Imprimir la vista o escribir el archivo final de la aplicación. |
| Exportador | Serializar los datos del laberinto al formato de archivo requerido por el subject. | Depender del renderizador o incluir códigos ANSI. |
| Renderizador de terminal | Dibujar el laberinto y sus estados visuales en la terminal. | Cambiar la estructura del laberinto o definir su serialización. |
| Orquestador | Coordinar las capas, gestionar errores en el límite de la aplicación y cerrar recursos. | Contener la lógica interna de generación o de dibujo. |

### 2.1 Reparto de responsabilidades del equipo

| Responsable | Propiedad principal | Entregables y límites |
|---|---|---|
| `fradiaz` | Configuración, aplicación, salida y visualización de terminal. | Leer, parsear y validar la configuración; coordinar el flujo desde `a_maze_ing.py`; adaptar la configuración al contrato acordado con el generador; implementar el renderizador ANSI y sus interacciones; escribir el archivo oficial; mantener pruebas de configuración, exportación y visualización; coordinar la integración y el entorno. No implementa ni cambia unilateralmente los algoritmos internos del generador. |
| `saruiz-g` | Generación y lógica del laberinto. | Implementar los algoritmos de generación, los modos definidos para `PERFECT`, las reglas de conectividad y coherencia de paredes, el patrón `42` si lo exige el subject, y el cálculo de la solución; mantener pruebas de generación, modos, patrón, paredes y solución. Expone los datos acordados sin incorporar lógica de terminal ANSI ni de escritura del archivo de la aplicación. |
| Ambos | Contrato e integración. | Acordar y revisar los tipos, nombres, valores predeterminados, errores e invariantes de la interfaz entre configuración y generador; integrar temprano usando el mismo contrato; revisar mutuamente los cambios y comprobar el cumplimiento del subject. |

#### Acuerdos de colaboración

- El responsable del generador documenta la interfaz efectiva y cualquier limitación relevante antes de que la aplicación dependa de ella. El generador de ejemplo no sustituye este acuerdo.
- El responsable de la aplicación consume solo la interfaz acordada; el renderer no depende de las estructuras internas del algoritmo.
- Un cambio de contrato que afecte a ambas partes se acuerda entre ambos y se registra aquí antes de cambiar la implementación dependiente.
- Cada parte prueba primero su capa de forma aislada; después se ejecutan pruebas de integración sobre la grilla, la solución, el archivo y la vista ANSI.

## 3. Convenciones compartidas

- Las coordenadas son pares `(x, y)` de enteros, con origen `(0, 0)` en la esquina superior izquierda.
- `x` identifica la columna y crece hacia el Este; `y` identifica la fila y crece hacia el Sur.
- La grilla se indexa como `grid[y][x]`; su alto es `HEIGHT` y cada fila tiene `WIDTH` celdas.
- La representación canónica de una celda es una máscara entera de cuatro bits. Un bit a `1` indica que la pared correspondiente está cerrada; un bit a `0`, abierta.
- La asignación de bits debe coincidir con el formato exigido para el archivo: Norte `1`, Este `2`, Sur `4`, Oeste `8`.
- Las paredes compartidas por celdas vecinas deben ser coherentes. Los bordes exteriores deben respetar las reglas del subject.
- La grilla de máscaras es la fuente de verdad. Las filas hexadecimales, los caracteres visibles y los códigos ANSI son representaciones derivadas.

## 4. Contrato de configuración validada

El parser conserva las claves del archivo en mayúsculas, como en la implementación actual. Sus valores deben estar convertidos a tipos nativos antes de salir de la capa de configuración.

| Campo | Tipo | Regla |
|---|---|---|
| `WIDTH` | `int` | Ancho en celdas, válido según el subject y las capacidades del generador del proyecto. |
| `HEIGHT` | `int` | Alto en celdas, válido según el subject y las capacidades del generador del proyecto. |
| `ENTRY` | `tuple[int, int]` | Coordenadas `(x, y)` dentro de la grilla. |
| `EXIT` | `tuple[int, int]` | Coordenadas `(x, y)` dentro de la grilla y distintas de `ENTRY`. |
| `OUTPUT_FILE` | `str` | Destino del archivo oficial; solo lo consume la capa de exportación/orquestación. |
| `PERFECT` | `bool` | Modo solicitado por la configuración y definido por los requisitos del proyecto. |
| `SEED` | `int \| None` | Semilla explícita o ausencia de semilla. `None` permite que el generador elija su comportamiento no determinista. |
| `ALGORITHM` | `str \| None` | Algoritmo solicitado si el proyecto admite selección; si se omite, se aplica el valor predeterminado documentado por nuestro generador. |

La validación de coordenadas comprueba los límites y que entrada y salida sean distintas. Las restricciones adicionales que dependan de una característica del laberinto, como un patrón reservado, deben validarse donde esa característica sea conocida. No se adoptan límites de tamaño ni restricciones particulares solo porque existan en el generador de ejemplo.

`DISPLAY MODE` no forma parte del contrato de generación. Mientras la aplicación tenga una única vista de terminal ANSI, la elección de caracteres y colores es responsabilidad del renderizador, no una opción del archivo de configuración. Si se decide ofrecer más modos de presentación, se documentará como contrato independiente.

## 5. Frontera con el generador

El adaptador entrega al generador únicamente los parámetros que describen el laberinto: dimensiones, entrada, salida, modo, semilla y, si corresponde, algoritmo. No le entrega `OUTPUT_FILE` ni preferencias visuales.

La implementación puede organizarse como una clase/objeto con estado generado, como en el ejemplo de los compañeros, o con otra forma equivalente. La aplicación no debe depender de nombres concretos del ejemplo; ambas partes deben acordar una interfaz propia antes de integrarse.

Una vez terminada la generación, la información mínima compartida con las capas consumidoras es:

- Grilla rectangular de máscaras enteras, indexada como `[y][x]`.
- Coordenadas de entrada y salida.
- Solución válida entre esos extremos, expresada mediante pasos cardinales `N`, `E`, `S` y `W`.
- Celdas de cualquier patrón reservado que el proyecto requiera destacar; si no se aplica tal patrón, la capa consumidora no debe inventarlo.
- Avisos no fatales que la aplicación deba comunicar, si los hubiera.

La solución se mantiene en una única forma canónica. La lista de celdas recorridas puede derivarse de los pasos cuando la necesite el renderizador; no es obligatorio duplicarla en el resultado del generador. Del mismo modo, las filas hexadecimales se derivan de la grilla y no son un segundo estado obligatorio.

Los errores de parámetros imposibles o de generación se propagan como excepciones descriptivas. Las capas internas no imprimen mensajes ni finalizan el proceso.

## 6. Contrato del renderizador ANSI

El renderizador recibe los datos generados y el estado visual necesario para dibujar. Puede representar paredes, entrada, salida, solución y patrones requeridos por el proyecto; calcula la apariencia a partir del modelo y no modifica la grilla.

- Las secuencias ANSI se generan únicamente al escribir la vista en la terminal.
- Los códigos de color no se almacenan en la configuración del generador, la grilla, la solución ni el archivo oficial.
- Los caracteres usados para representar celdas y paredes pertenecen a la capa visual. Este contrato no impone una técnica concreta de teselado ni un glifo específico.
- La coordenada `(x, y)` debe corresponder a la misma celda que `grid[y][x]`.
- Mostrar u ocultar elementos visuales no puede alterar el laberinto ni el resultado exportado.

## 7. Contrato del archivo de salida

El exportador construye el archivo oficial a partir de la grilla y los metadatos requeridos por el subject. Mantiene el formato hexadecimal y el orden de campos especificado allí. Las filas hexadecimales se calculan desde las máscaras; no se obtienen del renderizador ANSI.

El archivo no contiene códigos ANSI, caracteres decorativos de la vista ni controles interactivos. Una modificación del renderizador no debe cambiar los bytes del archivo de salida para una misma generación.

## 8. Invariantes de integración

Antes de considerar una generación lista para renderizar o exportar, deben cumplirse estas condiciones:

- La grilla tiene `HEIGHT` filas y cada fila tiene `WIDTH` celdas.
- Cada celda contiene únicamente una máscara válida de cuatro bits.
- Las paredes compartidas entre celdas vecinas son coherentes.
- Entrada y salida están dentro de la grilla y son distintas.
- Cada paso de la solución atraviesa una pared abierta y el recorrido termina en la salida.
- La conversión a archivo y la conversión a vista parten de la misma grilla.

Las pruebas de integración deben verificar el contrato entre configuración y generador, el recorrido de la solución, la coherencia de las paredes y la independencia entre salida de terminal y archivo oficial.

## 9. Decisiones no fijadas por el generador de ejemplo

El ejemplo puede orientar la forma de separar generación, solución y estructura de grilla, pero no fija para este proyecto:

- Los nombres exactos de la clase, métodos, atributos o excepciones.
- La selección de algoritmos, valores predeterminados o reglas de los modos.
- Las dimensiones mínimas, las condiciones de patrones ni sus avisos.
- Los glifos, disposición de celdas, colores o controles de la terminal.

Esas decisiones se fijarán a partir del subject y de los acuerdos del equipo, y luego se reflejarán en este contrato antes de integrar implementaciones paralelas.
