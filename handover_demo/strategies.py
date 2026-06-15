from typing import Tuple
from .cell import Cell

class HandoverStrategies:
    """Contient les logiques de décision de mainlevée."""

    @staticmethod
    def evaluate_rsrp(serving: Cell, neighbor: Cell, hysteresis: float, offset: float) -> Tuple[bool, str]:
        """Stratégie basée sur le signal (Événement A3 3GPP)."""
        if neighbor.rsrp + offset > serving.rsrp + hysteresis:
            return True, "Événement A3 déclenché (Signal voisin supérieur au seuil)"
        return False, "Condition A3 non satisfaite (Signal serveuse suffisant)"

    @staticmethod
    def evaluate_load(serving: Cell, threshold: float) -> Tuple[bool, str]:
        """Stratégie basée sur la charge de la cellule."""
        if serving.load > threshold:
            return True, f"Surcharge de la cellule serveuse ({serving.load}% > {threshold}%)"
        return False, f"Charge serveuse dans les limites acceptables ({serving.load}% <= {threshold}%)"

    @staticmethod
    def evaluate_hybrid(serving: Cell, neighbor: Cell, threshold: float, hysteresis: float, offset: float) -> Tuple[bool, str]:
        """
        Stratégie hybride :
        - (A3 ET charge normale) 
        - OU (charge critique ET A3 quasi-satisfaite, i.e., à moins de 2 dB du seuil)
        """
        a3_true = neighbor.rsrp + offset > serving.rsrp + hysteresis
        a3_almost_true = neighbor.rsrp + offset > serving.rsrp + hysteresis - 2.0  # Marge de tolérance de 2 dB
        load_critical = serving.load > threshold
        load_normal = not load_critical

        if a3_true and load_normal:
            return True, "A3 déclenché et charge serveuse normale"
        elif load_critical and a3_almost_true:
            return True, "Charge critique et A3 quasi-satisfaite (déclenchement préventif par charge)"
        else:
            reasons = []
            if not a3_true and not a3_almost_true:
                reasons.append("Signal voisin insuffisant")
            if not load_critical:
                reasons.append("Charge normale mais A3 non déclenché")
            return False, "Conditions hybrides non remplies (" + ", ".join(reasons) + ")"
