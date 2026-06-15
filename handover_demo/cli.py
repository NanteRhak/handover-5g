import typer
from .simulation import Simulation

app = typer.Typer(
    help="Prototype académique de décision de mainlevée intra-gNB (5G) en ligne de commande.",
    add_completion=False
)

@app.command()
def run(
    serving_rsrp: float = typer.Option(-80.0, "--serving-rsrp", help="RSRP de la cellule serveuse (dBm)"),
    neighbor_rsrp: float = typer.Option(-85.0, "--neighbor-rsrp", help="RSRP de la cellule voisine (dBm)"),
    serving_load: float = typer.Option(70.0, "--serving-load", help="Charge de la cellule serveuse (%)"),
    neighbor_load: float = typer.Option(50.0, "--neighbor-load", help="Charge de la cellule voisine (%)"),
    load_threshold: float = typer.Option(80.0, "--load-threshold", help="Seuil de déclenchement basé sur la charge (%)"),
    hysteresis: float = typer.Option(2.0, "--hysteresis", help="Hystérésis pour l'événement A3 (dB)"),
    offset: float = typer.Option(0.0, "--offset", help="Offset pour l'événement A3 (dB)"),
    strategy: str = typer.Option("rsrp", "--strategy", help="Stratégie de décision : 'rsrp', 'load' ou 'hybrid'"),
    latency_ms: int = typer.Option(10, "--latency-ms", help="Latence simulée du réseau (ms)")
):
    """Lance la simulation de mainlevée avec les paramètres fournis."""
    
    strategy_lower = strategy.lower()
    if strategy_lower not in ["rsrp", "load", "hybrid"]:
        typer.echo("❌ Erreur : La stratégie doit être 'rsrp', 'load' ou 'hybrid'.", err=True)
        raise typer.Exit(code=1)

    sim = Simulation(
        serving_rsrp=serving_rsrp,
        neighbor_rsrp=neighbor_rsrp,
        serving_load=serving_load,
        neighbor_load=neighbor_load,
        load_threshold=load_threshold,
        hysteresis=hysteresis,
        offset=offset,
        strategy=strategy_lower,
        latency_ms=latency_ms
    )
    
    sim.run()

if __name__ == "__main__":
    app()
