import typer
from typing import Optional
from pathlib import Path
from rich.console import Console
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.panel import Panel
from rich import box

from cell import Cell
from ue import UE
from strategies import RSRPStrategy, LoadStrategy, HybridStrategy, BaseStrategy
from simulation import run_simulation

app = typer.Typer(help="Outil de décision de handover 5G (intra-gNB)")
console = Console()


@app.command(name="handover")
def handover_cmd(
    serving_rsrp: float = typer.Option(-80.0, "--serving-rsrp", help="RSRP de la cellule serveuse (dBm)"),
    neighbor_rsrp: float = typer.Option(-85.0, "--neighbor-rsrp", help="RSRP de la cellule voisine (dBm)"),
    serving_load: float = typer.Option(70.0, "--serving-load", help="Charge de la cellule serveuse (%)"),
    neighbor_load: float = typer.Option(50.0, "--neighbor-load", help="Charge de la cellule voisine (%)"),
    load_threshold: float = typer.Option(80.0, "--load-threshold", help="Seuil de charge pour les stratégies basées sur la charge"),
    hysteresis: float = typer.Option(2.0, "--hysteresis", help="Hystérésis (dB) pour les stratégies RSRP"),
    offset: float = typer.Option(0.0, "--offset", help="Offset (dB) pour les stratégies RSRP"),
    ttt_ms: int = typer.Option(0, "--ttt-ms", help="Time-to-Trigger en millisecondes"),
    hybrid_margin: float = typer.Option(3.0, "--hybrid-margin", help="Marge de tolérance pour la stratégie hybride (dB)"),
    strategy: str = typer.Option("rsrp", "--strategy", help="Stratégie : rsrp, load, hybrid"),
    trace_file: Optional[Path] = typer.Option(None, "--trace-file", "-t", help="Fichier CSV pour une simulation pas à pas"),
    ttt_elapsed: int = typer.Option(0, "--ttt-elapsed", help="Temps déjà écoulé pour le TTT (utilisé en mode interactif)"),
    verbose: bool = typer.Option(False, "--verbose", "-v", help="Affiche des détails supplémentaires"),
):
    """
    Évalue une décision de handover entre deux cellules 5G.
    Si --trace-file est fourni, exécute une simulation complète à partir du fichier CSV.
    Sinon, effectue une décision unique avec les paramètres donnés.
    """
    if trace_file:
        # Mode simulation
        console.print(Panel.fit("[bold cyan]Simulation à partir du fichier[/]", border_style="cyan"))
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            progress.add_task(description="Exécution de la simulation...", total=None)
            run_simulation(
                trace_file=trace_file,
                strategy_name=strategy,
                load_threshold=load_threshold,
                hysteresis=hysteresis,
                offset=offset,
                ttt_ms=ttt_ms,
                hybrid_margin=hybrid_margin,
                verbose=verbose
            )
        return

    # Mode décision unique
    # Création des objets
    serving = Cell(id="Serving", rsrp=serving_rsrp, load=serving_load)
    neighbor = Cell(id="Neighbor", rsrp=neighbor_rsrp, load=neighbor_load)
    ue = UE(id="UE1", serving_cell=serving, neighbor_cells=[neighbor])

    # Instanciation de la stratégie
    strategy_obj: BaseStrategy
    if strategy == "rsrp":
        strategy_obj = RSRPStrategy(hysteresis, offset, ttt_ms)
    elif strategy == "load":
        strategy_obj = LoadStrategy(load_threshold, ttt_ms)
    elif strategy == "hybrid":
        strategy_obj = HybridStrategy(hysteresis, offset, load_threshold, hybrid_margin, ttt_ms)
    else:
        console.print(f"[red]Erreur :[/] stratégie inconnue '{strategy}'")
        raise typer.Exit(code=1)

    # Évaluation
    decision, justification, trace = strategy_obj.evaluate(ue, delta_time_ms=ttt_elapsed)

    # Affichage des métriques
    table = Table(title="Métriques radio", box=box.ROUNDED)
    table.add_column("Cellule", style="cyan")
    table.add_column("RSRP (dBm)", justify="right")
    table.add_column("Charge (%)", justify="right")
    table.add_row("Serving", f"{serving.rsrp:.1f}", f"{serving.load:.1f}")
    table.add_row("Neighbor", f"{neighbor.rsrp:.1f}", f"{neighbor.load:.1f}")
    console.print(table)

    # Affichage du résultat
    if decision:
        console.print(Panel.fit(
            f"[bold green] HANDOVER RECOMMANDÉ[/]\n{justification}",
            border_style="green"
        ))
    else:
        console.print(Panel.fit(
            f"[bold yellow] PAS DE HANDOVER[/]\n{justification}",
            border_style="yellow"
        ))

    if verbose:
        console.print(f"[dim]Trace : {trace}[/]")

    # Option pour exécuter le handover (simulation)
    if decision and typer.confirm("Voulez-vous exécuter le handover ?", default=False):
        success = ue.perform_handover()
        if success:
            console.print(f"[green]Handover effectué : nouvelle serveuse = {ue.serving_cell.id}[/]")
        else:
            console.print("[red]Échec du handover (pas de cellule voisine)[/]")


@app.command()
def version():
    """Affiche la version de l'outil."""
    try:
        from importlib.metadata import version as pkg_version
        ver = pkg_version('handover')
    except Exception:
        # Fallback : lire la version depuis __init__.py
        try:
            from . import __version__ as ver
        except ImportError:
            # Lire manuellement le fichier
            try:
                import ast
                init_file = Path(__file__).parent / "__init__.py"
                with open(init_file, "r") as f:
                    for line in f:
                        if line.startswith("__version__"):
                            ver = ast.literal_eval(line.split("=")[1].strip())
                            break
                    else:
                        ver = "inconnue"
            except Exception:
                ver = "inconnue"
    console.print(f"[bold]Prototype de Décision de Mainlevée Intra-gNB[/] version [cyan]{ver}[/]")


if __name__ == "__main__":
    app()