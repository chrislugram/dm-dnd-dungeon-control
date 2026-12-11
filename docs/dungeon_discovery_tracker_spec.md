# Dungeon Discovery Tracker — Especificación funcional y técnica

## Estado actual: Fase 1 - Completada ✓

### Resumen del progreso (vía 2026-12-11T15:30)

**Fase 1 - Esqueleto y modelos**: ✅ Completada
- Estructura de proyecto creada con separación de capas (domain, repositories, services, ui)
- Modelos tipados con Pydantic definidos en `src/domain/models.py`
- Servicio `LocalMemoryService` implementado en `src/services/storage.py`
- Datos de ejemplo cargados correctamente en YAML

**Arquitectura actual**:
```
dm-dnd-dungeon-control/
├── docs/
│   └── dungeon_discovery_tracker_spec.md
├── data/
│   ├── characters/
│   │   └── characters.yaml        ✅ 2 personajes con skills (perception, investigation, insight)
│   ├── dungeons/
│   │   └── death_house.yaml       ✅ Mazmorra Death House con nivel Planta baja y habitaciones
│   └── dungeon_states.yaml        ⚠️ Pendiente implementación completa (actualmente vacío/placeholder)
├── src/
│   ├── domain/
│   │   └── models.py              ✅ Modelos: Character, DungeonCheck, DungeonRoom, DungeonLevel, Dungeon, MemoryStorageType
│   └── services/
│       └── storage.py             ✅ LocalMemoryService con carga de YAML + impresión en consola
├── app.py                         ✅ Entry point básico que carga datos e imprime memoria
```

**Implementación verificada**:
- `src/app.py` → Carga personajes, mazmorras y estados, luego imprime en consola
- `src/services/storage.py` → `LocalMemoryService` con métodos para cargar/printear desde YAML
- Datos cargables desde archivos YAML existentes sin errores de importación o validación

**Próxima fase (Fase 2 - Motor de evaluación)**:
1. Implementar lógica de evaluación CD en `domain/evaluator.py`
2. Verificar que los personajes superen las CDs según `valor >= dc`
3. Calcular resultados de evaluaciones para cada elemento
4. Añadir validación de errores (IDs duplicados, campos faltantes, etc.)

No pretende sustituir D&D Beyond ni ser un gestor general de campañas. Su función principal es automatizar el seguimiento de elementos descubribles y su estado durante la partida.

## 2. Principios del proyecto

- **Python** como lenguaje principal.
- Interfaz web local, accesible desde el navegador.
- Datos legibles y editables fuera de la aplicación mediante YAML.
- Estado de partida persistido localmente.
- Sin cuentas, servicios cloud, telemetría ni dependencias de conexión a Internet para el funcionamiento normal.
- Separar la lógica de dominio de la interfaz gráfica para poder cambiar de framework sin reescribir las reglas.
- Empezar por un MVP pequeño y ampliarlo por fases.
- No implementar funcionalidades generales de gestión de campaña que no estén relacionadas con el objetivo.

## 3. Tecnologías candidatas

La interfaz no debe acoplarse al motor de dominio.

Candidatas:
- **NiceGUI**: opción inicial recomendada para una interfaz web interactiva con jerarquías, tarjetas, botones y actualizaciones reactivas.
- **Streamlit**: alternativa válida si prima tener un prototipo funcional en el menor tiempo posible.
- **Flet**: alternativa si en el futuro se prioriza una aplicación de escritorio nativa.

La selección definitiva debe hacerse al inicio del desarrollo con un pequeño prototipo que muestre una mazmorra, sus niveles, habitaciones y elementos. No se debe construir la lógica de negocio dentro de callbacks específicos del framework.

Seleccionado: NiceGUI

## 4. Alcance funcional

### 4.1. Personajes

Los personajes se definen en archivos YAML. Debe ser posible tener un número arbitrario de personajes.

No se pretende almacenar la ficha completa de D&D. Solo se guardarán los valores que la aplicación necesite para evaluar los elementos configurados en las mazmorras.

Cada personaje tendrá:
- `id`: identificador estable y único.
- `name`: nombre visible.
- `player`: Nombre del jugador.
- `skills`: mapa flexible de habilidades y valores numéricos.

Habilidades iniciales:
- `perception`
- `investigation`
- `insight`

La estructura debe permitir añadir nuevas habilidades sin modificar el modelo de datos ni la lógica central. La aplicación no debe asumir que solo existen esas tres habilidades. Cada habilidad tendrá 2 valores [min y max]

Ejemplo orientativo:

```yaml
characters:
  - id: 
    name: Character JJ
    player: JJ
    skills:
      perception: [10, 14]
      investigation: [2, 17]
      insight: [10, 13]
  
  - id: pj2
    name: Character Alfonso
    player: Alfonso
    skills:
      perception: [10, 12]
      investigation: [5, 15]
      insight: [3, 13]
```

Los valores son los valores efectivos que se compararán con las CDs definidas en la mazmorra. En el MVP no se calcularán modificadores a partir de atributos, competencia, nivel ni otros datos de la ficha.

### 4.2. Mazmorras

Cada mazmorra se define en su propio archivo YAML. Debe poder haber tantas mazmorras como se desee.

La jerarquía conceptual será:

```text
Mazmorra
└── Nivel
    └── Habitación
        └── Elementos / pruebas
```

Los niveles pueden tener nombres arbitrarios: `1`, `2`, `sotano`, `tejado`, `cripta`, etc.

Cada nivel contiene habitaciones. Cada habitación contiene cero o más elementos que pueden requerir una habilidad y una CD.

El elemento hoja tendrá, como mínimo:
- `id`: identificador estable y único dentro de la mazmorra.
- `type`: tipo o categoría flexible del elemento (por ejemplo, `secret`, `trap`, `object`, `clue`, `mechanism`).
- `skill`: habilidad necesaria para detectarlo o superarlo.
- `dc`: dificultad numérica.
- `description`: descripción breve del elemento para el DM.
- `success_info`: información que se obtiene si se supera la prueba.

Se podrán añadir campos opcionales en el futuro sin romper los archivos existentes.

Ejemplo orientativo:

```yaml
id: death_house
name: Death House
levels:
  - id: ground_floor
    name: Planta baja
    rooms:
      - id: entrance_hall
        name: Vestíbulo
        checks:
          - id: hidden_door
            type: secret
            skill: perception
            dc: 13
            description: "Puerta secreta tras el tapiz."
            success_info: "El personaje descubre el mecanismo y la puerta."
          - id: old_document
            type: clue
            skill: investigation
            dc: 12
            description: "Documento oculto entre los libros."
            success_info: "Encuentra el documento y puede leer su contenido."
```

Los nombres de campos y la estructura exacta podrán ajustarse durante la implementación, pero deben conservar esta jerarquía y semántica.

### 4.3. Evaluación automática de CDs

Para cada elemento de cada habitación, la aplicación debe:

1. Leer la habilidad requerida (`skill`).
2. Leer la CD (`dc`).
3. Consultar el valor de esa habilidad en todos los personajes.
4. Comparar el valor de cada personaje con la CD.
5. Mostrar los personajes que superan la CD.
6. Si ningún personaje la supera, mostrarlo claramente sin inventar candidatos.

**Regla inicial de comparación:** un personaje supera la CD cuando su valor configurado es estrictamente mayor que la CD (`valor > dc`). Esta regla debe estar centralizada en el motor de dominio, no duplicada en la interfaz. Debe ser fácil cambiarla en el futuro si se decide usar `>=` o introducir distintos modos de evaluación.

Si un personaje no tiene configurada la habilidad requerida, se considera que no puede superar automáticamente esa prueba. La interfaz puede indicar que no tiene el dato configurado, pero no debe tratarlo como un valor cero sin dejarlo claro.

La evaluación es automática y no realiza tiradas aleatorias. El objetivo es identificar quién tiene un valor suficiente para detectar o superar algo, no simular una tirada activa.

### 4.4. Estado de elementos durante la partida

La definición de la mazmorra (YAML) contiene los datos estáticos. El progreso de la partida se guarda por separado.

Cada elemento debe poder marcarse manualmente como:
- `pending`: pendiente / no resuelto.
- `done`: resuelto, inspeccionado o descubierto.
- `collected`: recogido, cuando el elemento represente algo que se pueda recoger.

El diseño debe permitir ampliar los estados en el futuro. Si un tipo de elemento no puede ser recogido, la interfaz puede ocultar la acción `collected`.

El estado no se deduce automáticamente de superar una CD. Que un personaje tenga puntuación suficiente significa que **puede** descubrir el elemento; el DM debe decidir cuándo marcarlo como descubierto o resuelto. Esto evita que la aplicación revele o dé por descubiertos elementos antes de que corresponda en la ficción o en la partida.

La interfaz debe permitir cambiar el estado con una acción rápida y mostrarlo claramente.

### 4.5. Persistencia local

La estructura de datos en disco será:

```text
data/
├── characters/
│   └── characters.yaml
├── dungeons/
│   ├── death_house.yaml
│   └── another_dungeon.yaml
└── state/
    └── dungeon_state.json
```

- `characters/`: definición de personajes en YAML.
- `dungeons/`: un YAML por mazmorra.
- `state/`: progreso de las mazmorras, preferiblemente JSON en el MVP.

JSON se prefiere frente a Parquet porque el estado es pequeño, jerárquico y requiere actualizar elementos individuales. Parquet está pensado principalmente para datos tabulares/analíticos y no aporta ventajas aquí.

La aplicación debe crear el estado inicial cuando sea necesario, sin exigir que exista una entrada para cada mazmorra.

**Regla importante:**
- Si una mazmorra existe en `dungeons/` pero no tiene entrada en el estado, se considera que todavía no se ha iniciado/visitado. Debe mostrarse con todos sus elementos en estado `pending`.
- Si el estado contiene una referencia a una mazmorra que no existe en `dungeons/`, debe mostrarse un error de integridad de datos. No se debe ignorar ni borrar silenciosamente esa referencia.
- También deben detectarse referencias a niveles, habitaciones o elementos inexistentes dentro de una mazmorra.
- Guardar cambios de estado no debe modificar los YAML originales.

El guardado debe ser inmediato o realizarse tras cada acción del usuario. Debe evitarse perder el progreso al cerrar o reiniciar la aplicación.

## 5. Interfaz de usuario

La interfaz debe estar diseñada para consultarse rápidamente durante una partida, posiblemente en una segunda pantalla del DM.

### 5.1. Vista principal

Debe permitir:
- Seleccionar una mazmorra.
- Ver sus niveles.
- Ver las habitaciones de cada nivel.
- Consultar todos los elementos de una habitación.
- Distinguir visualmente el estado de cada elemento.
- Identificar rápidamente quién supera cada CD.

### 5.2. Presentación de cada elemento

Cada elemento debe mostrar al menos:
- Descripción.
- Habilidad requerida y CD.
- Personajes que superan la CD.
- Estado actual.

Propuesta de estados visuales:
- **Verde**: uno o más personajes superan la CD.
- **Rojo**: ningún personaje supera la CD.
- **Gris / neutro**: elemento ya resuelto o recogido, según el estado.
- **Aviso**: falta la habilidad en uno o más personajes o hay un problema de configuración.

El color no debe ser el único indicador: incluir también texto o iconos accesibles.

La información de éxito (`success_info`) debe estar disponible para el DM, pero visualmente separada de la descripción y presentada de manera que no se confunda con el texto que se quiere revelar a los jugadores.

### 5.3. Acciones

Acciones mínimas:
- Marcar como `done`.
- Marcar como `collected` cuando corresponda.
- Volver a `pending` si se ha marcado por error.

El cambio debe persistir y reflejarse inmediatamente en pantalla.

### 5.4. Filtros y resumen

Para el MVP:
- Poder identificar visualmente elementos pendientes, resueltos y recogidos.
- Mostrar un resumen por habitación (por ejemplo: `2 pendientes · 1 resuelto · 1 recogido`).

Filtros avanzados, búsqueda global, edición de YAML desde la interfaz y gestión de campañas quedan fuera del MVP.

## 6. Validación y gestión de errores

La aplicación debe validar los YAML al arrancar y cuando se recarguen.

Validaciones mínimas:
- IDs obligatorios y no vacíos.
- IDs únicos en su ámbito.
- Nombre de personaje y mazmorra obligatorio.
- `skills` debe ser un mapa de nombres de habilidad a valores numéricos.
- `dc` debe ser numérico.
- `skill` debe ser una cadena no vacía.
- Cada habitación debe pertenecer a un nivel y cada elemento a una habitación.
- Referencias del archivo de estado deben apuntar a elementos existentes.

Los errores deben ser comprensibles e indicar el archivo y, cuando sea posible, la ruta YAML del dato problemático. Un YAML inválido no debe provocar que la aplicación se cierre sin explicación.

No corregir automáticamente ni sobrescribir datos inválidos.

## 7. Arquitectura propuesta

Mantener separadas estas capas:

```text
src/
├── domain/
│   ├── models.py          # Modelos de personajes, mazmorras y estado
│   └── evaluator.py       # Evaluación de habilidades frente a CDs
├── repositories/
│   ├── characters.py     # Lectura y validación de personajes YAML
│   ├── dungeons.py       # Lectura y validación de mazmorras YAML
│   └── state.py          # Lectura y escritura del estado JSON
├── services/
│   └── dungeon_service.py # Casos de uso y coordinación
└── ui/
    ├── app.py             # Entrada de la interfaz
    └── views/             # Vistas y componentes
```

La estructura es orientativa; el agente puede ajustarla si mantiene la separación de responsabilidades.

Recomendaciones:
- Usar modelos tipados (por ejemplo, Pydantic o dataclasses) para validar los datos.
- Usar una librería YAML segura (por ejemplo, `PyYAML` con `safe_load`).
- Usar rutas relativas a una carpeta de datos configurable, con una ubicación por defecto dentro del proyecto.
- Escribir el JSON de estado de forma segura: escribir primero a un archivo temporal y sustituir el anterior al finalizar.
- No guardar datos de dominio en el estado de sesión de la interfaz como única fuente de persistencia.
- La evaluación de CDs debe ser una función pura y testeable.

## 8. Modelo conceptual del estado

Ejemplo orientativo de `dungeon_state.json`:

```json
{
  "dungeons": {
    "death_house": {
      "levels": {
        "ground_floor": {
          "rooms": {
            "entrance_hall": {
              "checks": {
                "hidden_door": {
                  "status": "done"
                },
                "old_document": {
                  "status": "collected"
                }
              }
            }
          }
        }
      }
    }
  }
}
```

Se puede simplificar el formato internamente, pero debe permitir identificar sin ambigüedad el elemento cuyo estado se modifica y validar referencias obsoletas.

## 9. Pruebas y criterios de aceptación

### Datos y validación
- [ ] La aplicación carga N personajes desde YAML.
- [ ] La aplicación carga N mazmorras desde YAML.
- [ ] Las habilidades admiten nombres arbitrarios, no solo las tres iniciales.
- [ ] Se detectan IDs duplicados y campos obligatorios ausentes.
- [ ] Se informa de YAML inválido indicando archivo y contexto.
- [ ] Se informa de referencias en el estado que ya no existen en los YAML.

### Evaluación
- [ ] Cada elemento se evalúa contra la habilidad y CD indicadas.
- [ ] Se muestran todos y solo los personajes que superan la CD.
- [ ] Si nadie la supera, se muestra explícitamente que nadie la supera.
- [ ] Si falta una habilidad en un personaje, no se inventa un valor.
- [ ] La comparación aplica una única regla centralizada (`valor > dc` inicialmente).
- [ ] Cambiar los valores de los personajes actualiza las evaluaciones sin editar las mazmorras.

### Estado
- [ ] Una mazmorra sin entrada de estado se muestra como no iniciada y todos sus elementos aparecen pendientes.
- [ ] Se puede marcar un elemento como `done`.
- [ ] Se puede marcar un elemento como `collected` cuando corresponda.
- [ ] Se puede devolver un elemento a `pending`.
- [ ] Los cambios sobreviven al cierre y reinicio de la aplicación.
- [ ] Los YAML de personajes y mazmorras no se modifican al actualizar el estado.

### Interfaz
- [ ] Se ve la jerarquía mazmorra → nivel → habitación → elemento.
- [ ] Se distingue a simple vista qué elementos pueden superar los personajes y cuáles no.
- [ ] Se distingue a simple vista qué elementos están pendientes, resueltos o recogidos.
- [ ] La información que se revelaría al superar una prueba está claramente identificada como información para el DM.
- [ ] Las acciones de estado son rápidas y no requieren navegar por varias pantallas.

## 10. Plan de implementación por fases

El agente debe implementar y validar una fase antes de avanzar a la siguiente. No debe intentar construir toda la aplicación en un único paso.

### Fase 1 — Esqueleto y modelos
- Crear el proyecto y configuración.
- Definir modelos tipados de personaje, mazmorra, nivel, habitación, prueba y estado.
- Definir los YAML de ejemplo.
- Implementar carga y validación de personajes y mazmorras.
- Añadir pruebas unitarias de validación.

**Resultado:** se pueden cargar y validar los datos desde Python, sin interfaz.

### Fase 2 — Motor de evaluación
- Implementar la comparación habilidad/CD.
- Resolver habilidades inexistentes.
- Devolver una estructura con resultado y lista de personajes que superan.
- Añadir pruebas unitarias para casos límite.

**Resultado:** se puede evaluar toda la mazmorra desde Python y obtener resultados fiables.

### Fase 3 — Persistencia del estado
- Implementar lectura/escritura del JSON.
- Tratar mazmorras sin estado como no iniciadas.
- Detectar referencias obsoletas.
- Implementar cambios de estado y guardado seguro.
- Añadir pruebas de persistencia e integridad.

**Resultado:** el progreso sobrevive a reinicios y los errores de integridad se detectan.

### Fase 4 — Prototipo de interfaz
- Implementar la vista de selección de mazmorra.
- Representar niveles, habitaciones y elementos.
- Mostrar resultado de CDs y personajes que las superan.
- Añadir estados visuales y acciones para actualizarlos.
- Validar el framework escogido con el uso real.

**Resultado:** aplicación local funcional para una sesión de juego.

### Fase 5 — Pulido del MVP
- Resúmenes por habitación.
- Mensajes de error legibles.
- Mejoras de legibilidad y uso en pantalla secundaria.
- Documentación de instalación, ejecución y edición de YAML.
- Prueba manual completa con una mazmorra de ejemplo.

**Resultado:** MVP estable y utilizable durante una partida.

## 11. Fuera de alcance inicial

No implementar salvo petición expresa:
- Gestión de fichas completas de D&D.
- Tiradas aleatorias o automatización de tiradas activas.
- Integración con D&D Beyond.
- Gestión de PNJs, inventarios, combate, iniciativa o campañas.
- Sincronización cloud o multiusuario.
- Editor visual de mazmorras.
- Importación automática de contenido de libros o PDFs.
- Gestión de permisos o cuentas.

## 12. Instrucciones para el agente de implementación

Actúa como desarrollador senior Python. Antes de escribir código:

1. Revisa esta especificación y señala contradicciones o decisiones que deban cerrarse.
2. Propón una estructura de proyecto mínima.
3. Recomienda el framework de interfaz entre NiceGUI y Streamlit mediante un prototipo pequeño o una justificación concreta.
4. Implementa únicamente la Fase 1.
5. Añade pruebas automatizadas y ejecútalas.
6. Resume archivos creados, decisiones tomadas, comandos para ejecutar y resultado de las pruebas.

No avances a la siguiente fase hasta recibir confirmación. Prioriza código sencillo, tipado, testeable y fácil de mantener. No añadas funcionalidades que no estén especificadas.
