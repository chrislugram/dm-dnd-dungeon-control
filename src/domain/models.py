"""Models for the domain layer of the application."""

from __future__ import annotations

from typing import Any, Dict, List, Literal, Optional, Tuple
from enum import Enum

from pydantic import BaseModel, Field


class MemoryStorageType(str, Enum):
    """Enum for different types of object storage in memory."""

    CHARACTER = "characters"
    DUNGEON = "dungeons"
    DUNGEON_STATE = "states"

class CharacterSkill(BaseModel):
    """Model for a character's skill."""

    name: str = Field(..., description="Skill name")
    values: tuple[int, int] = Field(..., description="Effective values of the skill")

class Character(BaseModel):
    """Model for a complete character."""

    id: str = Field(..., description="Unique identifier")
    name: str = Field(..., description="Visible name")
    player: str = Field(..., description="Player name")
    skills: List[CharacterSkill] = Field(default_factory=list)

    def get_skill_values(self, skill_name: str) -> Tuple[int, int]:
        """Return a dictionary of skill names to their effective values."""
        for skill in self.skills:
            if skill.name == skill_name:
                return skill.values
        return (0, 0)


class DungeonCheck(BaseModel):
    """Model for a check within a dungeon room."""

    id: str = Field(..., description="Unique identifier")
    type: str = Field(..., description="Flexible type or category")
    skill: str = Field(..., description="Required skill")
    dc: int = Field(..., description="Difficulty (DC)")
    description: Optional[str] = None
    success_info: Optional[str] = None


class DungeonRoom(BaseModel):
    """Model for a room within the dungeon."""

    id: str = Field(..., description="Unique identifier")
    name: str = Field(..., description="Visible name")
    checks: List[DungeonCheck] = Field(default_factory=list)


class DungeonLevel(BaseModel):
    """Model for a level within the dungeon."""

    id: str = Field(..., description="Unique identifier of the level")
    name: str = Field(..., description="Name of the level")
    rooms: List[DungeonRoom] = Field(default_factory=list)


class Dungeon(BaseModel):
    """Model for a complete dungeon."""

    id: str = Field(..., description="Unique identifier of the dungeon")
    name: str = Field(..., description="Visible name")
    levels: List[DungeonLevel] = Field(default_factory=list)


class DungeonState(BaseModel):
    """Model for the state of elements in a check."""

    id: str = Field(..., description="Unique identifier of the element")
    status: Literal["pending", "done", "collected"] = "pending"


# Modelos para la evaluación de CDs
class SkillEvaluationResult(BaseModel):
    """Resultado de la evaluación de habilidad frente a CD."""

    skill: str
    dc: int
    passing_characters: List[Character]
    has_anyone_passing: bool
