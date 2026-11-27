# Arquitectura, Contratos de Datos y Plan de Trabajo — A-Maze-ing

## 1. Visión general y evolución de decisiones

Este documento recoge las decisiones arquitectónicas, los contratos de datos y la división de responsabilidades acordados para el proyecto A-Maze-ing en Python 3.10+. El diseño responde a una progresión incremental pensada para permitir el desarrollo en paralelo entre dos integrantes, garantizar el cumplimiento de los requisitos obligatorios y facilitar la extensión hacia los objetivos opcionales (bonus).

### Progresión de decisiones tomadas

1. **Desacoplamiento por fronteras de responsabilidad**: se dividió el sistema en dos bloques independientes unidos mediante contratos de datos explícitos, evitando dependencias circulares y permitiendo avanzar en paralelo sin conflictos de código.

2. **Representación de muros mediante máscaras de bits de 4 bits**: se adoptó una codificación binaria por celda alineada con la especificación hexadecimal del archivo de salida (`1` = muro cerrado, `0` = muro abierto), garantizando una única fuente de verdad compacta y determinista.

3. **Estructuras de intercambio basadas en diccionarios tipados**: se estableció que tanto la configuración validada como el resultado del generador se intercambien mediante diccionarios con tipos de datos ya normalizados, eliminando ambigüedades sintácticas entre capas.

4. **Separación de la solución en pasos cardinales y lista de coordenadas**: se decidió que el generador entregue simultáneamente la secuencia de pasos (`N`, `E`, `S`, `W`) para la serialización directa al archivo de salida y la lista ordenada de coordenadas (`x, y`) para simplificar el renderizado gráfico sin duplicar lógica de conversión.

5. **Elección de MiniLibX como motor visual y salida obligatoria en formato directo**: se definió el uso del wrapper Python de MiniLibX para la visualización interactiva y se confirmó que el archivo de salida debe escribirse estrictamente en el formato hexadecimal + metadatos exigido por el subject (reservando formatos como JSON únicamente para depuración interna opcional, nunca como sustituto del archivo oficial).

6. **Gestión regresiva de errores**: se acordó que las capas internas lancen excepciones descriptivas ante fallos de validación, generación o E/S, delegando en el punto de entrada (a_maze_ing.py) la captura final, la liberación segura de recursos y la emisión de mensajes claros al usuario.

## 2. División de responsabilidades del equipo

| Area / Bloque | Responsable | Alcance, pruebas y entregables principales |
|---------------|-------------|--------------------------------------------|
|Parseo, Representación Gráfica MLX y Salida| **fradiaz** | Lectura, parseo y validación inicial de la configuración hacia diccionario tipado; renderizado visual interactivo con MiniLibX a partir de lo que devuelvan los algoritmos (regenerar, mostrar/ocultar ruta, cambiar colores, etc.); escritura del archivo de salida y coordinación de la parte reutilizable/entorno según lo acordado; implementación de los tests unitarios de parseo, formato de salida y vista/interacción.|
| Algoritmos, Modos (True/False) y Patrón "42" | **saruiz-g** | Implementación de los algoritmos de generación del laberinto, validación de tamaño óptimo y definición/ubicación del patrón `"42"` (con aviso si el tamaño no permite representarlo), modos `PERFECT=True` y `PERFECT=False` (reglas de conectividad, esquinas/centro, bucles, callejones sin salida y límite de áreas abiertas `3x3`) y cálculo del camino más corto; implementación de los tests unitarios de algoritmos, modos, patrón `"42"` y coherencia de muros/solución. |

- Pruebas de integración tempranas: cada integrante valida su módulo con sus propios tests y, en cuanto existan las primeras estructuras/contratos funcionales, se ejecutan pruebas de integración conjuntas (incluyendo comprobaciones con maze_analyzer.py y el flujo completo en a_maze_ing.py) sin esperar al final del proyecto.

- Compromiso de revisión cruzada: aunque cada integrante lidera su bloque, ambos revisarán y comprenderán la totalidad del código para responder ante cualquier pregunta o modificación en vivo durante la evaluación.

## 3. Convenciones fundamentales y sistema de coordenadas

Para evitar errores de transposición entre la lógica interna, el archivo de salida y los píxeles de MiniLibX, todas las capas comparten estas reglas:

- Sistema de coordenadas (x, y):
    - El origen `(0, 0)` se sitúa en la esquina superior izquierda (Noroeste).
    - `x` representa la columna en el rango `[0, width - 1]` (crece hacia el Este).
    - `y` representa la fila en el rango `[0, height - 1]` (crece hacia el Sur).
    - El acceso matricial sigue la convención `[y][x]` (fila y, columna x).

- Codificación de muros por celda (máscara de 4 bits):
    - Cada celda almacena un entero entre `0` y `15` (`0x0` a `0xF`), donde el bit en `1` indica muro cerrado y `0` indica muro abierto:
        - Bit 0 (LSB, peso 1): Norte (`N`)
        - Bit 1 (peso 2): Este (`E`)
        - Bit 2 (peso 4): Sur (`S`)
        - Bit 3 (MSB, peso 8): Oeste (`W`)

- Invariante de coherencia vecinal:
    - Toda operación que abra o cierre un muro debe mantener simetría entre celdas adyacentes: el bit Este de (`x, y`) debe coincidir siempre con el bit Oeste de (`x + 1, y`), y el bit Sur de (x, y) debe coincidir con el bit Norte de (`x, y + 1`).
    - Los bordes exteriores del tablero mantienen sus muros perimetrales cerrados.

## 4. Contratos de datos entre capas

**Contrato 1: Entrada al Generador (Diccionario de configuración validada)**

La capa de configuración entrega al generador un diccionario con los valores ya convertidos y verificados:
    - `width` (`int`): ancho del laberinto en celdas (`> 0`).
    - `height` (`int`): alto del laberinto en celdas (`> 0`).
    - `entry` (`tuple[int, int]`): coordenadas (`x, y`) de entrada dentro de los límites.
    - `exit` (`tuple[int, int]`): coordenadas (`x, y`) de salida dentro de los límites y distintas de entry.
    - `perfect` (`bool`): `True` para laberinto perfecto (camino único, sin bucles); `False` para tablero jugable (conectividad total, centro y esquinas abiertos, al menos dos rutas independientes y callejones sin salida mínimos).
    - `seed` (`int | None`): semilla para reproducibilidad determinista; `None` si no se fija semilla.
    - `algorithm` (`str`, opcional): identificador del algoritmo de generación seleccionado (pensado para escalar al bonus).

Justificación: entregar tipos nativos ya validados evita que el módulo reutilizable mazegen dependa del formato textual del archivo config.txt o tenga que gestionar errores de parseo de cadenas.

**Contrato 2: Salida del Generador (Diccionario de resultado estructurado)**

El generador devuelve un diccionario con toda la información necesaria tanto para el exportador de archivos como para el renderizador gráfico MiniLibX:

- `grid` (`list[list[int]]`): matriz de dimensiones `height x width` donde cada elemento es la máscara de bits (`0..15`) de la celda `[y][x]`.
- `hex_rows` (`list[str]`): lista de `height` cadenas de longitud width con la representación hexadecimal en minúsculas/mayúsculas (`0–f`) de cada fila, derivada directamente de `grid`.
- `entry` (`tuple[int, int]`): coordenadas (`x, y`) de la celda de entrada.
- `exit` (`tuple[int, int]`): coordenadas (`x, y`) de la celda de salida.
- `path_steps` (`str`): secuencia de caracteres `'N'`, `'E'`, `'S'`, `'W'` que describe el camino más corto válido desde entry hasta exit.
- `path_coords` (`list[tuple[int, int]]`): secuencia ordenada de coordenadas (`x, y`) desde entry hasta exit inclusive, correspondiente al camino más corto.
- `pattern_42` (`set[tuple[int, int]]`): conjunto de coordenadas (`x, y`) de las celdas completamente cerradas (`0xF`) que forman el patrón `"42"`; será un conjunto vacío si el tamaño del tablero no permite dibujarlo.
- `metadata` (`dict[str, Any]`): metadatos informativos como `width`, `height`, `perfect` y `seed` efectiva utilizada.

Justificación:
- Separar `path_steps` y `path_coords` evita que la capa gráfica tenga que reconstruir coordenadas paso a paso en cada redibujado de MiniLibX y, al mismo tiempo, permite al exportador escribir directamente la cadena `N/E/S/W` exigida.
- Incluir tanto `grid` (máscaras enteras) como `hex_rows` permite que MiniLibX opere con operaciones de bits rápidas en memoria mientras el exportador serializa las filas hexadecimales sin lógica adicional.
- Exponer `pattern_42` explícitamente permite a MiniLibX aplicar colores específicos al patrón `"42"` y excluir esas celdas de las comprobaciones de conectividad o callejones sin salida.

**Contrato 3: Archivo de salida obligatorio (OUTPUT_FILE)**

El exportador serializa el resultado siguiendo estrictamente la especificación del subject:

1. `height` líneas correspondientes a `hex_rows` (una fila por línea, cada celda como un dígito hexadecimal).
2. Una línea en blanco.
3. Una línea con las coordenadas de entrada (`x,y`).
4. Una línea con las coordenadas de salida (`x,y`).
5. Una línea con path_steps (`N`, `E`, `S`, `W`).
6. Todas las líneas terminadas exclusivamente en `\n`.

## 5. Estrategia de gestión de errores (flujo regresivo)

- Propagación controlada: ninguna capa interna (configuración, generador, exportador o renderizador) debe terminar abruptamente el proceso ni imprimir errores no controlados por su cuenta. En su lugar, lanzan excepciones específicas y descriptivas ante condiciones inválidas (archivo ilegible, claves faltantes, coordenadas fuera de rango o colisionando con el patrón `"42"`, fallos de escritura o inicialización gráfica).
- Frontera única en `a_maze_ing.py`: el punto de entrada captura las excepciones de forma ordenada, asegura el cierre limpio de archivos y ventanas mediante context managers o rutinas de limpieza, muestra un mensaje comprensible al usuario y finaliza con un estado de salida controlado.

## 6. Hoja de ruta incremental hasta el Bonus

1. **Fase 1 — Cimientos y entorno**: configurar repositorio, `.gitignore`, `Makefile` (`install`, `run`, `debug`, `clean`, `lint`, `lint-strict`), configuración base y validación de tipos (`mypy` + `flake8`).
2. **Fase 2 — Contratos y esqueleto**: implementar el validador de configuración y un stub del generador que devuelva el diccionario de contrato fijo para desbloquear simultáneamente el exportador y la ventana MiniLibX.
3. **Fase 3 — Motor de generación y validación**: desarrollar el generador reproducible con semilla, estampado del patrón `"42"` (con aviso si no cabe), restricción anti-`3x3`, modos `PERFECT=True` y `PERFECT=False`, y búsqueda del camino más corto, verificando cada salida con `maze_analyzer.py`.
4. **Fase 4 — Visualización interactiva MLX**: completar el renderizado de muros, entrada, salida, patrón `"42"` y ruta más corto, junto con los controles interactivos (regenerar, alternar ruta, rotar colores y salir limpiamente).
5. **Fase 5 — Empaquetado y documentación**: aislar la clase `MazeGenerator` en el paquete distribuible `mazegen-*` (`.whl` / `.tar.gz`), verificar su instalación en entorno virtual limpio y redactar `LICENSE.md` y `README.md` completo.
6. **Fase 6 — Funcionalidades Bonus**: incorporar tablero sin callejones sin salida en modo no perfecto (`--max-dead-ends 0`), soporte para múltiples algoritmos de generación y animación paso a paso durante la construcción del laberinto.
