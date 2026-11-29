import csv
import os
import statistics

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from jeu import jouer_partie
from regles import RegleMajoriteSimple, RegleTetu


N = 40
MAX_TOURS = 300
NOMBRE_GRAINES = 70
SEED_DEPART = 0


def lancer_serie(
    graines,
    nombre_tetus=0,
    taille_memoire=None,
    periode_reset=None
):
    resultats = []

    for graine in graines:
        resultat = jouer_partie(
            N,
            RegleMajoriteSimple(),
            MAX_TOURS,
            graine,
            nombre_tetus=nombre_tetus,
            regle_tetu=RegleTetu(),
            taille_memoire=taille_memoire,
            periode_reset=periode_reset
        )

        resultat["graine"] = graine
        resultats.append(resultat)

    return resultats


def calculer_statistiques(resultats):
    convergees = [
        resultat
        for resultat in resultats
        if resultat["converge"]
    ]

    tours = [
        resultat["tours"]
        for resultat in convergees
    ]

    total = len(resultats)
    nombre_convergees = len(convergees)
    taux = 100 * nombre_convergees / total

    if tours:
        moyenne = round(statistics.mean(tours), 1)
        mediane = statistics.median(tours)
        minimum = min(tours)
        maximum = max(tours)
    else:
        moyenne = mediane = minimum = maximum = None

    rouge = sum(
        1 for resultat in convergees
        if resultat["couleur"] == "rouge"
    )

    bleu = sum(
        1 for resultat in convergees
        if resultat["couleur"] == "bleu"
    )

    return {
        "total": total,
        "convergees": nombre_convergees,
        "taux": taux,
        "moyenne": moyenne,
        "mediane": mediane,
        "minimum": minimum,
        "maximum": maximum,
        "rouge": rouge,
        "bleu": bleu
    }


def afficher_resultats(nom, statistiques):
    print(f"\n{nom}")
    print(
        f"Convergence : {statistiques['convergees']}/"
        f"{statistiques['total']} "
        f"({statistiques['taux']:.1f} %)"
    )

    if statistiques["moyenne"] is not None:
        print(
            f"Tours : moyenne {statistiques['moyenne']}, "
            f"mediane {statistiques['mediane']}, "
            f"minimum {statistiques['minimum']}, "
            f"maximum {statistiques['maximum']}"
        )
    else:
        print("Aucune partie n'a convergé.")

    print(
        f"Couleur finale : rouge {statistiques['rouge']}, "
        f"bleu {statistiques['bleu']}"
    )


def exporter_csv(resultats, chemin):
    with open(chemin, "w", newline="", encoding="utf-8") as fichier:
        ecrivain = csv.writer(fichier)

        ecrivain.writerow([
            "graine",
            "converge",
            "tours",
            "couleur",
            "proportion_rouges_initiale"
        ])

        for resultat in resultats:
            ecrivain.writerow([
                resultat["graine"],
                resultat["converge"],
                resultat["tours"],
                resultat["couleur"],
                resultat["historique"][0]
            ])


def tracer(nom, resultats, chemin):
    plt.figure(figsize=(8, 5))

    for resultat in resultats[:10]:
        plt.plot(
            resultat["historique"],
            label=f"graine {resultat['graine']}"
        )

    plt.axhline(
        0.5,
        color="grey",
        linestyle="--",
        linewidth=1
    )

    plt.ylim(-0.05, 1.05)
    plt.xlabel("Tour")
    plt.ylabel("Proportion d'agents rouges")
    plt.title(nom)
    plt.legend(fontsize=7)
    plt.tight_layout()
    plt.savefig(chemin)
    plt.close()


def executer_configuration(
    nom_fichier,
    description,
    graines,
    nombre_tetus=0,
    taille_memoire=None,
    periode_reset=None
):
    print("\n" + "=" * 50)

    resultats = lancer_serie(
        graines,
        nombre_tetus,
        taille_memoire,
        periode_reset
    )

    statistiques = calculer_statistiques(resultats)
    afficher_resultats(description, statistiques)

    chemin_csv = f"resultats/{nom_fichier}.csv"
    chemin_png = f"resultats/{nom_fichier}.png"

    exporter_csv(resultats, chemin_csv)
    tracer(description, resultats, chemin_png)

    print(f"CSV : {chemin_csv}")
    print(f"Graphique : {chemin_png}")


def main():
    os.makedirs("resultats", exist_ok=True)

    graines = range(
        SEED_DEPART,
        SEED_DEPART + NOMBRE_GRAINES
    )

    print("EXPÉRIENCES DE L'ÉTAPE 3")
    print(f"Population : {N} agents")
    print(f"Maximum de tours : {MAX_TOURS}")
    print(
        f"Graines : {SEED_DEPART} à "
        f"{SEED_DEPART + NOMBRE_GRAINES - 1}"
    )
    print("Règle des agents non têtus : majorité simple")

    # Première série : agents têtus.
    for pourcentage, nombre in [
        (0, 0),
        (5, 2),
        (10, 4),
        (20, 8)
    ]:
        executer_configuration(
            f"etape3_tetus_{pourcentage}",
            f"Agents têtus : {pourcentage} %",
            graines,
            nombre_tetus=nombre
        )

    # Deuxième série : taille de la mémoire.
    for k in [1, 3, 5, 10]:
        executer_configuration(
            f"etape3_memoire_k{k}",
            f"Mémoire limitée : k = {k}",
            graines,
            taille_memoire=k
        )

    # Troisième série : remise à zéro périodique.
    for t in [5, 10, 20, 50]:
        executer_configuration(
            f"etape3_memoire_T{t}",
            f"Remise a zero tous les T = {t} tours",
            graines,
            periode_reset=t
        )


if __name__ == "__main__":
    main()