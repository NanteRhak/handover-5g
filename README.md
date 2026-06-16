# Prototype de Décision de Handover Intra-gNB (5G)

Ce projet implémente un prototype de décision de handover (transfert intercellulaire) pour les réseaux 5G, au sein d'un même nœud B de nouvelle génération (gNB). Il permet d'évaluer, à partir de métriques radio (RSRP, charge), si un équipement utilisateur (UE) doit basculer vers une cellule voisine, selon différentes stratégies de décision.

## Fonctionnalités

- Évaluation d'une décision unique de handover via une interface en ligne de commande (CLI).
- Simulation pas à pas à partir d'un fichier CSV contenant une chronologie d'échantillons.
- Trois stratégies de décision disponibles :
  - **RSRP** : Basée sur le niveau de signal (événement A3 avec hystérésis et offset).
  - **Charge** : Basée sur l'équilibrage de charge (seuil de surcharge).
  - **Hybride** : Combine le niveau de signal et la charge avec une marge de tolérance.
- Prise en compte du Time-to-Trigger (TTT) pour éviter les handovers prématurés (effet ping-pong).
- Affichage clair et structuré des résultats grâce à la bibliothèque `rich`.
- Possibilité de simuler l'exécution effective du handover.

## Structure du projet

Le fichier `README.md` se trouve à la racine du dépôt, tandis que le code source est regroupé dans le répertoire `src`.

```text
.
├── README.md
└── src/
    ├── __init__.py
    ├── cell.py           # Définition de la classe Cell (identifiant, RSRP, charge)
    ├── cli.py            # Interface en ligne de commande utilisant Typer
    ├── main.py           # Point d'entrée principal de l'application
    ├── simulation.py     # Fonction de simulation à partir d'un fichier CSV
    ├── strategies.py     # Classes abstraites et concrètes pour les stratégies de décision
    ├── ue.py             # Définition de la classe UE (cellule serveuse, voisines, exécution)
    └── traces/           # Répertoire contenant des fichiers CSV d'exemple pour la simulation
        ├── handover_success.csv
        ├── load_balancing.csv
        ├── oscillation.csv
        └── test.csv
```

## Prérequis

- Python 3.8 ou supérieur
- Bibliothèques Python :
  - [typer](https://typer.tiangolo.com/) : Pour la construction de l'interface CLI.
  - [rich](https://rich.readthedocs.io/) : Pour l'affichage enrichi et coloré dans le terminal.

## Installation

1. Clonez ce dépôt ou téléchargez les fichiers source.

```bash
git clone https://github.com/NanteRhak/handover-5g.git
```

2. Placez-vous dans le répertoire racine du projet.
3. (Optionnel) Créez et activez un environnement virtuel :
   ```bash
   python -m venv venv
   source venv/bin/activate  # Sous Windows : venv\Scripts\activate
   ```
4. Installez les dépendances :
   ```bash
   pip install typer rich
   ```

## Utilisation

Toutes les commandes d'exécution doivent être lancées depuis le répertoire `src`. 

```bash
cd src
```

L'outil s'utilise via la commande `python main.py`. Deux modes principaux sont disponibles.

### 1. Décision unique

Évalue une décision de handover à partir des métriques fournies en paramètres.

```bash
python main.py handover \
    --serving-rsrp -80 \
    --neighbor-rsrp -75 \
    --serving-load 60 \
    --neighbor-load 40 \
    --strategy rsrp \
    --hysteresis 2 \
    --offset 0
```

#### Options de la ligne de commande

| Option | Description |
| --- | --- |
| `--serving-rsrp` | RSRP de la cellule serveuse (dBm) |
| `--neighbor-rsrp` | RSRP de la cellule voisine (dBm) |
| `--serving-load` | Charge de la cellule serveuse (%) |
| `--neighbor-load` | Charge de la cellule voisine (%) |
| `--strategy` | Stratégie à utiliser : `rsrp`, `load` ou `hybrid` |
| `--hysteresis` | Hystérésis en dB pour les stratégies RSRP et hybride |
| `--offset` | Offset en dB (événement A3) |
| `--load-threshold` | Seuil de charge pour les stratégies basées sur la charge |
| `--hybrid-margin` | Marge de tolérance pour la stratégie hybride (dB) |
| `--ttt-ms` | Time-to-Trigger en millisecondes |
| `--ttt-elapsed` | Temps déjà écoulé pour le TTT (utile en mode interactif) |
| `--verbose`, `-v` | Affiche des détails supplémentaires sur le processus de décision |

Si la décision est positive, l'outil propose d'exécuter le handover (simulation).

### 2. Simulation à partir d'un fichier CSV

Exécute une simulation séquentielle à partir d'un fichier de traces.

```bash
python main.py handover --trace-file traces/handover_success.csv --strategy rsrp --ttt-ms 100
```

Le fichier CSV doit contenir les colonnes suivantes (avec en-tête) :
- `timestamp_ms` : Temps en millisecondes.
- `serving_rsrp` : RSRP de la cellule serveuse (dBm).
- `neighbor_rsrp` : RSRP de la cellule voisine (dBm).
- `serving_load` : Charge de la cellule serveuse (%).
- `neighbor_load` : Charge de la cellule voisine (%).

L'outil lit séquentiellement les lignes, met à jour les métriques des cellules, évalue la condition à chaque pas et applique le TTT le cas échéant. Un résumé final indique le nombre de handovers déclenchés.

### Commandes de test des fichiers CSV

Des fichiers d'exemple sont fournis dans le répertoire `src/traces/`. Voici les commandes recommandées pour tester chaque scénario :

**Test de handover réussi (Stratégie RSRP) :**
```bash
python main.py handover --trace-file traces/handover_success.csv --strategy rsrp --hysteresis 2 --ttt-ms 100
```

**Test d'équilibrage de charge (Stratégie Charge) :**
```bash
python main.py handover --trace-file traces/load_balancing.csv --strategy load --load-threshold 70
```

**Test de gestion des oscillations (Stratégie Hybride avec TTT) :**
```bash
python main.py handover --trace-file traces/oscillation.csv --strategy hybrid --hysteresis 3 --hybrid-margin 1 --ttt-ms 200
```

**Test basique (Stratégie RSRP par défaut) :**
```bash
python main.py handover --trace-file traces/test.csv --strategy rsrp
```

### Aide générale

Pour afficher l'aide complète de l'outil :
```bash
python main.py --help
```

## Stratégies de décision

### RSRP (Événement A3)
Le handover est déclenché si la condition suivante est remplie :
`RSRP_voisin + offset > RSRP_serveur + hysteresis`

### Charge (Équilibrage de charge)
Le handover est déclenché si la cellule serveuse est surchargée et la cellule voisine dispose de capacités :
`charge_serveuse > seuil` ET `charge_voisine < seuil`

### Hybride
Combine les deux approches précédentes :
- Si la charge serveuse est critique (`charge >= seuil`), un handover est envisagé dès que la condition A3 est quasi satisfaite (avec une marge de tolérance).
- Sinon, la condition A3 stricte est requise.

Formellement, la condition est vraie si :
`(A3_strict ET charge_non_critique) OU (charge_critique ET A3_marginee)`

## Exemple de fichier CSV

```csv
timestamp_ms,serving_rsrp,neighbor_rsrp,serving_load,neighbor_load
0,-80,-75,60,40
100,-82,-74,65,38
200,-83,-73,70,35
300,-84,-72,75,32
400,-85,-71,80,30
```
*Cet exemple simule une situation où le signal de la cellule voisine s'améliore progressivement tandis que la charge de la cellule serveuse augmente.*

## Personnalisation et extension

Pour ajouter une nouvelle stratégie de décision :
1. Créez une sous-classe de `BaseStrategy` dans le fichier `src/strategies.py`.
2. Implémentez la méthode `_condition(self, ue: UE) -> bool` avec la logique métier souhaitée.
3. Intégrez la nouvelle stratégie dans la CLI en ajoutant un cas correspondant dans le mapping de la commande `handover` du fichier `src/cli.py`.

## Licence

Ce projet est fourni à titre de démonstration et de preuve de concept. Vous êtes libre de l'utiliser, de le modifier et de l'adapter selon vos besoins, dans le respect des bonnes pratiques de développement.
