from dataclasses import dataclass

@dataclass
class Cell:
    """Représente une cellule du réseau 5G."""
    cell_id: str
    rsrp: float       # RSRP en dBm
    load: float       # Charge PRB en pourcentage (%)
    latency_ms: int   # Latence en millisecondes (ms)
