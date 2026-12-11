"""
Service for managing local memory operations, including characters, dungeons, and dungeon states.
"""

import yaml
from dataclasses import dataclass
from typing import Any, Dict, Optional, List
from pathlib import Path

from pydantic import BaseModel, TypeAdapter

from src.domain.models import Character, Dungeon, DungeonState, MemoryStorageType

@dataclass
class LocalMemoryService:
    """Service for managing local memory operations."""

    def __init__(self):
        self.characters: Dict[str, Character] = {}
        self.dungeons: Dict[str, Dungeon] = {}
        self.dungeon_states: DungeonState = None

    def print_memory(self) -> None:
        """Print the current state of local memory for debugging purposes."""
        print("Characters in memory:")
        for char_id, char in self.characters.items():
            print(f"  ID: {char_id}, Name: {char.name}, Player: {char.player}")
            for skill in char.skills:
                print(f"    Skill: {skill.name}, Values: {skill.values}")

        print("\nDungeons in memory:")
        for dungeon_id, dungeon in self.dungeons.items():
            print(f"  ID: {dungeon_id}, Name: {dungeon.name}")
            for level in dungeon.levels:
                print(f"    Level ID: {level.id}, Name: {level.name}")
                for room in level.rooms:
                    print(f"      Room ID: {room.id}, Name: {room.name}")
                    for check in room.checks:
                        print(f"        Check ID: {check.id}, Type: {check.type}, Skill: {check.skill}, DC: {check.dc}")
                        if check.description:
                            print(f"          Description: {check.description}")
                        if check.success_info:
                            print(f"          Success Info: {check.success_info}")

        print("\nDungeon States in memory:")
        if self.dungeon_states:
            for state_id, state in self.dungeon_states.items():
                print(f"  State ID: {state_id}, Dungeon ID: {state.dungeon_id}, Current Level ID: {state.current_level_id}")

    def load_characters(self, path: Path) -> List[Any]:
        """
        Load character data from persistent storage into local memory.

        Args:
            path (Path): Path to the data file.

        Returns:
            List[Character]: The loaded character objects.
        """
        if not path.exists():
            raise FileNotFoundError(f"Data file not found: {path}")

        with Path(path).open(encoding="utf-8") as file:
            data = yaml.safe_load(file)

        return TypeAdapter(list[Character]).validate_python(data["characters"])

    def load_dungeons(self, path: Path) -> List[Any]:
        """
        Load dungeon data from persistent storage into local memory.

        Args:
            path (Path): Path to the data file.

        Returns:
            List[Dungeon]: The loaded dungeon objects.
        """
        if not path.exists():
            raise FileNotFoundError(f"Data file not found: {path}")

        dungeons = []
        for f in path.iterdir():
            if f.is_file() and f.suffix in ['.yaml', '.yml']:
                with f.open(encoding="utf-8") as file:
                    data = yaml.safe_load(file)
                    dungeons.append(TypeAdapter(Dungeon).validate_python(data))

        return dungeons

    def load_dungeon_states(self, path: Path) -> DungeonState:
        """
        Load dungeon state data from persistent storage into local memory.

        Args:
            path (Path): Path to the data file.
        
        Returns:
            DungeonState: The loaded dungeon state objects.
        """
        if not path.exists():
            print(f"Data file not found: {path}")
            return None
        else:
            with Path(path).open(encoding="utf-8") as file:
                data = yaml.safe_load(file)

            return TypeAdapter(DungeonState).validate_python(data)
    
    def load_all_data(self) -> None:
        """
        Load all data of a specific type into local memory.
        """
        self.characters = {char.id: char for char in self.load_characters(Path("data/characters/characters.yaml"))}
        self.dungeons = {dungeon.id: dungeon for dungeon in self.load_dungeons(Path("data/dungeons"))}
        self.dungeon_states = self.load_dungeon_states(Path("data/dungeon_states.yaml"))

    def get_all(self, storage_type: MemoryStorageType) -> list[Any]:
        """Retrieve all objects of a specific type from local memory."""
        if storage_type == MemoryStorageType.CHARACTER:
            return list(self.characters.values())
        elif storage_type == MemoryStorageType.DUNGEON:
            return list(self.dungeons.values())
        elif storage_type == MemoryStorageType.DUNGEON_STATE:
            return list(self.dungeon_states.values())
        else:
            raise ValueError(f"Unknown storage type: {storage_type}")

    def get(self, storage_type: MemoryStorageType, id: str) -> Optional[Any]:
        """Retrieve an object from local memory based on its type and ID."""
        if storage_type == MemoryStorageType.CHARACTER:
            return self.characters.get(id)
        elif storage_type == MemoryStorageType.DUNGEON:
            return self.dungeons.get(id)
        elif storage_type == MemoryStorageType.DUNGEON_STATE:
            return self.dungeon_states.get(id)
        else:
            raise ValueError(f"Unknown storage type: {storage_type}")

    def list(self, storage_type: MemoryStorageType) -> list[Any]:
        """List all objects of a specific type in local memory."""
        if storage_type == MemoryStorageType.CHARACTER:
            return list(self.characters.values())
        elif storage_type == MemoryStorageType.DUNGEON:
            return list(self.dungeons.values())
        elif storage_type == MemoryStorageType.DUNGEON_STATE:
            return list(self.dungeon_states.values())
        else:
            raise ValueError(f"Unknown storage type: {storage_type}")

    def save(self, storage_type: MemoryStorageType, obj: Any) -> None:
        """Save an object to local memory based on its type."""
        if storage_type == MemoryStorageType.CHARACTER:
            raise ValueError("Character objects cannot be saved directly to local memory")
        elif storage_type == MemoryStorageType.DUNGEON:
            self.dungeons[obj.id] = obj
        elif storage_type == MemoryStorageType.DUNGEON_STATE:
            self.dungeon_states[obj.id] = obj
        else:
            raise ValueError(f"Unknown storage type: {storage_type}")