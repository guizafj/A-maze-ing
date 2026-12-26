# Bitácora de Desarrollo — Project A-Maze-ing

## 1. Arquitectura del Proyecto y Principios de Diseño

### 1.1 Orquestación y Separación de Responsabilidades
- **Punto de Entrada (`a_maze_ing.py`)**: Funciona como el orquestador principal. Su única responsabilidad en la fase inicial es recibir los argumentos de la CLI (`sys.argv`), invocar la validación de configuración y actuar como la **frontera unificada de captura de excepciones**.
- **Módulo de Lectura y Parsing (`entry_point.py`)**: Se encarga exclusivamente de leer el archivo de configuración, limpiar líneas, descomponer clave-valor, validar duplicados, castear a tipos de datos nativos de Python y comprobar límites y presencia de parámetros.

### 1.2 Entorno y Gestión de Paquetes
- Se utiliza `uv` como gestor de paquetes.
- La dependencia local `mlx-2.2-py3-none-any.whl` se ubica dentro de la carpeta `./wheels/` y se registra mediante:
  ```bash
  uv add ./wheels/mlx-2.2-py3-none-any.whl
  ```
  Esto permite que `pyproject.toml` mantenga la referencia local y `make install` ejecute `uv sync --group dev` de manera reproducible.

---

## 2. Decisiones Técnicas y Avances Realizados

1. **Gestión Regresiva de Errores (Cero Crashes)**:
   - Las funciones internas (`parser_line`, `validate_input`, `cast_values_to_dict`) **nunca atrapan excepciones para imprimirlas con `print()`**, ya que esto silencia el error y evita la propagación (*stack unwinding*).
   - Las funciones internas lanzan excepciones explícitas (`ValueError`, `SyntaxError`, `OSError`).
   - `main()` en `a_maze_ing.py` captura `except Exception as error:` para informar de cualquier fallo al usuario final sin trazas de depuración (*tracebacks*).

2. **Lectura e Inspección en Dos Fases**:
   - **Fase Sintáctica**: `parse_line(line)` analiza una sola cadena. Ignora comentarios (`#`) y líneas en blanco devolviendo `None`. Si la línea carece de `=` o formato clave-valor válido, lanza `SyntaxError`. Si es válida, devuelve `(clave, valor)`.
   - **Fase de Ensamblado y Casteo**: `validate_input(path)` itera el archivo, invoca `parse_line`, valida que la clave no exista previamente en `raw_config: dict[str, str]` (si existe, lanza `ValueError("clave duplicada")`) y acumula los valores limpios.

3. **Casteo Directo y Mutación de Diccionario**:
   - Para modificar los valores en el diccionario sin perder las referencias, se utiliza el método `.update({key: value})` dentro de `cast_values_to_dict`, convirtiendo las cadenas a `int`, `tuple[int, int]` y `bool`.
   - `convert_coords` realiza `numbers.split(",")` sin limitar a 1 división para garantizar la detección de errores de formato cuando se ingresan más o menos de 2 coordenadas.

4. **Tratamiento de `SEED` (Semilla Opional)**:
   - Se acordó que si `SEED` no está presente en `config.txt`, el parser inyectará automáticamente `"SEED": None` en el diccionario retornado. Esto garantiza que el motor del generador reciba un contrato homogéneo sin necesidad de comprobaciones defensivas posteriores.

5. **Uso de `OUTPUT_FILE`**:
   - El parser valida `OUTPUT_FILE` como clave obligatoria. Sin embargo, esta clave se reserva para el orquestador y el exportador del archivo oficial, sin necesidad de pasarse como argumento al motor del generador del laberinto.

---

## 3. Diagramas de Flujo y Arquitectura (Mermaid)

### Diagrama 1: Flujo General de Validación y Control de Errores

```mermaid
graph TD
    A["sys.argv en a_maze_ing.py"] -->|1. Verifica argumentos| B{"len(sys.argv) == 2?"}
    B -->|No| C["Imprime mensaje de uso"]
    B -->|Sí| D["try: validate_input(sys.argv[1])"]
    D -->|2. Lectura y parseo| E["entry_point.py"]
    E -->|Error sintáctico / duplicado / E/S| F["raise Exception (SyntaxError/ValueError/OSError)"]
    F -.->|Propagación automática| G["except Exception as error en main()"]
    G --> H["Imprime mensaje limpio al usuario"]
    E -->|Éxito| I["Retorna dict de configuración listo"]
```

### Diagrama 2: Responsabilidades Divididas en el Parsing (`entry_point.py`)

```mermaid
flowchart TD
   subgraph ParseLine["Inspección de una línea: parser_line"]
      P1["Recibe una línea"] --> P2{"¿Está vacía o es comentario?"}
      P2 -->|Sí| P3["Devuelve None"]
      P2 -->|No| P4["Divide por el primer ="]
      P4 --> P5{"¿Hay exactamente clave y valor?"}
      P5 -->|No| P6["Lanza error de sintaxis"]
      P5 -->|Sí| P7["Devuelve (clave, valor)"]
   end

   subgraph ValidateInput["Ensamblado: validate_input"]
      V1["Abre el archivo"] --> V2["Lee la siguiente línea"]
      V2 --> V3["Llama a parser_line"]
      V3 --> V4{"¿Resultado es None?"}
      V4 -->|Sí| V2
      V4 -->|No| V5{"¿La clave ya existe?"}
      V5 -->|Sí| V6["Lanza error por clave duplicada"]
      V5 -->|No| V7["Guarda clave y valor en raw_config"]
      V7 --> V2
   end
```

### Diagrama 3: Validación Completa de Límites, Claves Obligatorias y Seed

```mermaid
flowchart TD
   A["Configuración casteada"] --> B{"¿Están las seis claves obligatorias?"}
   B -->|No| C["Error: falta una clave obligatoria"]
   B -->|Sí| D{"¿WIDTH y HEIGHT son positivos?"}
   D -->|No| E["Error: dimensiones inválidas"]
   D -->|Sí| F{"¿ENTRY y EXIT están dentro de los límites?"}
   F -->|No| G["Error: coordenadas fuera del laberinto"]
   F -->|Sí| H{"¿ENTRY es distinta de EXIT?"}
   H -->|No| I["Error: entrada y salida coinciden"]
   H -->|Sí| J{"¿Se proporcionó SEED?"}
   J -->|No| K["Establece SEED como None"]
   J -->|Sí| L["Conserva SEED como entero"]
   K --> M["Retorna configuración validada"]
   L --> M
```

---

## 4. Registro de Dudas y Respuestas Clave

| Duda / Cuestión Planteada | Respuesta / Solución Aceptada |
|---------------------------|-------------------------------|
| **¿Cómo usar `mlx-2.2-py3-none-any.whl` con `uv` sin dejarlo en la raíz?** | Mover el `.whl` a una carpeta `./wheels/` y ejecutar `uv add ./wheels/mlx-2.2-py3-none-any.whl`. La ruta se registra en `pyproject.toml`. |
| **¿Dónde se almacena el resultado de `.split()` en Python?** | Retorna una lista nativa (`list`). Se accede por índice (`[0]` para la clave, `[1]` para el valor) y su tamaño se verifica con `len()`. |
| **¿Por qué capturar errores con `print()` dentro de `validate_input` rompía el flujo?** | Al hacer `except SyntaxError:` y luego `print(error)`, la excepción se consumía en ese punto, silenciando el fallo y dejando que el bucle continuara procesando líneas corruptas. |
| **¿Existe riesgo de dependencia circular al propagar errores a `a_maze_ing.py`?** | No. `a_maze_ing.py` importa `entry_point.py`. Cuando `entry_point.py` lanza una excepción, Python desapila llamadas hacia `a_maze_ing.py` sin que el parser necesite importar nada del módulo principal. |
| **¿Por qué usar `except Exception` en `main()`?** | `Exception` es la clase base de todas las excepciones de aplicación (`ValueError`, `SyntaxError`, `OSError`). Atrapar `Exception` en `main()` garantiza que ningún error interno provoque un colapso con traceback. |
| **¿Por qué reasignar `value` en un bucle `for key, value in dict.items()` no actualizaba el diccionario?** | `value` es una variable local en el ámbito del bucle. Modificar esa variable no altera la asociación en la estructura. Se requiere `dict.update({key: new_value})` o `dict[key] = new_value`. |

---

## 5. Tareas Pendientes (Próxima Sesión)

1. **Implementación de Comprobación de Claves Obligatorias**:
   - Verificar la presencia de `WIDTH`, `HEIGHT`, `ENTRY`, `EXIT`, `OUTPUT_FILE`, `PERFECT`.
2. **Implementación de Validación Semántica de Límites**:
   - Comprobar $\text{WIDTH} > 0$ y $\text{HEIGHT} > 0$.
   - Comprobar $0 \le x < \text{WIDTH}$ y $0 \le y < \text{HEIGHT}$ para `ENTRY` y `EXIT`.
   - Comprobar $\text{ENTRY} \neq \text{EXIT}$.
3. **Inyección por defecto de `SEED`**:
   - Inyectar `"SEED": None` si no vino presente en la configuración.
4. **Retorno definitivo del diccionario validado** al orquestador `a_maze_ing.py`.

## 6. Actualización del contrato de datos y la visualización (2026-12-26)

Se actualiza `Contract.md` para continuar el desarrollo con una visualización en terminal mediante caracteres y secuencias ANSI. El generador disponible de ejemplo sirve para observar una posible organización entre generación, grilla y solución, pero no define la API ni las reglas del generador que implementará el equipo.

### Decisiones vigentes

1. **La grilla es la fuente de verdad**: el modelo compartido conserva una grilla rectangular de máscaras enteras de cuatro bits, indexada como `grid[y][x]`. La vista de terminal y la serialización hexadecimal se derivan de ella.
2. **Responsabilidades separadas**: el generador produce el laberinto y su solución; el exportador crea el archivo oficial; el renderizador dibuja en terminal. Ni los códigos ANSI ni los caracteres de visualización entran en el modelo o en el archivo.
3. **Solución sin datos redundantes obligatorios**: se conserva una secuencia cardinal como representación canónica del camino. El renderizador puede derivar las celdas recorridas; no se requiere duplicar esa lista ni las filas hexadecimales en la salida del generador.
4. **Configuración independiente de la presentación**: `OUTPUT_FILE` se reserva para la aplicación/exportador. `DISPLAY MODE` no forma parte del contrato mientras solo exista la vista ANSI; los parámetros visuales pertenecen al renderizador.
5. **Integración desacoplada del ejemplo**: antes de integrar el generador propio, el equipo debe acordar nombres y tipos de su API. Los mínimos de tamaño, defaults, algoritmos y políticas de patrones se deciden según el subject y la implementación acordada, no por copiar restricciones del ejemplo.

### Decisiones históricas supersedidas

- El uso de MiniLibX como motor visual deja de ser el enfoque acordado para esta etapa; la vista prevista es de terminal ANSI.
- No se exige que el generador devuelva un diccionario ni campos duplicados como filas hexadecimales y coordenadas de ruta.
- Los nombres concretos y los métodos de `mazegen-1.0.0/` son ilustrativos, no parte del contrato público del proyecto.

### Pendiente de integración

- Acordar la API concreta del generador propio conforme a `Contract.md`.
- Adaptar el flujo entre configuración validada, generador, exportador y renderizador.
- Definir y probar los caracteres, colores y estrategia de redibujado de la terminal, sin fijarlos en el modelo de datos.
- Resuelto el 2026-12-26: retirar la dependencia `mlx` y su wheel local, ya que la visualización será ANSI y no hay imports de `mlx` en el código de la aplicación.
- Añadir pruebas de integración para las invariantes de grilla, solución, exportación y separación de ANSI.

## 7. Retirada de MiniLibX y verificación del entorno (2026-12-26)

Se eliminó `mlx` de las dependencias del proyecto porque la visualización acordada se hará en terminal ANSI. El wheel estaba en una ruta local ausente del repositorio y excluida por `.gitignore`, lo que impedía que otros clones resolvieran el entorno. Se regeneraron `uv.lock` y `requirements.txt` sin esa dependencia.

### Comprobaciones

- `make tests`: correcto, 90 pruebas pasan después de actualizar el lockfile.
- `make lint`: bloqueado por flake8 en `parser_argument/__init__.py` (`F401`, import de `validate_input` no usado según flake8).
- mypy ejecutado por separado: informa 64 errores existentes, incluidos retornos opcionales incompatibles con el uso, una asignación incorrecta en `a_maze_ing.py` y tests sin anotaciones.

### Pendiente para habilitar CI y reglas requeridas en PR

- Resolver el baseline de flake8 y decidir si mypy se incorporará como check obligatorio ahora o después de corregir sus errores.
- Añadir un workflow que ejecute al menos las pruebas en pull requests a `main` y en pushes a `main`.
- Publicar el workflow y luego marcar su check como requerido en las reglas de `main`.
- Integrar los cambios de `docs` a `main` mediante PR; actualizar otras ramas desde `main` después de la integración para evitar divergencias paralelas.
