"""
Module de gestion du graphe de conflits pour la planification d'examens
"""

import networkx as nx
import matplotlib.pyplot as plt
from collections import defaultdict
import json


class GrapheConflits:
    """
    Classe représentant le graphe de conflits entre Unités d'Enseignement (UE)
    
    Attributs:
        sommets: dict {id_ue: {"effectif": int, "filiere": str, "labo": bool}}
        liste_adjacence: dict {id_ue: [id_ue_voisin, ...]}
        matrice_adjacence: list[list[int]] ou None (calculée à la demande)
    """
    
    def __init__(self):
        self.sommets = {}           # Dictionnaire des UE
        self.liste_adjacence = defaultdict(list)  # Liste d'adjacence
        self.matrice_adjacence = None  # Matrice (recalculée si besoin)
        self.nx_graph = nx.Graph()   # Pour visualisation
        
    def ajouter_ue(self, ue_id, effectif, filiere, besoin_labo=False):
        """
        Ajoute un sommet (UE) au graphe
        
        Args:
            ue_id: identifiant de l'UE
            effectif: nombre d'étudiants inscrits
            filiere: filière de l'UE (INFO, MATH, etc.)
            besoin_labo: True si nécessite un laboratoire informatique
        """
        self.sommets[ue_id] = {
            'effectif': effectif,
            'filiere': filiere,
            'labo': besoin_labo
        }
        self.nx_graph.add_node(ue_id, effectif=effectif, filiere=filiere)
        self._mettre_a_jour_matrice()
    
    def ajouter_arete(self, ue1, ue2):
        """
        Ajoute une arête entre deux UE (conflit)
        
        Args:
            ue1: premier UE
            ue2: deuxième UE
        """
        # Éviter les doublons
        if ue2 not in self.liste_adjacence[ue1]:
            self.liste_adjacence[ue1].append(ue2)
            self.liste_adjacence[ue2].append(ue1)
            self.nx_graph.add_edge(ue1, ue2)
            self._mettre_a_jour_matrice()
    
    def _mettre_a_jour_matrice(self):
        """Recalcule la matrice d'adjacence à partir de la liste d'adjacence"""
        n = len(self.sommets)
        self.matrice_adjacence = [[0] * n for _ in range(n)]
        
        # Créer un mapping UE -> index
        ue_index = {ue: i for i, ue in enumerate(self.sommets.keys())}
        
        for ue1, voisins in self.liste_adjacence.items():
            for ue2 in voisins:
                i, j = ue_index[ue1], ue_index[ue2]
                self.matrice_adjacence[i][j] = 1
    
    def ajouter_conflit_etudiants(self, ue1, ue2, nb_etudiants_communs):
        """Ajoute une arête si les UE partagent des étudiants"""
        if nb_etudiants_communs > 0:
            self.ajouter_arete(ue1, ue2)
    
    def ajouter_conflit_surveillant(self, ue1, ue2, surveillant_commun=True):
        """Ajoute une arête si les UE partagent un surveillant"""
        if surveillant_commun:
            self.ajouter_arete(ue1, ue2)
    
    def ajouter_interdiction_explicite(self, ue1, ue2):
        """Ajoute une interdiction explicite (même jour)"""
        self.ajouter_arete(ue1, ue2)
    
    def charger_depuis_json(self, chemin_fichier):
        """
        Charge les données depuis un fichier JSON et construit le graphe
        
        Args:
            chemin_fichier: chemin vers le fichier JSON
        """
        with open(chemin_fichier, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Ajouter les UE
        for ue in data['ues']:
            self.ajouter_ue(
                ue['id'],
                ue['effectif'],
                ue['filiere'],
                ue.get('labo', False)
            )
        
        # Ajouter les conflits étudiants
        for conflit in data.get('etudiants_communs', []):
            self.ajouter_conflit_etudiants(
                conflit['ue1'],
                conflit['ue2'],
                conflit['nb_etudiants']
            )
        
        # Ajouter les conflits surveillants
        for conflit in data.get('surveillants_communs', []):
            self.ajouter_conflit_surveillant(
                conflit['ue1'],
                conflit['ue2'],
                True
            )
        
        # Ajouter les interdictions explicites
        for interdiction in data.get('interdictions_explicites', []):
            self.ajouter_interdiction_explicite(
                interdiction['ue1'],
                interdiction['ue2']
            )
        
        return data.get('salles', [])
    
    def nombre_sommets(self):
        """Retourne le nombre d'UE"""
        return len(self.sommets)
    
    def nombre_aretes(self):
        """Retourne le nombre d'arêtes (chaque arête comptée une fois)"""
        return sum(len(voisins) for voisins in self.liste_adjacence.values()) // 2
    
    def degres(self):
        """Retourne un dictionnaire {ue: degre}"""
        return {ue: len(voisins) for ue, voisins in self.liste_adjacence.items()}
    
    def afficher_statistiques(self):
        """Affiche les statistiques du graphe"""
        print("\n" + "="*50)
        print("STATISTIQUES DU GRAPHE DE CONFLITS")
        print("="*50)
        print(f"Nombre de sommets (UE) : {self.nombre_sommets()}")
        print(f"Nombre d'arêtes (conflits) : {self.nombre_aretes()}")
        print("\nDegré de chaque UE :")
        for ue, deg in sorted(self.degres().items(), key=lambda x: -x[1]):
            print(f"  {ue} : {deg}")
        print("="*50)
    
    def visualiser(self, coloration=None, titre="Graphe de conflits"):
        """
        Visualise le graphe avec networkx et matplotlib
        
        Args:
            coloration: dict {ue: couleur} ou None
            titre: titre du graphique
        """
        plt.figure(figsize=(12, 8))
        
        # Préparer les couleurs
        if coloration:
            couleurs = [coloration.get(ue, 'gray') for ue in self.nx_graph.nodes()]
            # Palette de couleurs pour les créneaux
            palette = [
                '#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd',
                '#8c564b', '#e377c2', '#7f7f7f', '#bcbd22', '#17becf'
            ]
            couleurs_viz = [palette[c % len(palette)] if isinstance(c, int) else c for c in couleurs]
        else:
            couleurs_viz = 'lightblue'
        
        # Positionnement des sommets
        pos = nx.spring_layout(self.nx_graph, seed=42, k=1)
        
        # Dessin
        nx.draw(
            self.nx_graph, pos,
            with_labels=True,
            node_color=couleurs_viz,
            node_size=2500,
            font_size=10,
            font_weight='bold',
            edge_color='gray',
            linewidths=2,
            alpha=0.9
        )
        
        plt.title(titre, fontsize=14, fontweight='bold')
        plt.tight_layout()
        
        # Sauvegarde
        chemin_sauvegarde = f"outputs/{titre.replace(' ', '_')}.png"
        plt.savefig(chemin_sauvegarde, dpi=150, bbox_inches='tight')
        print(f"Graphique sauvegardé : {chemin_sauvegarde}")
        
        plt.show()