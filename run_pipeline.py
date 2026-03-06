#!/usr/bin/env python3
"""
Pipeline Data Engineering Complet - Architecture Médaillon
===========================================================

Exécution complète des 10 étapes du projet :
1. Analyse de la documentation API
2. Modélisation MCD
3. Couche Bronze (extraction)
4. Nettoyage/Normalisation
5. Création de la base de données
6. Modèle Silver
7. Couche Silver (chargement)
8. Besoins métiers (Gold)
9. Couche Gold (agrégation)
10. Data Visualisation

Source : API NHTSA vPIC
Thématique : Marques automobiles de prestige

Auteur : Senior Data Engineer
Cours : Data Mining - Nicolas Jaume
"""

import sys
import subprocess
from datetime import datetime
from pathlib import Path


def print_header(step_num: int, step_name: str):
    """Affiche l'en-tête d'une étape"""
    print("\n" + "=" * 80)
    print(f"ÉTAPE {step_num}/10 : {step_name}")
    print("=" * 80 + "\n")


def run_script(script_path: str, step_num: int, step_name: str) -> bool:
    """
    Exécute un script Python

    Args:
        script_path: Chemin vers le script
        step_num: Numéro de l'étape
        step_name: Nom de l'étape

    Returns:
        True si succès, False sinon
    """

    print_header(step_num, step_name)

    try:
        # Utiliser le Python de l'environnement virtuel
        result = subprocess.run(
            ["python", script_path],
            check=True,
            capture_output=False,
            text=True
        )

        print(f"\n✓ Étape {step_num} terminée avec succès")
        return True

    except subprocess.CalledProcessError as e:
        print(f"\n✗ ERREUR à l'étape {step_num} : {e}")
        return False


def main():
    """Point d'entrée principal du pipeline"""

    start_time = datetime.now()

    print("=" * 80)
    print("PIPELINE DATA ENGINEERING - ARCHITECTURE MÉDAILLON")
    print("=" * 80)
    print(f"\nDébut d'exécution : {start_time.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Répertoire de travail : {Path.cwd()}")
    print()

    # Liste des étapes à exécuter
    steps = [
        (1, "Analyse de la documentation API", "scripts/01_api_exploration.py"),
        (3, "Couche Bronze - Extraction", "scripts/03_bronze_extraction.py"),
        (4, "Nettoyage et Normalisation", "scripts/04_data_cleaning.py"),
        (5, "Création de la base de données", "scripts/05_create_database.py"),
        (7, "Couche Silver - Chargement", "scripts/07_load_silver.py"),
        (9, "Couche Gold - Agrégation", "scripts/09_gold_layer.py"),
        (10, "Data Visualisation", "scripts/10_data_visualization.py"),
    ]

    # Compteurs
    success_count = 0
    failed_count = 0

    # Exécuter chaque étape
    for step_num, step_name, script_path in steps:
        if run_script(script_path, step_num, step_name):
            success_count += 1
        else:
            failed_count += 1
            print(f"\n⚠ Arrêt du pipeline suite à l'échec de l'étape {step_num}")
            break

    # Résumé final
    end_time = datetime.now()
    duration = end_time - start_time

    print("\n" + "=" * 80)
    print("RÉSUMÉ DU PIPELINE")
    print("=" * 80)

    print(f"\nDébut    : {start_time.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Fin      : {end_time.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Durée    : {duration.total_seconds():.2f} secondes")

    print(f"\nÉtapes exécutées avec succès : {success_count}/{len(steps)}")
    print(f"Étapes échouées              : {failed_count}/{len(steps)}")

    if failed_count == 0:
        print("\n🎉 PIPELINE COMPLET EXÉCUTÉ AVEC SUCCÈS ! 🎉")
        print("\nRésultats disponibles :")
        print("  - Données Bronze    : bronze/source=nhtsa/endpoint=getmodels/")
        print("  - Données Silver    : automotive_data.db (tables MARQUE, MODELE)")
        print("  - Données Gold      : gold/kpi_models_per_brand.csv")
        print("  - Visualisations    : gold/visualizations/")
        print("  - Documentation     : docs/")

        return 0
    else:
        print("\n✗ Le pipeline a échoué.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
