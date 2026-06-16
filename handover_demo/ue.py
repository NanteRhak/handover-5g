from typing import List
from cell import Cell

class UE:
    """Représente un équipement utilisateur avec sa cellule serveuse et ses voisines."""
    def __init__(self, id: str, serving_cell: Cell, neighbor_cells: List[Cell] = None):
        self.id = id
        self.serving_cell = serving_cell
        self.neighbor_cells = neighbor_cells if neighbor_cells is not None else []

    def perform_handover(self):
        """Bascule vers la première cellule voisine (si elle existe)."""
        if self.neighbor_cells:
            # Échange : l'ancienne serveuse devient voisine, la première voisine devient serveuse
            new_serving = self.neighbor_cells[0]
            old_serving = self.serving_cell
            self.serving_cell = new_serving
            self.neighbor_cells[0] = old_serving
            return True
        return False
