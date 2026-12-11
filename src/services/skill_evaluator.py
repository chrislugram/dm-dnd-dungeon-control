"""
Evaluation engine for skills vs DCs.
Calculates which characters can detect or overcome each check in a dungeon.
Rule: value >= dc
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from typing import Any, Dict, List

from src.domain.models import Character, Dungeon, DungeonCheck, SkillEvaluationResult

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class DungeonCheckEvaluator:
    """
    Evaluate all checks in the dungeon against the provided characters.
    Each check is evaluated based on the characters' skills and the check's DC.
    The evaluation rule is:
    - If a character has the required skill and its value > DC, they pass.
    - If a character lacks the skill or its value is 0/not present, they fail
    """

    def execute(self, characters: List[Character], dungeon: Dungeon) -> Dict[str, SkillEvaluationResult]:
        """
        Execute the evaluation of all checks in the dungeon against the provided characters.

        Args:
            characters: List of characters to evaluate.
            dungeon: The complete dungeon with its levels and rooms.

        Returns:
            Dict[str, SkillEvaluationResult]: Results by check ID.
        """
        evaluation_results = {}

        # Early exit if there are no levels in the dungeon
        if dungeon is None or not dungeon.levels:
            logger.warning("No levels in the dungeon to evaluate.")
            return evaluation_results

        if characters is None or not characters:
            logger.warning("No characters provided for evaluation.")
            return evaluation_results

        for level in dungeon.levels:
            for room in level.rooms:
                for check in room.checks:

                    # If characters lack the required skill, log a warning
                    has_all_skills = all(
                        check.skill in char.skills for char in characters
                    )
                    if not has_all_skills:
                        missing_skills = [char.name for char in characters 
                                        if check.skill not in char.skills]
                        logger.warning(
                            f"Characters lack skills to evaluate '{check.id}': "
                            f"{', '.join(missing_skills)} (required: {check.skill})"
                        )

                    # Execute evaluation and store result
                    result = self.evaluate_element(check, characters)
                    evaluation_results[check.id] = result

        return evaluation_results

    def evaluate_element(self, check: DungeonCheck, characters: List[Character]) -> SkillEvaluationResult:
        """
        Evaluate an individual check against all characters.
        
        Args:
            check: The dungeon check to evaluate.
            characters: List of characters to evaluate against the check.
            
        Returns:
            SkillEvaluationResult: Result of the evaluation for the check.
        """
        # Identificar personajes que superan la CD
        passing_characters = []

        for char in characters:

            skill_values = char.get_skill_values(skill_name=check.skill)

            # Initial rule: value >= dc
            if skill_values[0] is not None and skill_values[0] >= check.dc:
                passing_characters.append(char)

        has_anyone_passing = bool(passing_characters)

        return SkillEvaluationResult(
            skill=check.skill,
            dc=check.dc,
            passing_characters=passing_characters,
            has_anyone_passing=has_anyone_passing,
        )


def evaluate_dungeon(
    characters: List[Character],
    dungeon: Dungeon,
) -> Dict[str, SkillEvaluationResult]:
    """Evaluador principal para una mazmorra.
    
    Args:
        characters: Lista de personajes a evaluar.
        dungeon: Mazmorra completa.
        
    Returns:
        Resultados de evaluación por ID de elemento.
    """
    # Instanciar evaluador y ejecutar
    evaluator = DungeonCheckEvaluator(
        characters_list=characters,
        dungeon=dungeon,
    )
    
    return evaluator.execute()



