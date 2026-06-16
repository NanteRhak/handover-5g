from abc import ABC, abstractmethod
from typing import Tuple, Dict, Any
from ue import UE

class BaseStrategy(ABC):
    """Classe abstraite pour toutes les stratégies de handover."""
    def __init__(self, ttt_ms: int = 0):
        self.ttt_ms = ttt_ms          # Time-to-Trigger en millisecondes
        self.counter = 0              # Temps écoulé depuis que la condition est vraie

    @abstractmethod
    def _condition(self, ue: UE) -> bool:
        """Évalue la condition de déclenchement (sans TTT)."""
        pass

    def evaluate(self, ue: UE, delta_time_ms: int) -> Tuple[bool, str, Dict[str, Any]]:
        """
        Évalue la décision de handover.
        Retourne (décision_bool, justification, dictionnaire_de_trace).
        """
        condition = self._condition(ue)
        if condition:
            self.counter += delta_time_ms
            # Cas TTT = 0 : déclenchement immédiat
            if self.ttt_ms == 0:
                return True, f"Condition validée (TTT=0)", {
                    "counter": self.counter,
                    "condition": True
                }
            # Cas TTT > 0 : attendre que le TTT soit écoulé
            elif self.counter >= self.ttt_ms:
                return True, f"TTT écoulé ({self.counter} ms) – condition validée", {
                    "counter": self.counter,
                    "condition": True
                }
            else:
                return False, f"TTT en cours ({self.counter}/{self.ttt_ms} ms)", {
                    "counter": self.counter,
                    "condition": True
                }
        else:
            self.counter = 0
            return False, "Condition non satisfaite", {"counter": 0, "condition": False}

    def reset_counter(self):
        self.counter = 0


class RSRPStrategy(BaseStrategy):
    """Stratégie basée sur le signal (Événement A3)."""
    def __init__(self, hysteresis: float, offset: float, ttt_ms: int = 0):
        super().__init__(ttt_ms)
        self.hysteresis = hysteresis
        self.offset = offset

    def _condition(self, ue: UE) -> bool:
        if not ue.neighbor_cells:
            return False
        serving_rsrp = ue.serving_cell.rsrp
        neighbor_rsrp = ue.neighbor_cells[0].rsrp
        # Règle A3 : RSRP_voisin + offset > RSRP_serveur + hysteresis
        return neighbor_rsrp + self.offset > serving_rsrp + self.hysteresis


class LoadStrategy(BaseStrategy):
    """Stratégie basée sur la charge (Load Balancing)."""
    def __init__(self, load_threshold: float, ttt_ms: int = 0):
        super().__init__(ttt_ms)
        self.load_threshold = load_threshold

    def _condition(self, ue: UE) -> bool:
        if not ue.neighbor_cells:
            return False
        serving_load = ue.serving_cell.load
        neighbor_load = ue.neighbor_cells[0].load
        # Déclenchement si la serveuse est surchargée ET la voisine est acceptable
        return serving_load > self.load_threshold and neighbor_load < self.load_threshold


class HybridStrategy(BaseStrategy):
    """Stratégie hybride (signal + charge)."""
    def __init__(self, hysteresis: float, offset: float, load_threshold: float,
                 hybrid_margin: float, ttt_ms: int = 0):
        super().__init__(ttt_ms)
        self.hysteresis = hysteresis
        self.offset = offset
        self.load_threshold = load_threshold
        self.hybrid_margin = hybrid_margin

    def _condition(self, ue: UE) -> bool:
        if not ue.neighbor_cells:
            return False
        serving_rsrp = ue.serving_cell.rsrp
        neighbor_rsrp = ue.neighbor_cells[0].rsrp
        serving_load = ue.serving_cell.load

        # A3 strict
        a3_strict = neighbor_rsrp + self.offset > serving_rsrp + self.hysteresis
        # A3 avec marge de tolérance
        a3_margin = neighbor_rsrp + self.offset > serving_rsrp + self.hysteresis - self.hybrid_margin
        # Charge critique
        load_critical = serving_load >= self.load_threshold

        # Règle hybride :
        # (A3_strict ET pas de charge critique) OU (charge critique ET A3_quasi_satisfait)
        return (a3_strict and not load_critical) or (load_critical and a3_margin)
