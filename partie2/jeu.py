from interface import Observation, RegleMiseAJour, ROUGE, BLEU
import random


class Agent:
    def __init__(self, couleur: str, regle: RegleMiseAJour, bonus_rouge: int = 1) -> None:
        self.couleur: str = couleur
        self.memoire: list[Observation] = []
        self.regle = regle
        self.bonus_rouge = bonus_rouge

    def ajout_observation(self, obs):
        self.memoire.append(obs)

    def mettre_a_jour(self, rng):
        self.couleur = self.regle.choisir_couleur(self.memoire, self.couleur, rng)


def creer_population(n, regle, rng, part_pro_rouge=0, bonus=2):
    nb_pro_rouge = int(part_pro_rouge * n)
    population = []
    for i in range(n):
        couleur = rng.choice([ROUGE, BLEU])
        if i < nb_pro_rouge:
            population.append(Agent(couleur, regle, bonus))
        else:
            population.append(Agent(couleur, regle))
    return population


def former_paires(agents, rng):
    melange = list(agents)
    rng.shuffle(melange)
    couples = []
    for i in range(0, len(melange) - 1, 2):
        couples.append((melange[i], melange[i + 1]))
    return couples


def voisins(i, n, largeur):
    ligne, colonne = divmod(i, largeur)
    resultat = []
    if ligne > 0:
        resultat.append(i - largeur)
    if i + largeur < n:
        resultat.append(i + largeur)
    if colonne > 0:
        resultat.append(i - 1)
    if colonne < largeur - 1 and i + 1 < n:
        resultat.append(i + 1)
    return resultat


def former_paires_voisinage(agents, rng, largeur):
    n = len(agents)
    ordre = list(range(n))
    rng.shuffle(ordre)
    libre = [True] * n
    couples = []
    for i in ordre:
        if not libre[i]:
            continue
        candidats = [j for j in voisins(i, n, largeur) if libre[j]]
        if not candidats:
            continue
        j = rng.choice(candidats)
        libre[i] = False
        libre[j] = False
        couples.append((agents[i], agents[j]))
    return couples


def calculer_gain(agent, partenaire):
    if agent.couleur != partenaire.couleur:
        return -1
    if agent.couleur == ROUGE:
        return agent.bonus_rouge
    return 1


def jouer_tour(agents, rng, largeur=None):
    if largeur:
        paires = former_paires_voisinage(agents, rng, largeur)
    else:
        paires = former_paires(agents, rng)
    for a, b in paires:
        a.ajout_observation(Observation(a.couleur, b.couleur, calculer_gain(a, b)))
        b.ajout_observation(Observation(b.couleur, a.couleur, calculer_gain(b, a)))

    for a, b in paires:
        a.mettre_a_jour(rng)
        b.mettre_a_jour(rng)


def est_converge(agents):
    return len({a.couleur for a in agents}) == 1


def proportion_rouges(agents):
    return sum(1 for a in agents if a.couleur == ROUGE) / len(agents)


def jouer_partie(n, regle, max_tours, graine, part_pro_rouge=0, bonus=2, largeur=None):
    rng = random.Random(graine)
    agents = creer_population(n, regle, rng, part_pro_rouge, bonus)
    historique = [proportion_rouges(agents)]

    if est_converge(agents):
        return {"converge": True, "tours": 0, "couleur": agents[0].couleur, "historique": historique}

    for tour in range(1, max_tours + 1):
        jouer_tour(agents, rng, largeur)
        historique.append(proportion_rouges(agents))
        if est_converge(agents):
            return {"converge": True, "tours": tour, "couleur": agents[0].couleur, "historique": historique}

    return {"converge": False, "tours": max_tours, "couleur": None, "historique": historique}
