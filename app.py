```python
#!/usr/bin/env python3
"""
Modélisation de la Décision de Mainlevée Intra-gNB en Python
Prototype académique pour illustrer la logique de handover 5G.
Auteur: Généré à partir du document de spécification
"""

import typer
from typing import List, Optional, Tuple
from enum import Enum

# ============================================================================
# Classes fondamentales
# ============================================================================

class Cell:
    """Représente une cellule radio 5G (gNB-DU)."""
    def __init__(self, cell_id: str, rsrp: float, load_percent: float, latency_ms: float = 10.0):
        """
        Args:
            cell_id: Identifiant unique de la cellule
            rsrp: Reference Signal Received Power (dBm) - typiquement entre -140 et -40
            load_percent: Charge de la cellule (0-100%) basée sur utilisation PRB
            latency_ms: Latence simulée (ms)
        """
        self.cell_id = cell_id
        self.rsrp = rsrp
        self.load_percent = load_percent
        self.latency_ms = latency_ms

    def __repr__(self) -> str:
        return f"Cell({self.cell_id}, RSRP={self.rsrp}dBm, charge={self.load_percent}%)"


class UE:
    """Équipement utilisateur modélisant l'état et la logique de handover."""
    def __init__(self, ue_id: str, serving_cell: Cell, neighbor_cells: List[Cell]):
        self.ue_id = ue_id
        self.serving_cell = serving_cell
        self.neighbor_cells = neighbor_cells
        self.status = "CONNECTED"  # ou 'HANDOVER'

    def decide_handover(self,
                        strategy: str = "hybrid",
                        hysteresis: float = 2.0,
                        offset: float = 0.0,
                        load_threshold: float = 80.0,
                        rsrp_min_threshold: float = -100.0) -> Optional[Cell]:
        """
        Détermine si un handover est nécessaire et vers quelle cellule.

        Stratégies:
            - "rsrp": Événement A3 classique (signal uniquement)
            - "load": Balancement de charge (basé sur seuil de charge)
            - "hybrid": Combine signal ET charge pour une décision équilibrée

        Args:
            strategy: Type de stratégie de décision
            hysteresis: Marge de sécurité pour éviter ping-pong (dB)
            offset: Décalage de l'événement A3 (dB)
            load_threshold: Seuil de charge (%) déclenchant un handover
            rsrp_min_threshold: RSRP minimal acceptable pour une cellule cible (dBm)

        Returns:
            Cellule cible si handover décidé, sinon None
        """
        if strategy == "rsrp":
            return self._rsrp_based_handover(hysteresis, offset)
        elif strategy == "load":
            return self._load_based_handover(load_threshold, rsrp_min_threshold)
        elif strategy == "hybrid":
            return self._hybrid_handover(hysteresis, offset, load_threshold, rsrp_min_threshold)
        else:
            raise ValueError(f"Stratégie inconnue: {strategy}")

    def _rsrp_based_handover(self, hysteresis: float, offset: float) -> Optional[Cell]:
        """
        Événement A3: M_neigh + offset > M_server + hysteresis
        Sélectionne la meilleure cellule voisine remplissant la condition.
        """
        best_candidate = None
        best_rsrp_diff = -float('inf')

        for cell in self.neighbor_cells:
            # Condition A3 (RSRP en dBm)
            if cell.rsrp + offset > self.serving_cell.rsrp + hysteresis:
                diff = cell.rsrp - self.serving_cell.rsrp
                if diff > best_rsrp_diff:
                    best_rsrp_diff = diff
                    best_candidate = cell

        if best_candidate:
            print(f"[RSRP] Handover vers {best_candidate.cell_id} (gain RSRP = {best_rsrp_diff:.1f} dB)")
        else:
            print("[RSRP] Aucun handover: condition A3 non satisfaite")
        return best_candidate

    def _load_based_handover(self, load_threshold: float, rsrp_min_threshold: float) -> Optional[Cell]:
        """
        Handover déclenché si cellule serveuse surchargée (charge > seuil)
        et qu'une cellule voisine a une charge inférieure et un signal acceptable.
        """
        if self.serving_cell.load_percent <= load_threshold:
            print(f"[LOAD] Pas de handover: charge serveuse ({self.serving_cell.load_percent}%) ≤ seuil ({load_threshold}%)")
            return None

        # Chercher la cellule voisine avec la charge la plus faible
        candidates = [c for c in self.neighbor_cells
                      if c.load_percent < self.serving_cell.load_percent
                      and c.rsrp >= rsrp_min_threshold]

        if not candidates:
            print("[LOAD] Aucune cellule voisine avec charge inférieure et signal acceptable")
            return None

        best = min(candidates, key=lambda c: c.load_percent)
        print(f"[LOAD] Handover vers {best.cell_id} (charge {self.serving_cell.load_percent}% → {best.load_percent}%)")
        return best

    def _hybrid_handover(self,
                         hysteresis: float,
                         offset: float,
                         load_threshold: float,
                         rsrp_min_threshold: float) -> Optional[Cell]:
        """
        Stratégie hybride: handover si (A3 satisfaite ET charge normale)
        OU (charge critique ET condition A3 quasi satisfaite + cellule moins chargée).
        """
        # Évaluation de la condition A3
        a3_satisfied = False
        best_a3_cell = None
        best_a3_diff = -float('inf')
        for cell in self.neighbor_cells:
            if cell.rsrp + offset > self.serving_cell.rsrp + hysteresis:
                a3_satisfied = True
                diff = cell.rsrp - self.serving_cell.rsrp
                if diff > best_a3_diff:
                    best_a3_diff = diff
                    best_a3_cell = cell

        # Cas 1: A3 satisfaite et charge serveuse non critique -> handover pour qualité signal
        if a3_satisfied and self.serving_cell.load_percent <= load_threshold:
            print(f"[HYBRID] Handover par qualité signal: A3 OK, charge serveuse normale ({self.serving_cell.load_percent}%)")
            return best_a3_cell

        # Cas 2: charge serveuse critique
        if self.serving_cell.load_percent > load_threshold:
            # Chercher une cellule voisine moins chargée avec signal acceptable
            load_candidates = [c for c in self.neighbor_cells
                               if c.load_percent < self.serving_cell.load_percent
                               and c.rsrp >= rsrp_min_threshold]
            if load_candidates:
                # Parmi elles, on peut choisir celle avec le meilleur compromis
                # Ici: priorité à la charge la plus faible
                best_load_cell = min(load_candidates, key=lambda c: c.load_percent)
                print(f"[HYBRID] Handover par balancement de charge: serveuse surchargée ({self.serving_cell.load_percent}%) → {best_load_cell.cell_id} ({best_load_cell.load_percent}%)")
                return best_load_cell

        # Cas 3: A3 non satisfaite et charge normale -> pas de handover
        if not a3_satisfied and self.serving_cell.load_percent <= load_threshold:
            print("[HYBRID] Pas de handover: signal stable et charge normale")

        # Cas 4: A3 non satisfaite mais charge critique -> déjà traité cas 2 si aucun candidat
        if not a3_satisfied and self.serving_cell.load_percent > load_threshold:
            print("[HYBRID] Handover impossible: charge critique mais aucune cellule voisine acceptable")

        return None


# ============================================================================
# Simulation et CLI
# ============================================================================

app = typer.Typer(help="Simulateur de décision de handover intra-gNB 5G")

@app.command()
def simulate(
    serving_rsrp: float = typer.Option(-80, help="RSRP de la cellule serveuse (dBm)"),
    neighbor_rsrp: List[float] = typer.Option([-85], help="RSRP des cellules voisines (un ou plusieurs valeurs)"),
    serving_load: float = typer.Option(70.0, help="Charge de la cellule serveuse (%)"),
    neighbor_load: List[float] = typer.Option([50.0], help="Charge des cellules voisines (%)"),
    hysteresis: float = typer.Option(2.0, help="Paramètre d'hystérésis pour l'événement A3 (dB)"),
    offset: float = typer.Option(0.0, help="Offset de l'événement A3 (dB)"),
    load_threshold: float = typer.Option(80.0, help="Seuil de charge (%) déclenchant le balancement"),
    rsrp_min_threshold: float = typer.Option(-100.0, help="RSRP minimum acceptable pour une cellule cible (dBm)"),
    strategy: str = typer.Option("hybrid", help="Stratégie de décision: rsrp, load, hybrid"),
    verbose: bool = typer.Option(True, help="Afficher les détails de la simulation")
):
    """
    Simule la décision de handover pour un UE avec une cellule serveuse
    et une ou plusieurs cellules voisines.
    """
    # Vérification des entrées
    if len(neighbor_rsrp) != len(neighbor_load):
        typer.echo("Erreur: Le nombre de valeurs RSRP voisins doit correspondre au nombre de charges voisines.", err=True)
        raise typer.Exit(1)

    # Création des cellules
    serving_cell = Cell("Serving", serving_rsrp, serving_load)
    neighbor_cells = []
    for i, (rsrp, load) in enumerate(zip(neighbor_rsrp, neighbor_load)):
        cell_id = f"Neighbor_{i+1}"
        neighbor_cells.append(Cell(cell_id, rsrp, load))

    # Création de l'UE
    ue = UE("UE1", serving_cell, neighbor_cells)

    if verbose:
        typer.echo("\n" + "="*60)
        typer.echo("SIMULATION DE DÉCISION DE HANDOVER INTRA-gNB")
        typer.echo("="*60)
        typer.echo(f"Cellule serveuse : RSRP={serving_rsrp} dBm, Charge={serving_load}%")
        for cell in neighbor_cells:
            typer.echo(f"Cellule voisine {cell.cell_id}: RSRP={cell.rsrp} dBm, Charge={cell.load_percent}%")
        typer.echo(f"\nParamètres : Hystérésis={hysteresis} dB, Offset={offset} dB")
        typer.echo(f"Seuil charge={load_threshold}%, RSRP min cible={rsrp_min_threshold} dBm")
        typer.echo(f"Stratégie : {strategy.upper()}")
        typer.echo("-"*60)

    # Prise de décision
    target_cell = ue.decide_handover(
        strategy=strategy,
        hysteresis=hysteresis,
        offset=offset,
        load_threshold=load_threshold,
        rsrp_min_threshold=rsrp_min_threshold
    )

    # Résultat
    typer.echo("-"*60)
    if target_cell:
        typer.echo(f"✅ DÉCISION : EFFECTUER UN HANDOVER vers {target_cell.cell_id}")
    else:
        typer.echo("❌ DÉCISION : MAINTENIR LA CONNEXION avec la cellule serveuse")
    typer.echo("="*60 + "\n")

    return target_cell


@app.command()
def demo():
    """Exécute plusieurs scénarios de démonstration pour illustrer les stratégies."""
    typer.echo("\n=== DÉMONSTRATION DES STRATÉGIES DE HANDOVER ===\n")

    # Scénario 1: Handover classique basé sur le signal (A3)
    typer.echo("--- Scénario 1: Signal meilleur voisin (A3) ---")
    simulate(
        serving_rsrp=-85, neighbor_rsrp=[-75],
        serving_load=30, neighbor_load=[30],
        hysteresis=2.0, offset=0.0,
        strategy="rsrp", verbose=False
    )

    # Scénario 2: Pas de handover car hystérésis trop élevée
    typer.echo("\n--- Scénario 2: Hystérésis bloque le handover (évite ping-pong) ---")
    simulate(
        serving_rsrp=-80, neighbor_rsrp=[-79],
        serving_load=30, neighbor_load=[30],
        hysteresis=3.0, offset=0.0,
        strategy="rsrp", verbose=False
    )

    # Scénario 3: Balancement de charge
    typer.echo("\n--- Scénario 3: Balancement de charge (serveuse surchargée) ---")
    simulate(
        serving_rsrp=-70, neighbor_rsrp=[-75],
        serving_load=90, neighbor_load=[40],
        load_threshold=80,
        strategy="load", verbose=False
    )

    # Scénario 4: Stratégie hybride - signal excellent mais charge critique
    typer.echo("\n--- Scénario 4: Hybride - charge critique déclenche handover malgré bon signal ---")
    simulate(
        serving_rsrp=-70, neighbor_rsrp=[-72],
        serving_load=95, neighbor_load=[50],
        hysteresis=2.0, offset=0.0, load_threshold=80,
        strategy="hybrid", verbose=False
    )

    # Scénario 5: Stratégie hybride - signal médiocre et charge normale -> pas de handover
    typer.echo("\n--- Scénario 5: Hybride - signal suffisant, charge normale -> stable ---")
    simulate(
        serving_rsrp=-85, neighbor_rsrp=[-82],
        serving_load=40, neighbor_load=[40],
        hysteresis=2.0, offset=0.0, load_threshold=80,
        strategy="hybrid", verbose=False
    )


if __name__ == "__main__":
    app()
```