"""
Étapes 8 & 9 : Besoins métiers (Gold) + Création de la couche Gold
===================================================================

Étape 8 : Définition du KPI métier
- KPI : Volume de modèles par marque
- Indicateur : Nombre de modèles pour chaque marque
- Objectif : Analyser la diversité de l'offre des marques de prestige

Étape 9 : Création de la couche Gold
- Vue SQL agrégée : V_MODELS_PER_BRAND
- Table matérialisée (optionnel) : GOLD_MODELS_COUNT
- Export CSV pour analyses externes

Architecture Médaillon - Gold Layer
"""

import sqlite3
import pandas as pd
from datetime import datetime


# Configuration
DB_NAME = "automotive_data.db"
GOLD_CSV_PATH = "gold/kpi_models_per_brand.csv"


def create_gold_view(cursor):
    """
    Crée une vue SQL pour le KPI : nombre de modèles par marque

    Args:
        cursor: Curseur SQLite
    """

    print("=" * 80)
    print("CRÉATION DE LA VUE GOLD")
    print("=" * 80)

    print("\n[KPI Métier] Volume de modèles par marque")
    print("  Indicateur : COUNT(model_id) GROUP BY make_id")
    print("  Objectif : Analyser la diversité de l'offre")

    # Supprimer la vue si elle existe
    cursor.execute("DROP VIEW IF EXISTS V_MODELS_PER_BRAND;")

    # Créer la vue Gold
    create_view_sql = """
    CREATE VIEW V_MODELS_PER_BRAND AS
    SELECT
        mk.make_id,
        mk.make_name AS brand_name,
        COUNT(m.model_id) AS models_count,
        ROUND(COUNT(m.model_id) * 100.0 / (SELECT COUNT(*) FROM MODELE), 2) AS percentage,
        CASE
            WHEN COUNT(m.model_id) >= 100 THEN 'Très Large'
            WHEN COUNT(m.model_id) >= 50 THEN 'Large'
            WHEN COUNT(m.model_id) >= 20 THEN 'Moyen'
            WHEN COUNT(m.model_id) >= 10 THEN 'Petit'
            ELSE 'Très Petit'
        END AS portfolio_size
    FROM MARQUE mk
    LEFT JOIN MODELE m ON mk.make_id = m.make_id
    GROUP BY mk.make_id, mk.make_name
    ORDER BY models_count DESC;
    """

    cursor.execute(create_view_sql)

    print("\n✓ Vue V_MODELS_PER_BRAND créée avec succès")
    print("\nColonnes de la vue :")
    print("  - make_id : Identifiant de la marque")
    print("  - brand_name : Nom de la marque")
    print("  - models_count : Nombre de modèles")
    print("  - percentage : Pourcentage du total")
    print("  - portfolio_size : Catégorie de portefeuille")


def create_gold_table(cursor):
    """
    Crée une table matérialisée Gold (snapshot)

    Args:
        cursor: Curseur SQLite
    """

    print("\n" + "=" * 80)
    print("CRÉATION DE LA TABLE GOLD (Matérialisée)")
    print("=" * 80)

    # Supprimer la table si elle existe
    cursor.execute("DROP TABLE IF EXISTS GOLD_MODELS_COUNT;")

    # Créer la table Gold avec timestamp
    create_table_sql = """
    CREATE TABLE GOLD_MODELS_COUNT AS
    SELECT
        CURRENT_TIMESTAMP AS snapshot_timestamp,
        mk.make_id,
        mk.make_name AS brand_name,
        COUNT(m.model_id) AS models_count,
        ROUND(COUNT(m.model_id) * 100.0 / (SELECT COUNT(*) FROM MODELE), 2) AS percentage
    FROM MARQUE mk
    LEFT JOIN MODELE m ON mk.make_id = m.make_id
    GROUP BY mk.make_id, mk.make_name;
    """

    cursor.execute(create_table_sql)

    print("\n✓ Table GOLD_MODELS_COUNT créée")
    print("  Type : Table matérialisée (snapshot)")
    print("  Usage : Analyses historiques, comparaisons temporelles")

    # Compter les enregistrements
    cursor.execute("SELECT COUNT(*) FROM GOLD_MODELS_COUNT;")
    count = cursor.fetchone()[0]

    print(f"  ✓ {count} enregistrements créés")


def query_gold_data(cursor):
    """
    Interroge la couche Gold et affiche les résultats

    Args:
        cursor: Curseur SQLite

    Returns:
        DataFrame avec les résultats Gold
    """

    print("\n" + "=" * 80)
    print("RÉSULTATS DE LA COUCHE GOLD")
    print("=" * 80)

    # Requête sur la vue Gold
    query = """
    SELECT
        make_id,
        brand_name,
        models_count,
        percentage,
        portfolio_size
    FROM V_MODELS_PER_BRAND
    ORDER BY models_count DESC;
    """

    df_gold = pd.read_sql_query(query, cursor.connection)

    print("\n[Vue V_MODELS_PER_BRAND] - KPI par marque\n")
    print(df_gold.to_string(index=False))

    # Statistiques globales
    print("\n" + "=" * 80)
    print("STATISTIQUES GLOBALES")
    print("=" * 80)

    total_models = df_gold['models_count'].sum()
    avg_models = df_gold['models_count'].mean()
    median_models = df_gold['models_count'].median()
    std_models = df_gold['models_count'].std()

    print(f"\nTotal de modèles    : {total_models}")
    print(f"Moyenne par marque  : {avg_models:.2f}")
    print(f"Médiane par marque  : {median_models:.2f}")
    print(f"Écart-type          : {std_models:.2f}")

    # Distribution par taille de portefeuille
    print("\n[Distribution par taille de portefeuille]")
    portfolio_dist = df_gold.groupby('portfolio_size').size().reset_index(name='count')
    portfolio_dist = portfolio_dist.sort_values('count', ascending=False)

    for _, row in portfolio_dist.iterrows():
        size = row['portfolio_size']
        count = row['count']
        print(f"  {size:15s} : {count} marque(s)")

    # Top 3 et Bottom 3
    print("\n[Top 3 des marques]")
    for _, row in df_gold.head(3).iterrows():
        print(f"  {row['brand_name']:20s} : {row['models_count']:3d} modèles ({row['percentage']:5.2f}%)")

    print("\n[Bottom 3 des marques]")
    for _, row in df_gold.tail(3).iterrows():
        print(f"  {row['brand_name']:20s} : {row['models_count']:3d} modèles ({row['percentage']:5.2f}%)")

    return df_gold


def export_gold_data(df_gold: pd.DataFrame):
    """
    Exporte les données Gold en CSV

    Args:
        df_gold: DataFrame Gold
    """

    print("\n" + "=" * 80)
    print("EXPORT DES DONNÉES GOLD")
    print("=" * 80)

    # Créer le dossier gold si nécessaire
    import os
    from pathlib import Path

    Path("gold").mkdir(parents=True, exist_ok=True)

    # Ajouter un timestamp à l'export
    df_export = df_gold.copy()
    df_export.insert(0, 'export_timestamp', datetime.utcnow().isoformat() + 'Z')

    # Sauvegarder en CSV
    df_export.to_csv(GOLD_CSV_PATH, index=False, encoding='utf-8')

    print(f"\n✓ Données Gold exportées : {GOLD_CSV_PATH}")
    print(f"  Format : CSV (UTF-8)")
    print(f"  Enregistrements : {len(df_export)}")


def main():
    """Point d'entrée principal"""

    print("=" * 80)
    print("ÉTAPES 8 & 9 : BESOINS MÉTIERS + COUCHE GOLD")
    print("=" * 80)
    print()

    # Connexion à la base de données
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    print(f"✓ Connexion établie : {DB_NAME}\n")

    # Étape 1 : Créer la vue Gold
    create_gold_view(cursor)

    # Étape 2 : Créer la table Gold matérialisée
    create_gold_table(cursor)

    # Commit
    conn.commit()
    print("\n✓ Modifications committées")

    # Étape 3 : Interroger et afficher les résultats
    df_gold = query_gold_data(cursor)

    # Étape 4 : Exporter en CSV
    export_gold_data(df_gold)

    # Fermeture
    conn.close()
    print("\n✓ Connexion fermée")

    print("\n" + "=" * 80)
    print("✓ ÉTAPES 8 & 9 TERMINÉES - COUCHE GOLD COMPLÈTE")
    print("=" * 80)

    return df_gold


if __name__ == "__main__":
    df_gold = main()
