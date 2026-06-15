from dataclasses import dataclass, field
from typing import List
from .cell import Cell

@dataclass
class UE:
    """Représente un équipement utilisateur (User Equipment)."""
    ue_id: str
    serving_cell: Cell
    neighbor_cells: List[Cell] = field(default_factory=list)
    state: str = "CONNECTED"
