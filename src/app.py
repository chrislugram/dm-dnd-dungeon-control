"""
Main application entry point.
"""

from pathlib import Path

from src.domain.models import MemoryStorageType
from src.services.storage import LocalMemoryService


local_mem = LocalMemoryService()
local_mem.load_all_data()
local_mem.print_memory()
    