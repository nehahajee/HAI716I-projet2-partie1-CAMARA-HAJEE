import argparse
import csv
import os
import statistics

from jeu import jouer_partie
from regles import RegleMajoriteSimple, RegleHCR, RegleCopiePartenaire, RegleMajoriteRecente
from interface import ROUGE, BLEU

REGLES = {"majorite": RegleMajoriteSimple,
          "hcr": RegleHCR,
          "copie": RegleCopiePartenaire,
          "recente": RegleMajoriteRecente}

def lancer_serie(nom_regle, n, max_tours, graines):
    regle = REGLES[nom_regle]()
    res = []
    for graine in graines:
        r = jouer_partie(n, regle, max_tours, graine)
        r["graine"] = graine 
        res.append(r)
    return res

def statistiques(resultats):
    convergees = [r for r in resultats if r["converge"]]
    tours = [r["tours"] for r in convergees]

    total = len(resultats)
    nb_convergees = len(convergees)
    taux = nb_convergees / total
    rouge = sum(1 for r in convergees if r["couleur"] == ROUGE)
    bleu = sum(1 for r in convergees if r["couleur"] == BLEU)

    if tours: 
        moyenne = round(statistics.mean(tours), 1)
        mediane = statistics.median(tours)
        min_tours = min(tours)
        max_tours = max(tours)
    else:
        moyenne = mediane = min_tours = max_tours = None

    return {"total": total, "nb_convergees": nb_convergees, "taux": taux,
            "moyenne": moyenne, "mediane": mediane, "min": min_tours, "max": max_tours,
            "rouge": rouge, "bleu": bleu}

def afficher(nom_regle, stats):
    print(f"{nom_regle:8} : {stats['nb_convergees']}/{stats['total']} convergées | "
          f"tours moy {stats['moyenne']}, méd {stats['mediane']} (min {stats['min']}, max {stats['max']}) | "
          f"rouge {stats['rouge']}, bleu {stats['bleu']}")

def main():
    parser = argparse.ArgumentParser(description="Mesures du jeu du tee-shirt:")
    parser.add_argument("--regle", default="toutes", choices=list(REGLES) + ["toutes"])
    parser.add_argument("--n", type=int, default=30)
    parser.add_argument("--max-tours", type=int, default=300)
    parser.add_argument("--graines", type=int, default=70)
    parser.add_argument("--seed-depart", type=int, default=0)
    args = parser.parse_args()

    graines = range(args.seed_depart, args.seed_depart + args.graines)

    if args.regle == "toutes":
        noms = list(REGLES)
    else: 
        noms = [args.regle]

    for nom in noms: 
        resultats = lancer_serie(nom, args.n, args.max_tours, graines)
        stats = statistiques(resultats)
        afficher(nom, stats)

if __name__ == "__main__":
    main()