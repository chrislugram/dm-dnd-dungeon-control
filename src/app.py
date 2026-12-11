"""
Main application entry point.
Fase 2 - Motor de evaluación (skills evaluator)

Esta aplicación demuestra el motor de evaluación de habilidades vs CDs.
"""

from pathlib import Path
import logging

from src.domain.models import MemoryStorageType, Character, Dungeon
from src.services.storage import LocalMemoryService
from src.services.skill_evaluator import DungeonCheckEvaluator

# Configurar logging para ver warnings por falta de datos
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
    
# Cargar servicio de almacenamiento local
local_mem = LocalMemoryService()
local_mem.load_all_data()

print("=" * 60)
print("Dungeon Discovery Tracker - Motor de Evaluación (Fase 2)")
print("=" * 60)

# Verificar personajes cargados
characters = local_mem.get_all(MemoryStorageType.CHARACTER)
logger.info(f"Personajes cargados: {len(characters)}")
for char in characters:
    print(f"\n  Personaje '{char.name}' (ID: {char.id}):")
    print(f"    Skills: {dict(char.skills)}")

# Verificar mazmorras cargadas
dungeons_list = local_mem.list(MemoryStorageType.DUNGEON)
logger.info(f"Mazmorras cargadas: {len(dungeons_list)}")

if not characters or not dungeons_list:
    print("\n❌ Error: No se pudo cargar la data completa.")

# Evaluar dungeon específico (Death House)
death_house = local_mem.get(MemoryStorageType.DUNGEON, id="death_house")

if death_house is None:
    logger.warning("Mazmorra 'death_house' no encontrada en el estado.")

print(f"\nEvaluando mazmorra: {death_house.name} (ID: {death_house.id})")

# Usar el evaluador para obtener resultados de CDs
dungeon_evaluator = DungeonCheckEvaluator()
results = dungeon_evaluator.execute(
    characters=characters, dungeon=death_house
)

print("\n" + "=" * 60)
print("Resultados de Evaluación por Elemento:")
print("=" * 60)

for check_id, result in results.items():
    # Extraer información de la habitación y nivel para contexto
    level_name = "N/A"
    room_name = "N/A"
    
    for level in death_house.levels:
        if level.id == check_id.replace("_level_", "")[:4]:  # Simple heuristic
            level_name = level.name
            for room in level.rooms:
                for check in room.checks:
                    if check.id == check_id:
                        room_name = check.name
    
    print(f"\n📍 {room_name} (Nivel: {level_name})")
    print(f"  Elemento '{check_id}':")
    print(f"    Skill requerida: {result.skill}")
    print(f"    DC: {result.dc}")
    
    if result.has_anyone_passing:
        passing_names = ", ".join([c.name for c in result.passing_characters])
        print(f"    ✅ Personajes que superan la CD: {passing_names}")
    else:
        print("    ❌ Nadie supera esta CD (sin habilidades suficientes)")

print("\n" + "=" * 60)
print("Evaluación completada.")
print("=" * 60)   
