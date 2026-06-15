from typing import Tuple
from .cell import Cell

class HandoverStrategies:
    """Contient les logiques de décision de mainlevée."""

    @staticmethod
    def evaluate_rsrp(serving: Cell, neighbor: Cell, hysteresis: float, offset: float) -> Tuple[bool, str]:
        """Stratégie basée sur le signal (Événement A3 3GPP)."""
        if neighbor.rsrp + offset > serving.rsrp + hysteresis:
            return True, "Evenement A3 declare (signal voisin superieur au seuil)"
        return False, "Condition A3 non satisfaite (signal serveuse suffisant)"

    @staticmethod
    def evaluate_load(serving: Cell, threshold: float) -> Tuple[bool, str]:
        """Stratégie basée sur la charge de la cellule."""
        if serving.load > threshold:
            return True, f"Surcharge de la cellule serveuse ({serving.load:.1f}% > {threshold:.1f}%)"
        return False, f"Charge serveuse dans les limites acceptables ({serving.load:.1f}% <= {threshold:.1f}%)"

    @staticmethod
    def evaluate_hybrid(serving: Cell, neighbor: Cell, threshold: float, hysteresis: float, offset: float) -> Tuple[bool, str]:
        """
        Stratégie hybride :
        - (A3 ET charge normale)
        - OU (charge critique ET A3 quasi-satisfaite, marge de 2 dB)
        """
        TOLERANCE_DB = 2.0  # marge pour déclenchement préventif
        a3_true = neighbor.rsrp + offset > serving.rsrp + hysteresis
        a3_almost_true = neighbor.rsrp + offset > serving.rsrp + hysteresis - TOLERANCE_DB
        load_critical = serving.load > threshold
        load_normal = not load_critical

        if a3_true and load_normal:
            return True, "A3 declare et charge serveuse normale"
        elif load_critical and a3_almost_true:
            return True, "Charge critique et A3 quasi-satisfait (declenchement preventif par charge)"
        else:
            reasons = []
            if not a3_true and not a3_almost_true:
                reasons.append("signal voisin insuffisant")
            if not load_critical:
                reasons.append("charge normale mais A3 non declare")
            return False, "Conditions hybrides non remplies (" + ", ".join(reasons) + ")"
