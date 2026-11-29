from interface import Observation, RegleMiseAJour, ROUGE, BLEU
import random


class Agent:
    def __init__(self, couleur, regle, taille_memoire=None):
        if taille_memoire is not None and taille_memoire < 1:
            raise ValueError("La taille de mémoire doit être positive.")

        self.couleur = couleur
        self.memoire = []
        self.regle = regle
        self.taille_memoire = taille_memoire

    def ajout_observation(self, obs):
        self.memoire.append(obs)

        if self.taille_memoire is not None:
            self.memoire = self.memoire[-self.taille_memoire:]

    def vider_memoire(self):
        self.memoire.clear()

    def mettre_a_jour(self, rng):
        self.couleur = self.regle.choisir_couleur(
            self.memoire,
            self.couleur,
            rng
        )


def creer_population(n, regle, rng, nombre_tetus=0, regle_tetu=None, taille_memoire=None, rng_tetus=None):
    
    if nombre_tetus < 0 or nombre_tetus > n:
        raise ValueError("Nombre d'agents têtus invalide.")

    if nombre_tetus > 0 and regle_tetu is None:
        raise ValueError("Une règle Tetu doit être fournie.")

    if rng_tetus is None:
        rng_tetus = rng

    indices_tetus = set(
        rng_tetus.sample(range(n), nombre_tetus)
    )

    population = []

    for i in range(n):
        couleur = rng.choice([ROUGE, BLEU])

        if i in indices_tetus:
            regle_agent = regle_tetu
        else:
            regle_agent = regle

        agent = Agent(
            couleur,
            regle_agent,
            taille_memoire
        )

        population.append(agent)

    return population


def former_paires(agents, rng):
    melange = list(agents)
    rng.shuffle(melange)
    couples = []
    for i in range(0, len(melange) - 1, 2):
        couples.append((melange[i], melange[i + 1]))
    return couples


def jouer_tour(agents, rng, numero_tour=1, periode_reset=None):

    if periode_reset is not None and periode_reset < 1:
        raise ValueError("La période doit être positive")
    
    paires = former_paires(agents, rng)

    # Première étape : enregistrer toutes les observations.
    for a, b in paires:
        if a.couleur == b.couleur:
            gain = 1
        else:
            gain = -1

        a.ajout_observation(
            Observation(a.couleur, b.couleur, gain)
        )

        b.ajout_observation(
            Observation(b.couleur, a.couleur, gain)
        )

    # Deuxième étape : mettre à jour les couleurs.
    for a, b in paires:
        a.mettre_a_jour(rng)
        b.mettre_a_jour(rng)

    # Troisième étape : vider les mémoires à la fin
    # des tours correspondant à la période choisie.
    if periode_reset is not None:
        if periode_reset < 1:
            raise ValueError("La période doit être positive.")

        if numero_tour % periode_reset == 0:
            for agent in agents:
                agent.vider_memoire()


def est_converge(agents):
    return len({a.couleur for a in agents}) == 1


def proportion_rouges(agents):
    return sum(1 for a in agents if a.couleur == ROUGE) / len(agents)


def jouer_partie(n, regle, max_tours, graine, nombre_tetus=0, regle_tetu=None, taille_memoire=None, periode_reset=None):
    
    if periode_reset is not None and periode_reset < 1:
        raise ValueError("La période de remise à zéro doit être positive.")

    rng = random.Random(graine)

    # Générateur indépendant pour sélectionner les agents têtus.
    # Cela évite de modifier les tirages utilisés pour les rencontres.
    if graine is None:
        rng_tetus = random.Random()
    else:
        rng_tetus = random.Random(graine + 104729)

    agents = creer_population(n, regle, rng, nombre_tetus, regle_tetu, taille_memoire, rng_tetus)

    historique = [proportion_rouges(agents)]

    if est_converge(agents):
        return {
            "converge": True,
            "tours": 0,
            "couleur": agents[0].couleur,
            "historique": historique
        }

    for tour in range(1, max_tours + 1):
        jouer_tour(agents, rng, numero_tour=tour, periode_reset=periode_reset)

        historique.append(proportion_rouges(agents))

        if est_converge(agents):
            return {
                "converge": True,
                "tours": tour,
                "couleur": agents[0].couleur,
                "historique": historique
            }

    return {
        "converge": False,
        "tours": max_tours,
        "couleur": None,
        "historique": historique
    }