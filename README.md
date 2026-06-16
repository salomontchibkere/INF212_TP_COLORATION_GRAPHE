# Planification d’Examens par Coloration de Graphes
### Projet L2 Informatique — Théorie des Graphes (Année 2025-2026)

Ce projet propose une solution complète et modulaire en **Python** pour automatiser la planification des examens universitaires de fin de période (trimestre/semestre) sous forme de créneaux horaires et de salles, en évitant tout conflit. Il s'appuie sur la théorie des graphes et la coloration de sommets.

---

## 📂 Structure du Projet

Le code source est structuré de manière propre et modulaire, conformément aux attentes académiques :

*   **`data_generator.py`** : Générateur de données synthétiques réalistes (étudiants, filières, UEs, enseignants, salles) permettant de tester le système avec différentes échelles.
*   **`graph_builder.py`** : Construction du graphe de conflits à partir des inscriptions d'étudiants et des affectations d'enseignants. Il gère la double représentation (matrice et liste d'adjacence), calcule les degrés et fournit un rendu visuel du graphe.
*   **`coloring.py`** : Implémentation des algorithmes de coloration gloutonne **Welsh-Powell** et **DSATUR**, ainsi qu'une fonction de vérification d'intégrité de la coloration.
*   **`room_assignment.py`** : Algorithme d'affectation des salles (Best Fit) prenant en compte les capacités de salles, la spécialisation (salles informatiques vs standards) et les surveillants.
*   **`scheduler.py`** : Planificateur final, export du planning au format CSV (Créneaux x Salles) et auditeur automatique de toutes les contraintes obligatoires.
*   **`optimizer.py`** : Algorithme d'optimisation par **Recuit Simulé** (Simulated Annealing) pour réduire les créneaux et optimiser les contraintes secondaires de confort (espacement des examens par filière, équilibre de la charge).
*   **`main.py`** : Script principal qui orchestre le projet, lance les comparaisons d'algorithmes sur différentes tailles de données et génère les graphiques.

---

## 🛠️ Installation et Dépendances

Le projet utilise les bibliothèques standards de Python et nécessite uniquement deux packages externes pour la manipulation et la visualisation des graphes :

```bash
pip install networkx matplotlib
```

---

## 🚀 Utilisation du Projet

Pour exécuter la démonstration complète, lancez simplement le script `main.py` depuis le terminal :

```bash
python3 main.py
```

### Ce que fait le script automatiquement :
1.  **Génère les données d'examens** : Un jeu de données de 180 étudiants inscrits dans 4 filières et répartis sur 11 UEs, avec 9 salles et 12 enseignants.
2.  **Construit et affiche les statistiques du graphe de conflits** (degrés de chaque matière, nombre de sommets/arêtes).
3.  **Calcule et compare les colorations** : Exécute Welsh-Powell et DSATUR et affiche les temps d'exécution.
4.  **Optimise le planning par Recuit Simulé** pour minimiser les conflits secondaires et équilibrer les charges.
5.  **Attribue les salles** adaptées (capacité et type) et les surveillants.
6.  **Exécute un audit de conformité** pour valider scientifiquement le planning.
7.  **Exporte les résultats** dans le répertoire `data/`.
8.  **Exécute un benchmark de performance** sur 4 échelles (de 50 à 1000 étudiants) pour tracer des courbes comparatives.

---

## 📊 Éléments d'Analyse (Aide pour votre rapport PDF)

### 1. Modélisation en Graphe
*   **Sommets (V)** : Les Unités d'Enseignement (UE).
*   **Arêtes (E)** : Un lien entre $UE_A$ et $UE_B$ existe si :
    *   Au moins un étudiant est inscrit aux deux matières simultanément.
    *   OU les deux matières partagent le même enseignant responsable (impossibilité d'être dans deux salles au même moment).
*   **Couleurs** : Représentent les créneaux horaires d'examens.

### 2. Algorithmes implémentés
*   **Welsh-Powell** : Algorithme glouton classique qui trie les sommets par degré décroissant. Il est très rapide et simple à coder, mais n'est pas optimal.
*   **DSATUR (Degree Saturation)** : Algorithme dynamique qui réévalue à chaque étape quel sommet a le voisinage le plus saturé en couleurs distinctes. Il donne généralement de meilleurs résultats sur des graphes denses et complexes.
*   **Recuit Simulé (Métaheuristique)** : Permet de partir d'une solution valide et de l'améliorer par des perturbations locales en acceptant parfois des dégradations temporaires (selon une probabilité de Boltzmann dépendante de la température) pour sortir des minima locaux.

### 3. Fichiers Générés (Livrables académiques)
Tous les fichiers produits se trouvent dans le dossier `data/` :
*   `data/graphe_colorie.png` : Visualisation du graphe final coloré.
*   `data/planning_final.csv` : Matrice planning finale (Créneau x Salles) prête à être importée dans Excel.
*   `data/comparaison_performances.png` : Graphique comparant le nombre de créneaux et le temps d'exécution.
*   `data/matrice_adjacence.txt` : La matrice d'adjacence brute imprimée au format texte.
