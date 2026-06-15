import typer
from .simulation import Simulation

app = typer.Typer(
    help="Prototype academique de decision de mainlevee intra-gNB (5G) en ligne de commande.",
    add_completion=False
)

@app.command()
def run(
    serving_rsrp: float = typer.Option(-80.0, "--serving-rsrp", help="RSRP de la cellule serveuse (dBm)"),
    neighbor_rsrp: float = typer.Option(-85.0, "--neighbor-rsrp", help="RSRP de la cellule voisine (dBm)"),
    serving_load: float = typer.Option(70.0, "--serving-load", help="Charge de la cellule serveuse (%)"),
    neighbor_load: float = typer.Option(50.0, "--neighbor-load", help="Charge de la cellule voisine (%)"),
    load_threshold: float = typer.Option(80.0, "--load-threshold", help="Seuil de declenchement base sur la charge (%)"),
    hysteresis: float = typer.Option(2.0, "--hysteresis", help="Hysteresi pour l'evenement A3 (dB)"),
    offset: float = typer.Option(0.0, "--offset", help="Offset pour l'evenement A3 (dB)"),
    strategy: str = typer.Option("rsrp", "--strategy", help="Strategie de decision : 'rsrp', 'load' ou 'hybrid'"),
    latency_ms: int = typer.Option(10, "--latency-ms", help="Latence simulee du reseau (ms)")
):
    """Lance la simulation de mainlevee avec les parametres fournis."""

    strategy_lower = strategy.lower()
    if strategy_lower not in ["rsrp", "load", "hybrid"]:
        typer.echo("ERREUR : La strategie doit etre 'rsrp', 'load' ou 'hybrid'.", err=True)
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
