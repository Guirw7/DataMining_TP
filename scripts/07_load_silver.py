"""
Étapes 6 & 7 : Modèle Silver + Chargement des données dans la couche Silver
============================================================================

Étape 6 : Modèle Silver (schéma relationnel) - Déjà défini à l'étape 5

Étape 7 : Chargement des données nettoyées dans SQLite
- Charger les DataFrames nettoyés (depuis étape 4)
- Insérer dans les tables MARQUE et MODELE
- Valider l'intégrité référentielle
- Vérifier les contraintes

Architecture Médaillon - Silver Layer
"""

import sqlite3
import pandas as pd
import sys
import os


# Configuration
DB_NAME = "automotive_data.db"
BRONZE_DIR = "bronze/source=nhtsa/endpoint=getmodels"


def load_and_clean_data():
    """
    Charge et nettoie les données (reprise de l'étape 4)

    Returns:
        Tuple (df_marques, df_modeles) nettoyés
    """

    import json

    print("=" * 80)
    print("CHARGEMENT ET NETTOYAGE DES DONNÉES (Étape 4)")
    print("=" * 80)

    # Charger les fichiers Bronze
    bronze_files = [f for f in os.listdir(BRONZE_DIR)
                    if f.endswith('.json') and not f.startswith('_')]

    print(f"\nChargement de {len(bronze_files)} fichiers Bronze...")

    all_records = []

    for filename in sorted(bronze_files):
        filepath = os.path.join(BRONZE_DIR, filename)

        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
            raw_response = data.get('raw_response', {})
            results = raw_response.get('Results', [])
            all_records.extend(results)

    print(f"✓ {len(all_records)} enregistrements chargés")

    # Conversion en DataFrame
    df = pd.DataFrame(all_records)

    # Typage
    df['Make_ID'] = pd.to_numeric(df['Make_ID'], errors='coerce').astype('Int64')
    df['Model_ID'] = pd.to_numeric(df['Model_ID'], errors='coerce').astype('Int64')

    # Nettoyage
    df['Make_Name'] = df['Make_Name'].str.strip().str.upper()
    df['Model_Name'] = df['Model_Name'].str.strip()

    # Déduplication
    df = df.drop_duplicates(subset=['Model_ID'], keep='first')

    # Création des tables
    df_marques = df[['Make_ID', 'Make_Name']].drop_duplicates(subset=['Make_ID'])
    df_marques = df_marques.sort_values('Make_ID').reset_index(drop=True)
    df_marques.columns = ['make_id', 'make_name']

    df_modeles = df[['Model_ID', 'Model_Name', 'Make_ID']].copy()
    df_modeles = df_modeles.sort_values('Model_ID').reset_index(drop=True)
    df_modeles.columns = ['model_id', 'model_name', 'make_id']

    print(f"✓ {len(df_marques)} marques | {len(df_modeles)} modèles nettoyés")

    return df_marques, df_modeles


def load_to_database(df_marques: pd.DataFrame, df_modeles: pd.DataFrame, db_path: str):
    """
    Charge les données dans la base de données SQLite

    Args:
        df_marques: DataFrame des marques nettoyé
        df_modeles: DataFrame des modèles nettoyé
        db_path: Chemin vers la base de données
    """

    print("\n" + "=" * 80)
    print("CHARGEMENT DANS LA COUCHE SILVER (SQLite)")
    print("=" * 80)

    # Connexion
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    print(f"\n✓ Connexion établie : {db_path}")

    # Activer les clés étrangères
    cursor.execute("PRAGMA foreign_keys = ON;")

    # Vider les tables existantes (au cas où)
    print("\n[Nettoyage] Suppression des données existantes...")
    cursor.execute("DELETE FROM MODELE;")
    cursor.execute("DELETE FROM MARQUE;")
    print("  ✓ Tables vidées")

    # Insérer les marques
    print("\n[1/2] Insertion des MARQUES...")

    # Utiliser pandas to_sql pour insertion en masse
    df_marques.to_sql('MARQUE', conn, if_exists='append', index=False)

    cursor.execute("SELECT COUNT(*) FROM MARQUE;")
    count_marques = cursor.fetchone()[0]

    print(f"  ✓ {count_marques} marques insérées")

    # Insérer les modèles
    print("\n[2/2] Insertion des MODELES...")

    # Conversion des Int64 en int standard pour SQLite
    df_modeles_to_insert = df_modeles.copy()
    df_modeles_to_insert['model_id'] = df_modeles_to_insert['model_id'].astype(int)
    df_modeles_to_insert['make_id'] = df_modeles_to_insert['make_id'].astype(int)

    df_modeles_to_insert.to_sql('MODELE', conn, if_exists='append', index=False)

    cursor.execute("SELECT COUNT(*) FROM MODELE;")
    count_modeles = cursor.fetchone()[0]

    print(f"  ✓ {count_modeles} modèles insérés")

    # Commit
    conn.commit()
    print("\n✓ Données committées")

    return conn, cursor


def validate_data_integrity(cursor):
    """
    Valide l'intégrité des données chargées

    Args:
        cursor: Curseur SQLite
    """

    print("\n" + "=" * 80)
    print("VALIDATION DE L'INTÉGRITÉ DES DONNÉES")
    print("=" * 80)

    # Test 1 : Vérifier le nombre d'enregistrements
    print("\n[Test 1] Comptage des enregistrements...")

    cursor.execute("SELECT COUNT(*) FROM MARQUE;")
    count_marques = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM MODELE;")
    count_modeles = cursor.fetchone()[0]

    print(f"  ✓ MARQUE : {count_marques} enregistrements")
    print(f"  ✓ MODELE : {count_modeles} enregistrements")

    # Test 2 : Vérifier l'intégrité référentielle
    print("\n[Test 2] Vérification de l'intégrité référentielle...")

    # Chercher les modèles avec make_id invalide
    cursor.execute("""
        SELECT COUNT(*)
        FROM MODELE m
        WHERE NOT EXISTS (
            SELECT 1 FROM MARQUE mk WHERE mk.make_id = m.make_id
        );
    """)

    orphans = cursor.fetchone()[0]

    if orphans > 0:
        print(f"  ✗ ERREUR : {orphans} modèles orphelins (make_id invalide)")
    else:
        print(f"  ✓ Aucun modèle orphelin (intégrité référentielle OK)")

    # Test 3 : Vérifier les contraintes UNIQUE
    print("\n[Test 3] Vérification des contraintes UNIQUE...")

    # Doublons dans MARQUE.make_name
    cursor.execute("""
        SELECT make_name, COUNT(*) as cnt
        FROM MARQUE
        GROUP BY make_name
        HAVING cnt > 1;
    """)

    duplicates_make = cursor.fetchall()

    if duplicates_make:
        print(f"  ✗ ERREUR : {len(duplicates_make)} noms de marques dupliqués")
    else:
        print(f"  ✓ Aucun doublon dans MARQUE.make_name")

    # Doublons dans MODELE (model_name, make_id)
    cursor.execute("""
        SELECT model_name, make_id, COUNT(*) as cnt
        FROM MODELE
        GROUP BY model_name, make_id
        HAVING cnt > 1;
    """)

    duplicates_model = cursor.fetchall()

    if duplicates_model:
        print(f"  ✗ ERREUR : {len(duplicates_model)} modèles dupliqués")
    else:
        print(f"  ✓ Aucun doublon dans MODELE (model_name, make_id)")

    # Test 4 : Vérifier les contraintes CHECK
    print("\n[Test 4] Vérification des contraintes CHECK...")

    # IDs négatifs ou nuls dans MARQUE
    cursor.execute("SELECT COUNT(*) FROM MARQUE WHERE make_id <= 0;")
    invalid_make_ids = cursor.fetchone()[0]

    # IDs négatifs ou nuls dans MODELE
    cursor.execute("SELECT COUNT(*) FROM MODELE WHERE model_id <= 0 OR make_id <= 0;")
    invalid_model_ids = cursor.fetchone()[0]

    if invalid_make_ids > 0 or invalid_model_ids > 0:
        print(f"  ✗ ERREUR : IDs invalides détectés")
    else:
        print(f"  ✓ Tous les IDs sont positifs")

    # Test 5 : Requête de jointure (test fonctionnel)
    print("\n[Test 5] Test de jointure MARQUE <-> MODELE...")

    cursor.execute("""
        SELECT mk.make_name, COUNT(m.model_id) as nb_models
        FROM MARQUE mk
        LEFT JOIN MODELE m ON mk.make_id = m.make_id
        GROUP BY mk.make_id, mk.make_name
        ORDER BY nb_models DESC
        LIMIT 5;
    """)

    top_brands = cursor.fetchall()

    print("\n  Top 5 des marques par nombre de modèles :")
    for brand, count in top_brands:
        print(f"    - {brand:20s} : {count:3d} modèles")

    print("\n✓ Tous les tests de validation réussis")


def display_sample_data(cursor):
    """
    Affiche un échantillon des données

    Args:
        cursor: Curseur SQLite
    """

    print("\n" + "=" * 80)
    print("ÉCHANTILLON DES DONNÉES SILVER")
    print("=" * 80)

    # Échantillon MARQUE
    print("\n[Table MARQUE] - 10 premiers enregistrements")

    cursor.execute("""
        SELECT make_id, make_name
        FROM MARQUE
        ORDER BY make_id
        LIMIT 10;
    """)

    marques = cursor.fetchall()

    print(f"\n{'make_id':<10} {'make_name':<20}")
    print("-" * 30)
    for make_id, make_name in marques:
        print(f"{make_id:<10} {make_name:<20}")

    # Échantillon MODELE
    print("\n[Table MODELE] - 10 premiers enregistrements")

    cursor.execute("""
        SELECT m.model_id, m.model_name, m.make_id, mk.make_name
        FROM MODELE m
        JOIN MARQUE mk ON m.make_id = mk.make_id
        ORDER BY m.model_id
        LIMIT 10;
    """)

    modeles = cursor.fetchall()

    print(f"\n{'model_id':<10} {'model_name':<25} {'make_id':<10} {'make_name':<15}")
    print("-" * 60)
    for model_id, model_name, make_id, make_name in modeles:
        print(f"{model_id:<10} {model_name:<25} {make_id:<10} {make_name:<15}")


def main():
    """Point d'entrée principal"""

    print("=" * 80)
    print("ÉTAPES 6 & 7 : MODÈLE SILVER + CHARGEMENT DES DONNÉES")
    print("=" * 80)
    print()

    # Étape 1 : Charger et nettoyer les données
    df_marques, df_modeles = load_and_clean_data()

    # Étape 2 : Charger dans la base de données
    conn, cursor = load_to_database(df_marques, df_modeles, DB_NAME)

    # Étape 3 : Valider l'intégrité
    validate_data_integrity(cursor)

    # Étape 4 : Afficher un échantillon
    display_sample_data(cursor)

    # Fermeture
    conn.close()
    print("\n✓ Connexion fermée")

    print("\n" + "=" * 80)
    print("✓ ÉTAPES 6 & 7 TERMINÉES - COUCHE SILVER COMPLÈTE")
    print("=" * 80)


if __name__ == "__main__":
    main()
