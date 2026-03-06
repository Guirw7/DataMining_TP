"""
Étape 5 : Création de la base de données SQLite
================================================

Création du schéma relationnel selon le MCD :
- Table MARQUE (make_id PK, make_name)
- Table MODELE (model_id PK, model_name, make_id FK)
- Contraintes d'intégrité référentielle
- Index pour optimisation des requêtes

Base de données : automotive_data.db
"""

import sqlite3
from pathlib import Path


# Configuration
DB_NAME = "automotive_data.db"


def create_database_schema(db_path: str):
    """
    Crée le schéma de la base de données SQLite

    Args:
        db_path: Chemin vers la base de données
    """

    print("=" * 80)
    print("CRÉATION DU SCHÉMA DE LA BASE DE DONNÉES")
    print("=" * 80)

    # Connexion à la base de données (création si n'existe pas)
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    print(f"\n✓ Connexion établie : {db_path}")

    # Activer les clés étrangères (par défaut désactivées dans SQLite)
    cursor.execute("PRAGMA foreign_keys = ON;")
    print("✓ Clés étrangères activées")

    # Drop des tables existantes (pour réinitialiser)
    print("\n[Nettoyage] Suppression des tables existantes...")

    cursor.execute("DROP TABLE IF EXISTS MODELE;")
    cursor.execute("DROP TABLE IF EXISTS MARQUE;")

    print("  ✓ Tables supprimées")

    # Création de la table MARQUE
    print("\n[1/2] Création de la table MARQUE...")

    create_marque_sql = """
    CREATE TABLE MARQUE (
        make_id INTEGER PRIMARY KEY,
        make_name TEXT NOT NULL UNIQUE,
        CONSTRAINT chk_make_id_positive CHECK (make_id > 0),
        CONSTRAINT chk_make_name_not_empty CHECK (LENGTH(make_name) > 0)
    );
    """

    cursor.execute(create_marque_sql)
    print("  ✓ Table MARQUE créée")
    print("    - make_id (INTEGER, PK)")
    print("    - make_name (TEXT, NOT NULL, UNIQUE)")
    print("    - Contrainte : make_id > 0")
    print("    - Contrainte : make_name non vide")

    # Création de la table MODELE
    print("\n[2/2] Création de la table MODELE...")

    create_modele_sql = """
    CREATE TABLE MODELE (
        model_id INTEGER PRIMARY KEY,
        model_name TEXT NOT NULL,
        make_id INTEGER NOT NULL,
        FOREIGN KEY (make_id) REFERENCES MARQUE(make_id)
            ON DELETE CASCADE
            ON UPDATE CASCADE,
        CONSTRAINT chk_model_id_positive CHECK (model_id > 0),
        CONSTRAINT chk_model_name_not_empty CHECK (LENGTH(model_name) > 0),
        CONSTRAINT uq_model_per_make UNIQUE (model_name, make_id)
    );
    """

    cursor.execute(create_modele_sql)
    print("  ✓ Table MODELE créée")
    print("    - model_id (INTEGER, PK)")
    print("    - model_name (TEXT, NOT NULL)")
    print("    - make_id (INTEGER, FK -> MARQUE)")
    print("    - Contrainte : model_id > 0")
    print("    - Contrainte : model_name non vide")
    print("    - Contrainte : UNIQUE (model_name, make_id)")
    print("    - Intégrité référentielle : CASCADE ON DELETE/UPDATE")

    # Création d'index pour optimisation
    print("\n[Index] Création des index...")

    cursor.execute("CREATE INDEX idx_modele_make_id ON MODELE(make_id);")
    cursor.execute("CREATE INDEX idx_modele_name ON MODELE(model_name);")

    print("  ✓ idx_modele_make_id (optimise les jointures)")
    print("  ✓ idx_modele_name (optimise les recherches par nom)")

    # Commit et fermeture
    conn.commit()

    print("\n✓ Schéma créé avec succès")

    # Vérification du schéma
    print("\n" + "=" * 80)
    print("VÉRIFICATION DU SCHÉMA")
    print("=" * 80)

    # Lister les tables
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = cursor.fetchall()

    print("\nTables créées :")
    for table in tables:
        print(f"  - {table[0]}")

    # Afficher le schéma de chaque table
    for table in tables:
        table_name = table[0]
        print(f"\n[{table_name}] Schéma :")

        cursor.execute(f"PRAGMA table_info({table_name});")
        columns = cursor.fetchall()

        for col in columns:
            col_id, name, col_type, notnull, default, pk = col
            pk_str = " (PK)" if pk else ""
            notnull_str = " NOT NULL" if notnull else ""
            print(f"  - {name:15s} {col_type:10s}{pk_str}{notnull_str}")

        # Afficher les clés étrangères
        cursor.execute(f"PRAGMA foreign_key_list({table_name});")
        fks = cursor.fetchall()

        if fks:
            print(f"\n  Clés étrangères :")
            for fk in fks:
                print(f"    - {fk[3]} -> {fk[2]}({fk[4]})")

    conn.close()
    print("\n✓ Connexion fermée")


def main():
    """Point d'entrée principal"""

    print("=" * 80)
    print("ÉTAPE 5 : CRÉATION DE LA BASE DE DONNÉES SQLite")
    print("=" * 80)
    print()

    # Créer le schéma
    create_database_schema(DB_NAME)

    print("\n" + "=" * 80)
    print(f"✓ ÉTAPE 5 TERMINÉE - Base de données '{DB_NAME}' créée")
    print("=" * 80)


if __name__ == "__main__":
    main()
