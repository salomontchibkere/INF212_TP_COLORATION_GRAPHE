import json
import os
import time
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from data_generator import generate_academic_data
from graph_builder import ConflictGraph
from coloring import welsh_powell, dsatur, verify_coloring
from room_assignment import assign_rooms
from scheduler import ExamScheduler
from optimizer import simulated_annealing, calculate_schedule_cost

def run_performance_benchmarks():
    """
    Génère plusieurs tailles de jeux de données et compare les algorithmes.
    """
    print("\n" + "="*50)
    # Comparatif de performance sur plusieurs tailles de données
    print(" EXECUTION DU BENCHMARK DE PERFORMANCE")
    print("="*50)
    
    sizes = [
        {"students": 50, "rooms": 5, "teachers": 6, "label": "Petit (50 etu)"},
        {"students": 150, "rooms": 8, "teachers": 10, "label": "Moyen (150 etu)"},
        {"students": 500, "rooms": 12, "teachers": 15, "label": "Grand (500 etu)"},
        {"students": 1000, "rooms": 15, "teachers": 20, "label": "Très Grand (1000 etu)"}
    ]
    
    results = {
        "labels": [],
        "wp_colors": [], "wp_times": [],
        "ds_colors": [], "ds_times": [],
        "opt_colors": [], "opt_times": []
    }
    
    benchmark_dir = "data/benchmarks"
    os.makedirs(benchmark_dir, exist_ok=True)
    
    print(f"{'Jeu de Données':<25} | {'WP Créneaux':<12} | {'WP Temps (s)':<12} | {'DS Créneaux':<12} | {'DS Temps (s)':<12} | {'OPT Créneaux':<12}")
    print("-" * 97)
    
    for size in sizes:
        # Générer
        dataset = generate_academic_data(
            num_students=size["students"],
            num_rooms=size["rooms"],
            num_teachers=size["teachers"],
            output_dir=benchmark_dir
        )
        
        # Charger le graphe
        cg = ConflictGraph(dataset)
        adj_list = cg.adj_list
        degrees = cg.get_vertex_degrees()
        
        # Welsh-Powell
        wp_colors, wp_n, wp_time = welsh_powell(adj_list, degrees)
        
        # DSATUR
        ds_colors, ds_n, ds_time = dsatur(adj_list, degrees)
        
        # Optimisation par Recuit Simulé (depuis DSATUR)
        opt_colors, opt_n, opt_time = simulated_annealing(adj_list, degrees, dataset, ds_colors, max_iter=1000)
        
        results["labels"].append(size["label"])
        results["wp_colors"].append(wp_n)
        results["wp_times"].append(wp_time)
        results["ds_colors"].append(ds_n)
        results["ds_times"].append(ds_time)
        results["opt_colors"].append(opt_n)
        results["opt_times"].append(opt_time)
        
        print(f"{size['label']:<25} | {wp_n:<12} | {wp_time:<12.5f} | {ds_n:<12} | {ds_time:<12.5f} | {opt_n:<12}")

    # Tracer le graphique comparatif de performance
    plt.figure(figsize=(12, 5))
    
    # 1. Comparaison du nombre de couleurs (créneaux)
    plt.subplot(1, 2, 1)
    x = range(len(sizes))
    width = 0.25
    plt.bar([i - width for i in x], results["wp_colors"], width, label="Welsh-Powell", color="#1f77b4")
    plt.bar(x, results["ds_colors"], width, label="DSATUR", color="#ff7f0e")
    plt.bar([i + width for i in x], results["opt_colors"], width, label="Recuit Simulé", color="#2ca02c")
    plt.xticks(x, results["labels"])
    plt.ylabel("Nombre de créneaux requis (couleurs)")
    plt.title("Comparaison du nombre de créneaux")
    plt.legend()
    plt.grid(True, linestyle="--", alpha=0.6)
    
    # 2. Comparaison des temps d'exécution
    plt.subplot(1, 2, 2)
    plt.plot(results["labels"], results["wp_times"], marker='o', label="Welsh-Powell", color="#1f77b4", linewidth=2)
    plt.plot(results["labels"], results["ds_times"], marker='s', label="DSATUR", color="#ff7f0e", linewidth=2)
    plt.ylabel("Temps d'exécution (secondes)")
    plt.title("Comparaison des temps d'exécution")
    plt.yscale("log")  # Échelle logarithmique car les écarts peuvent être importants
    plt.legend()
    plt.grid(True, linestyle="--", alpha=0.6)
    
    plt.tight_layout()
    perf_img = "data/comparaison_performances.png"
    plt.savefig(perf_img, dpi=300)
    plt.close()
    print(f"\nGraphique des performances enregistré dans : {perf_img}")
    print("="*50 + "\n")


def main():
    # 1. Génération du jeu de données principal (Moyen)
    print("1. Génération du jeu de données principal...")
    dataset = generate_academic_data(num_students=180, num_rooms=9, num_teachers=12, output_dir="data")
    
    # 2. Construction du graphe
    print("2. Construction du graphe de conflits...")
    cg = ConflictGraph(dataset)
    cg.print_graph_stats()
    
    # Enregistrer la matrice d'adjacence dans un fichier texte pour le rapport
    matrix_path = "data/matrice_adjacence.txt"
    with open(matrix_path, "w", encoding="utf-8") as f:
        f.write(cg.get_adjacency_matrix_str())
    print(f"Matrice d'adjacence enregistrée dans : {matrix_path}")

    # 3. Coloration du graphe
    print("3. Coloration avec Welsh-Powell et DSATUR...")
    adj_list = cg.adj_list
    degrees = cg.get_vertex_degrees()
    
    wp_colors, wp_n, wp_time = welsh_powell(adj_list, degrees)
    ds_colors, ds_n, ds_time = dsatur(adj_list, degrees)
    
    # Vérification de la coloration
    wp_ok, wp_msg = verify_coloring(adj_list, wp_colors)
    ds_ok, ds_msg = verify_coloring(adj_list, ds_colors)
    
    print(f" - Welsh-Powell : {wp_n} créneaux en {wp_time:.6f}s (Vérification: {wp_msg})")
    print(f" - DSATUR       : {ds_n} créneaux en {ds_time:.6f}s (Vérification: {ds_msg})")
    
    # 4. Optimisation par Recuit Simulé (Optionnel / Bonus)
    print("4. Optimisation de la coloration par Recuit Simulé...")
    # On commence à partir de la coloration DSATUR
    opt_colors, opt_n, opt_time = simulated_annealing(
        adj_list, degrees, dataset, ds_colors, max_iter=2500
    )
    opt_ok, opt_msg = verify_coloring(adj_list, opt_colors)
    print(f" - Recuit Simulé: {opt_n} créneaux en {opt_time:.6f}s (Vérification: {opt_msg})")
    
    # Comparaison des coûts de planification (contraintes de qualité)
    initial_cost = calculate_schedule_cost(ds_colors, adj_list, dataset)
    final_cost = calculate_schedule_cost(opt_colors, adj_list, dataset)
    print(f" - Coût avant optimisation (DSATUR) : {initial_cost:.2f}")
    print(f" - Coût après optimisation (Recuit) : {final_cost:.2f} (Réduction: {((initial_cost - final_cost)/initial_cost)*100:.1f}%)")

    # 5. Visualisation du graphe coloré final (avec la coloration optimisée)
    print("5. Génération du rendu visuel du graphe coloré...")
    cg.visualize_graph(colors_dict=opt_colors, output_path="data/graphe_colorie.png")

    # 6. Affectation des salles
    print("6. Affectation des salles sous contraintes...")
    assignments, room_details, room_errors = assign_rooms(opt_colors, dataset)
    if room_errors:
        print(f"⚠️ Alertes lors de l'affectation des salles :")
        for err in room_errors:
            print(f"   - {err}")
            
    # 7. Planification et Audit Final
    print("7. Planification finale et audit des contraintes...")
    scheduler = ExamScheduler(dataset, opt_colors, assignments, room_details)
    scheduler.print_audit_report()
    
    # 8. Export CSV
    csv_path = "data/planning_final.csv"
    scheduler.export_to_csv(csv_path)
    
    # 9. Lancer les tests comparatifs généraux
    run_performance_benchmarks()
    
    print("\n" + "="*50)
    print(" TOUS LES LIVRABLES ONT ÉTÉ GÉNÉRÉS")
    print("="*50)
    print("- Graphe de conflit coloré : data/graphe_colorie.png")
    print("- Fichier CSV du planning : data/planning_final.csv")
    print("- Courbes de performance : data/comparaison_performances.png")
    print("- Matrice d'adjacence (texte) : data/matrice_adjacence.txt")
    print("="*50 + "\n")

    # Ouverture automatique des graphiques
    try:
        import subprocess
        print("Ouverture automatique des rendus visuels...")
        subprocess.run(["xdg-open", "data/graphe_colorie.png"], check=False)
        subprocess.run(["xdg-open", "data/comparaison_performances.png"], check=False)
    except Exception as e:
        print(f"Note : Impossible d'ouvrir les images automatiquement (environnement sans interface graphique ou xdg-open manquant) : {e}")

if __name__ == "__main__":
    main()
