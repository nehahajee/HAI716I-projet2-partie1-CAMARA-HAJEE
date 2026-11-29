import random
import unittest

from interface import Observation, RegleMiseAJour, ROUGE, BLEU
from jeu import Agent, creer_population, jouer_tour, jouer_partie
from regles import RegleMajoriteSimple, RegleTetu


class CopierPartenaire(RegleMiseAJour):

    def choisir_couleur(self, memoire, couleur_actuelle, rng):
        if memoire:
            return memoire[-1].couleur_partenaire

        return couleur_actuelle


class TestAgentsTetus(unittest.TestCase):

    def test_nombre_exact_agents_tetus(self):
        agents = creer_population(40, RegleMajoriteSimple(), random.Random(1), nombre_tetus=4, regle_tetu=RegleTetu(), rng_tetus=random.Random(2))

        nombre = sum(
            1 for agent in agents
            if isinstance(agent.regle, RegleTetu)
        )

        self.assertEqual(nombre, 4)

    def test_agent_tetu_ne_change_pas_de_couleur(self):
        agent_tetu = Agent(ROUGE, RegleTetu())
        autre_agent = Agent(BLEU, CopierPartenaire())

        jouer_tour([agent_tetu, autre_agent], random.Random(1))

        self.assertEqual(agent_tetu.couleur, ROUGE)


class TestMemoire(unittest.TestCase):

    def test_limite_memoire_aux_k_dernieres_observations(self):
        agent = Agent(
            ROUGE,
            RegleMajoriteSimple(),
            taille_memoire=3
        )

        for i in range(5):
            agent.ajout_observation(
                Observation(ROUGE, BLEU, i)
            )

        self.assertEqual(len(agent.memoire), 3)
        self.assertEqual(
            [obs.gain for obs in agent.memoire],
            [2, 3, 4]
        )

    def test_k_egal_a_un_equivaut_a_copier_partenaire(self):
        agent = Agent(
            ROUGE,
            RegleMajoriteSimple(),
            taille_memoire=1
        )

        agent.ajout_observation(
            Observation(ROUGE, BLEU, 1)
        )

        agent.mettre_a_jour(random.Random(1))

        self.assertEqual(agent.couleur, BLEU)

    def test_remise_a_zero_apres_T_tours(self):
        agents = [
            Agent(ROUGE, CopierPartenaire()),
            Agent(BLEU, CopierPartenaire()),
            Agent(ROUGE, CopierPartenaire())
        ]

        rng = random.Random(1)

        # Au premier tour, la mémoire n'est pas encore vidée.
        jouer_tour(agents, rng, numero_tour=1, periode_reset=2)

        self.assertGreater(
            sum(len(agent.memoire) for agent in agents),
            0
        )

        # Au deuxième tour, toutes les mémoires sont vidées.
        jouer_tour(agents, rng, numero_tour=2, periode_reset=2)

        for agent in agents:
            self.assertEqual(agent.memoire, [])


    def test_reproductibilite_avec_options_etape3(self):
        r1 = jouer_partie(40, RegleMajoriteSimple(), 100, 42, nombre_tetus=4, 
                          regle_tetu=RegleTetu(), taille_memoire=3, periode_reset=10)

        r2 = jouer_partie(40, RegleMajoriteSimple(), 100, 42, nombre_tetus=4, 
                          regle_tetu=RegleTetu(), taille_memoire=3, periode_reset=10)

        self.assertEqual(r1, r2)


if __name__ == "__main__":
    unittest.main()