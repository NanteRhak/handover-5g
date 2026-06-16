import csv
from pathlib import Path
from typing import Optional
from rich.console import Console
from rich.progress import Progress, BarColumn, TextColumn, TimeElapsedColumn
from rich.table import Table
from rich.panel import Panel
from rich import box  # <-- AJOUT : import du module box
from cell import Cell
from ue import UE
from strategies import RSRPStrategy, LoadStrategy, HybridStrategy, BaseStrategy

console = Console()


def run_simulation(trace_file: Path, strategy_name: str,
                   load_threshold: float, hysteresis: float, offset: float,
                   ttt_ms: int, hybrid_margin: float,
                   verbose: bool = False) -> None:
    """
    Exécute la simulation à partir d'un fichier CSV.
    Les colonnes attendues : timestamp_ms, serving_rsrp, neighbor_rsrp, serving_load, neighbor_load
    """
    # Création des cellules initiales (valeurs par défaut)
    serving = Cell(id="Serving", rsrp=-80.0, load=50.0)
    neighbor = Cell(id="Neighbor", rsrp=-85.0, load=40.0)
    ue = UE(id="UE1", serving_cell=serving, neighbor_cells=[neighbor])

    # Instanciation de la stratégie
    strategy: BaseStrategy
    if strategy_name == "rsrp":
        strategy = RSRPStrategy(hysteresis, offset, ttt_ms)
    elif strategy_name == "load":
        strategy = LoadStrategy(load_threshold, ttt_ms)
    elif strategy_name == "hybrid":
        strategy = HybridStrategy(hysteresis, offset, load_threshold, hybrid_margin, ttt_ms)
    else:
        raise ValueError(f"Stratégie inconnue : {strategy_name}")

    # Lecture du fichier CSV
    with open(trace_file, 'r', newline='') as f:
        reader = csv.DictReader(f)
        # Vérification des colonnes
        required = {'timestamp_ms', 'serving_rsrp', 'neighbor_rsrp', 'serving_load', 'neighbor_load'}
        if not required.issubset(reader.fieldnames):
            missing = required - set(reader.fieldnames)
            raise ValueError(f"Colonnes manquantes dans le CSV : {missing}")

        # Estimation du nombre total de lignes pour la barre de progression
        f.seek(0)
        total_lines = sum(1 for _ in reader) - 1  # moins l'en-tête
        f.seek(0)
        next(reader)  # sauter l'en-tête

        progress = Progress(
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
            TimeElapsedColumn(),
            console=console,
        )
        task = progress.add_task("[cyan]Traitement des échantillons...", total=total_lines)

        prev_timestamp = None
        handover_count = 0
        line_idx = 0

        with progress:
            for row in reader:
                line_idx += 1
                timestamp = int(row['timestamp_ms'])
                serving_rsrp = float(row['serving_rsrp'])
                neighbor_rsrp = float(row['neighbor_rsrp'])
                serving_load = float(row['serving_load'])
                neighbor_load = float(row['neighbor_load'])

                # Mise à jour des métriques des cellules
                ue.serving_cell.rsrp = serving_rsrp
                ue.serving_cell.load = serving_load
                ue.neighbor_cells[0].rsrp = neighbor_rsrp
                ue.neighbor_cells[0].load = neighbor_load

                # Calcul du delta de temps
                if prev_timestamp is None:
                    delta = 0
                else:
                    delta = timestamp - prev_timestamp
                    if delta < 0:
                        delta = 0
                prev_timestamp = timestamp

                # Évaluation de la décision
                decision, justification, trace = strategy.evaluate(ue, delta)

                # Affichage si handover ou si verbose
                if decision:
                    console.print(f"t={timestamp}ms : [bold green]HANDOVER[/] | {justification}")
                elif verbose:
                    console.print(f"t={timestamp}ms : [yellow]NO HO[/] | {justification}")

                # Exécution du handover si décision positive
                if decision:
                    success = ue.perform_handover()
                    if success:
                        handover_count += 1
                        strategy.reset_counter()
                        if verbose:
                            console.print(f"  --> Handover effectué, nouvelle serveuse : {ue.serving_cell.id}")

                progress.update(task, advance=1)

        # Résumé
        result_table = Table(title="Résumé de la simulation", box=box.ROUNDED)
        result_table.add_column("Métrique", style="cyan")
        result_table.add_column("Valeur", justify="right")
        result_table.add_row("Lignes traitées", str(line_idx))
        result_table.add_row("Handovers", f"[bold green]{handover_count}[/]")
        console.print(result_table)
