from .cell import Cell
from .ue import UE
from .strategies import HandoverStrategies

class Simulation:
    """Orchestre la simulation de mainlevée."""

    def __init__(self, serving_rsrp: float, neighbor_rsrp: float, serving_load: float, 
                 neighbor_load: float, load_threshold: float, hysteresis: float, 
                 offset: float, strategy: str, latency_ms: int = 10):
        
        self.serving_cell = Cell(cell_id="gNB-Cell-A", rsrp=serving_rsrp, load=serving_load, latency_ms=latency_ms)
        self.neighbor_cell = Cell(cell_id="gNB-Cell-B", rsrp=neighbor_rsrp, load=neighbor_load, latency_ms=latency_ms)
        
        self.ue = UE(ue_id="UE-001", serving_cell=self.serving_cell, neighbor_cells=[self.neighbor_cell])
        
        self.load_threshold = load_threshold
        self.hysteresis = hysteresis
        self.offset = offset
        self.strategy = strategy

    def run(self) -> Tuple[bool, str]:
        """Exécute la logique de décision et affiche les résultats."""
        print("=" * 60)
        print(" PROTOTYPE DE DÉCISION DE MAINLEVÉE INTRA-gNB (5G) ".center(60))
        print("=" * 60)
        
        print("\n📊 PARAMÈTRES DE LA SIMULATION :")
        print(f"  • Stratégie choisie : {self.strategy.upper()}")
        print(f"  • Cellule Serveuse  : RSRP = {self.serving_cell.rsrp:>5} dBm, Charge = {self.serving_cell.load:>5}%, Latence = {self.serving_cell.latency_ms} ms")
        print(f"  • Cellule Voisine   : RSRP = {self.neighbor_cell.rsrp:>5} dBm, Charge = {self.neighbor_cell.load:>5}%")
        print(f"  • Seuil de charge   : {self.load_threshold}%")
        print(f"  • Hystérésis (A3)   : {self.hysteresis} dB")
        print(f"  • Offset (A3)       : {self.offset} dB")
        print("-" * 60)

        # Évaluation de la stratégie
        if self.strategy == "rsrp":
            decision, justification = HandoverStrategies.evaluate_rsrp(
                self.serving_cell, self.neighbor_cell, self.hysteresis, self.offset
            )
        elif self.strategy == "load":
            decision, justification = HandoverStrategies.evaluate_load(
                self.serving_cell, self.load_threshold
            )
        elif self.strategy == "hybrid":
            decision, justification = HandoverStrategies.evaluate_hybrid(
                self.serving_cell, self.neighbor_cell, self.load_threshold, self.hysteresis, self.offset
            )
        else:
            raise ValueError(f"Stratégie inconnue : '{self.strategy}'. Choisissez 'rsrp', 'load' ou 'hybrid'.")

        # Affichage du résultat
        status = "✅ MAINLEVÉE AUTORISÉE" if decision else "❌ PAS DE MAINLEVÉE"
        print(f"\n🎯 DÉCISION FINALE : {status}")
        print(f"💡 JUSTIFICATION   : {justification}")
        print("=" * 60)
        
        return decision, justification
