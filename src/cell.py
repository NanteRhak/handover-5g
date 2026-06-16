
class Cell:
    """Représente une cellule 5G avec ses métriques radio."""
    def __init__(self, id: str, rsrp: float = -80.0, load: float = 0.0, latency: float = 0.0):
        self.id = id
        self.rsrp = rsrp          # Reference Signal Received Power (dBm)
        self.load = load          # Taux d'utilisation PRB (%)
        self.latency = latency    # Latence (ms) – non utilisé dans les algorithmes de base

    def __repr__(self):
        return f"Cell(id={self.id}, rsrp={self.rsrp:.1f}dBm, load={self.load:.1f}%)"
