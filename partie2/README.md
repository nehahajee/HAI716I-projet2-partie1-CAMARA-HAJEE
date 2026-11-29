# Projet 2, partie 2 — Le jeu du tee-shirt (Sujet B)

HAI716I — Zéïnab Aly CAMARA et Neha HAJEE.

Une population d'agents doit se mettre d'accord sur une couleur de tee-shirt (rouge ou bleu) sans chef ni vue d'ensemble
(jeu du tee-shirt du cours 5). Chaque agent ne voit que la couleur de son partenaire et change de couleur selon sa règle de
mise à jour, à partir de sa seule mémoire.

## Contenu

| Fichier | Rôle |
|---|---|
| `interface.py` | Contrat commun : couleurs, `Observation`, classe mère `RegleMiseAJour` |
| `jeu.py` | Moteur : agents, population, paires, gains, tours, partie, et les quatre modifications de l'étape 3 |
| `regles.py` | Règles de mise à jour : majorité simple, HCR, copie du partenaire, majorité récente, têtus |
| `experiences.py` | Mesures des étapes 1 et 2, Gains asymétriques et Voisinage |
| `experiences_etape3.py` | Mesures de Têtus et Mémoire |
| `test_moteur.py`, `test_regles.py`, `test_etape3.py` | Tests unitaires |
| `journal_HAJEE.tex`, `journal_CAMARA.tex` (et leurs PDF) | Journaux de bord |
| `captures/` | Captures d'écran citées dans les journaux |
| `resultats/` | CSV et graphiques produits par les scripts |

## Installation

Python 3.10 ou plus récent. Depuis la racine du dépôt :

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r partie2/requirements.txt
cd partie2
```

Toutes les commandes ci-dessous se lancent depuis `partie2/`.

## Tests

```bash
python3 -m unittest -v test_moteur.py test_regles.py test_etape3.py
```

## Relancer chaque simulation

Les graines sont fixées : chaque commande redonne exactement les mêmes résultats.
Gains : +1 si les deux agents portent la même couleur, −1 sinon.

| Simulation | Commande | Paramètres |
|---|---|---|
| Étapes 1 et 2 (les 4 règles) | `python3 experiences.py --regle toutes --n 30 --max-tours 300 --graines 70` | n = 30, 300 tours, graines 0 à 69 |
| Gains asymétriques | `python3 experiences.py --regle hcr --part-pro-rouge 0.75 --bonus 2` | p = 0.25, 0.5 et 0.75, aussi avec `--regle majorite` |
| Voisinage | `python3 experiences.py --regle toutes --largeur 6` | grille 6 × 5 |
| Têtus et Mémoire | `python3 experiences_etape3.py` | n = 40, 300 tours, graines 0 à 69, majorité simple ; têtus 0, 5, 10 et 20 % ; fenêtre k = 1, 3, 5, 10 ; remise à zéro T = 5, 10, 20, 50 |

Pour les gains asymétriques, la série complète :

```bash
for p in 0.25 0.5 0.75; do
  python3 experiences.py --regle hcr --part-pro-rouge $p
  python3 experiences.py --regle majorite --part-pro-rouge $p
done
```

### Options de `experiences.py`

| Option | Défaut | Rôle |
|---|---|---|
| `--regle` | `toutes` | `majorite`, `hcr`, `copie`, `recente` ou `toutes` |
| `--n` | 30 | nombre d'agents |
| `--max-tours` | 300 | nombre maximal de tours |
| `--graines` | 70 | nombre de graines |
| `--seed-depart` | 0 | première graine |
| `--part-pro-rouge` | 0 | part des agents pour qui une réussite en rouge rapporte `--bonus` |
| `--bonus` | 2 | gain d'un agent pro-rouge qui réussit en rouge |
| `--largeur` | 0 | largeur de la grille (0 = appariement au hasard) |

Chaque exécution affiche, pour chaque règle, le taux de convergence, le nombre de tours (moyenne, médiane, minimum, maximum),
les victoires de chaque couleur et le nombre de parties gagnées par la couleur majoritaire au départ. Elle écrit un CSV
(une ligne par graine) et un graphique de la proportion de rouges dans `resultats/`.
