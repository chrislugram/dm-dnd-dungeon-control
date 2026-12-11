"""Tests para el Motor de Evaluación (Fase 2)."""

import pytest
from src.domain.models import Character, Dungeon, DungeonCheck, DungeonLevel, DungeonRoom
from src.services.skill_evaluator import DungeonCheckEvaluator, evaluate_dungeon


class TestDungeonCheckEvaluator:
    """Tests para verificar la lógica del evaluador."""

    def test_evaluation_with_single_passing_character(self):
        """Verificar que un personaje con valor > DC pase."""
        character = Character(
            id="char1",
            name="Test Person",
            skills={"perception": 15}
        )
        
        check = DungeonCheck(
            id="secret_door",
            type="secret",
            skill="perception",
            dc=13,
            description="Puerta secreta detrás del tapiz"
        )
        
        # Crear dungeon mínimo
        level = DungeonLevel(
            id="ground_floor",
            name="Planta baja",
            rooms=[]
        )
        level.rooms.append(DungeonRoom(
            id="entrance_hall",
            name="Vestíbulo",
            checks=[check]
        ))
        
        dungeon = Dungeon(
            id="test_dungeon",
            name="Test Dungeon",
            levels=[]
        )
        dungeon.levels.append(level)
        
        evaluator = DungeonCheckEvaluator(
            characters_list=[character],
            dungeon=dungeon
        )
        
        results = evaluator.execute()
        
        assert "secret_door" in results
        result = results["secret_door"]
        assert result.skill == "perception"
        assert result.dc == 13
        assert len(result.passing_characters) == 1
        assert result.passing_characters[0].name == "Test Person"
        assert result.has_anyone_passing is True

    def test_evaluation_with_failing_character(self):
        """Verificar que un personaje con valor <= DC no pase."""
        character = Character(
            id="char1",
            name="Failing Person",
            skills={"perception": 12}
        )
        
        check = DungeonCheck(
            id="trap_door",
            type="trap",
            skill="perception",
            dc=13,
            description="Trampa en la puerta"
        )
        
        level = DungeonLevel(id="ground_floor", name="Planta baja", rooms=[])
        level.rooms.append(DungeonRoom(
            id="trap_room",
            name="Sala de Trampas",
            checks=[check]
        ))
        
        dungeon = Dungeon(id="test_dungeon", name="Test", levels=[])
        dungeon.levels.append(level)
        
        evaluator = DungeonCheckEvaluator(
            characters_list=[character],
            dungeon=dungeon
        )
        
        results = evaluator.execute()
        
        assert "trap_door" in results
        result = results["trap_door"]
        assert len(result.passing_characters) == 0
        assert result.has_anyone_passing is False

    def test_evaluation_with_missing_skill(self):
        """Verificar que personaje sin la habilidad no pase."""
        character = Character(
            id="char1",
            name="No Skill Person",
            skills={"strength": 15}
        )
        
        check = DungeonCheck(
            id="hidden_room",
            type="secret",
            skill="perception",
            dc=10,
            description="Habitación oculta"
        )
        
        level = DungeonLevel(id="ground_floor", name="Planta baja", rooms=[])
        level.rooms.append(DungeonRoom(
            id="secret_area",
            name="Zona Secreta",
            checks=[check]
        ))
        
        dungeon = Dungeon(id="test_dungeon", name="Test", levels=[])
        dungeon.levels.append(level)
        
        evaluator = DungeonCheckEvaluator(
            characters_list=[character],
            dungeon=dungeon
        )
        
        # Registrar warning por falta de habilidad
        
        results = evaluator.execute()
        
        assert "hidden_room" in results
        result = results["hidden_room"]
        assert len(result.passing_characters) == 0


class TestEvaluateDungeon:
    """Tests para la función evaluate_dungeon."""

    def test_evaluate_full_dungeon(self):
        """Evaluación completa de dungeon con múltiples personajes y elementos."""
        # Crear personajes
        characters = [
            Character(id="char1", name="JJ", skills={"perception": 14, "investigation": 11}),
            Character(id="char2", name="Alfonso", skills={"perception": 12, "investigation": 15}),
        ]
        
        # Crear dungeon completo
        level = DungeonLevel(
            id="ground_floor",
            name="Planta baja",
            rooms=[]
        )
        
        room1 = DungeonRoom(
            id="entrance_hall",
            name="Vestíbulo",
            checks=[
                DungeonCheck(
                    id="hidden_door",
                    type="secret",
                    skill="perception",
                    dc=13,
                    description="Puerta secreta tras el tapiz"
                ),
                DungeonCheck(
                    id="old_document",
                    type="clue",
                    skill="investigation",
                    dc=12,
                    description="Documento oculto entre los libros"
                ),
            ]
        )
        
        level.rooms.append(room1)
        
        dungeon = Dungeon(id="death_house", name="Death House", levels=[])
        dungeon.levels.append(level)
        
        # Evaluar
        results = evaluate_dungeon(characters, dungeon)
        
        assert "hidden_door" in results
        hidden_result = results["hidden_door"]
        assert hidden_result.skill == "perception"
        assert hidden_result.dc == 13
        # JJ tiene perception 14 >= 13 → pasa
        assert len(hidden_result.passing_characters) == 1
        assert hidden_result.passing_characters[0].name == "JJ"
        
        assert "old_document" in results
        old_doc_result = results["old_document"]
        assert old_doc_result.skill == "investigation"
        assert old_doc_result.dc == 12
        # JJ: 11 < 12 → no pasa, Alfonso: 15 >= 12 → pasa
        assert len(old_doc_result.passing_characters) == 1
        assert old_doc_result.passing_characters[0].name == "Alfonso"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
