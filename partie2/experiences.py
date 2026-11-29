import argparse
import csv
import os
import statistics

from interface import ROUGE, BLEU
from jeu import jouer_partie
from regles import RegleMajoriteSimple, RegleHCR, RegleCopiePartenaire, RegleMajoriteRecente

REGLES = {"majorite": RegleMajoriteSimple,
          "hcr": RegleHCR,
          "copie": RegleCopiePartenaire,
          "recente": RegleMajoriteRecente}


def lancer_serie(nom_regle, n, max_tours, graines, part_pro_rouge=0, bonus=2, largeur=0):
    regle = REGLES[nom_regle]()
    resultats = []
    for graine in graines:
        r = jouer_partie(n, regle, max_tours, graine, part_pro_rouge, bonus, largeur or None)
        r["graine"] = graine
        resultats.append(r)
    return resultats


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

    majorite_gagne = sum(1 for r in convergees
                         if (r["historique"][0] > 0.5 and r["couleur"] == ROUGE)
                         or (r["historique"][0] < 0.5 and r["couleur"] == BLEU))
    sans_egalite = sum(1 for r in convergees if r["historique"][0] != 0.5)

    return {"total": total, "nb_convergees": nb_convergees, "taux": taux,
            "moyenne": moyenne, "mediane": mediane, "min": min_tours, "max": max_tours,
            "rouge": rouge, "bleu": bleu,
            "majorite_gagne": majorite_gagne, "sans_egalite": sans_egalite}


def afficher(nom_regle, stats):
    print(f"{nom_regle:8} : {stats['nb_convergees']}/{stats['total']} convergées | "
          f"tours moy {stats['moyenne']}, méd {stats['mediane']} (min {stats['min']}, max {stats['max']}) | "
          f"rouge {stats['rouge']}, bleu {stats['bleu']} | "
          f"majorité initiale gagne {stats['majorite_gagne']}/{stats['sans_egalite']}")


def exporter_csv(resultats, chemin):
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    with open(chemin, "w", newline="") as f:
        ecrivain = csv.writer(f)
        ecrivain.writerow(["graine", "converge", "tours", "couleur", "rouges_initial"])
        for r in resultats:
            ecrivain.writerow([r["graine"], r["converge"], r["tours"], r["couleur"], r["historique"][0]])


def tracer(nom_regle, resultats, chemin, nb_courbes=10):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    plt.figure(figsize=(8, 5))
    for r in resultats[:nb_courbes]:
        plt.plot(r["historique"], label=f"graine {r['graine']}")
    plt.axhline(0.5, color="grey", linestyle="--", linewidth=1)
    plt.ylim(-0.05, 1.05)
    plt.xlabel("tour")
    plt.ylabel("proportion de rouges")
    plt.title(f"Règle {nom_regle} : proportion de rouges au fil des tours")
    plt.legend(fontsize=7, loc="right")
    plt.tight_layout()
    plt.savefig(chemin)
    plt.close()


def main():
    parser = argparse.ArgumentParser(description="Mesures du jeu du tee-shirt")
    parser.add_argument("--regle", default="toutes", choices=list(REGLES) + ["toutes"])
    parser.add_argument("--n", type=int, default=30)
    parser.add_argument("--max-tours", type=int, default=300)
    parser.add_argument("--graines", type=int, default=70)
    parser.add_argument("--seed-depart", type=int, default=0)
    parser.add_argument("--part-pro-rouge", type=float, default=0)
    parser.add_argument("--bonus", type=int, default=2)
    parser.add_argument("--largeur", type=int, default=0)
    args = parser.parse_args()

    graines = range(args.seed_depart, args.seed_depart + args.graines)

    if args.regle == "toutes":
        noms = list(REGLES)
    else:
        noms = [args.regle]

    for nom in noms:
        resultats = lancer_serie(nom, args.n, args.max_tours, graines, args.part_pro_rouge, args.bonus,
                                 args.largeur)
        stats = statistiques(resultats)
        afficher(nom, stats)
        fin = args.seed_depart + args.graines - 1
        suffixe = f"_p{args.part_pro_rouge}_b{args.bonus}" if args.part_pro_rouge > 0 else ""
        if args.largeur:
            suffixe += f"_v{args.largeur}"
        chemin = f"resultats/{nom}_n{args.n}_t{args.max_tours}_g{args.seed_depart}-{fin}{suffixe}.csv"
        exporter_csv(resultats, chemin)
        tracer(nom, resultats, chemin.replace(".csv", ".png"))


if __name__ == "__main__":
    main()
