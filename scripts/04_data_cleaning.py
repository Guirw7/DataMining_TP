"""
Étape 4 : Nettoyage et Normalisation des données
=================================================

Transformations appliquées :
1. Typage : Conversion des IDs en entiers (int)
2. Nettoyage : Suppression des espaces en début/fin (strip)
3. Normalisation : Noms de marques en MAJUSCULES
4. Déduplication : Élimination des modèles en double

Input : Couche Bronze (données brutes JSON)
Output : DataFrames Pandas nettoyés (prêts pour Silver)
"""

import json
import pandas as pd
import os
from pathlib import Path
from typing import Dict, List, Tuple


# Configuration
BRONZE_DIR = "bronze/source=nhtsa/endpoint=getmodels"


def load_bronze_data() -> List[Dict]:
    """
    Charge tous les fichiers JSON de la couche Bronze

    Returns:
        Liste des données Bronze avec métadonnées
    """

    bronze_files = [f for f in os.listdir(BRONZE_DIR)
                    if f.endswith('.json') and not f.startswith('_')]

    print(f"Chargement de {len(bronze_files)} fichiers Bronze...\n")

    all_data = []

    for filename in sorted(bronze_files):
        filepath = os.path.join(BRONZE_DIR, filename)

        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
            all_data.append(data)

        brand = data.get('_metadata', {}).get('brand_name', 'Unknown')
        count = data.get('_metadata', {}).get('records_count', 0)
        print(f"  ✓ {filename:50s} | {brand:20s} | {count:3d} modèles")

    print(f"\nTotal : {len(all_data)} fichiers chargés")

    return all_data


def extract_raw_records(bronze_data_list: List[Dict]) -> List[Dict]:
    """
    Extrait les enregistrements bruts depuis les structures Bronze

    Args:
        bronze_data_list: Liste des données Bronze avec métadonnées

    Returns:
        Liste plate de tous les enregistrements bruts
    """

    all_records = []

    for bronze_data in bronze_data_list:
        raw_response = bronze_data.get('raw_response', {})
        results = raw_response.get('Results', [])
        all_records.extend(results)

    print(f"\n✓ {len(all_records)} enregistrements bruts extraits")

    return all_records


def clean_and_normalize(raw_records: List[Dict]) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """
    Nettoie et normalise les données brutes

    Transformations :
    1. Conversion en DataFrame
    2. Typage des IDs (int)
    3. Suppression des espaces (strip)
    4. Normalisation des noms de marques (MAJUSCULES)
    5. Déduplication

    Args:
        raw_records: Liste des enregistrements bruts

    Returns:
        Tuple (df_marques, df_modeles) nettoyés
    """

    print("\n" + "=" * 80)
    print("NETTOYAGE ET NORMALISATION")
    print("=" * 80)

    # 1. Conversion en DataFrame
    print("\n[1/5] Conversion en DataFrame...")
    df = pd.DataFrame(raw_records)
    print(f"  ✓ Shape initiale : {df.shape}")
    print(f"  ✓ Colonnes : {list(df.columns)}")

    # 2. Typage des IDs (conversion en int)
    print("\n[2/5] Typage des identifiants...")

    # Avant typage
    print(f"  Avant : Make_ID = {df['Make_ID'].dtype}, Model_ID = {df['Model_ID'].dtype}")

    # Conversion sécurisée (gérer les éventuelles valeurs nulles)
    df['Make_ID'] = pd.to_numeric(df['Make_ID'], errors='coerce').astype('Int64')
    df['Model_ID'] = pd.to_numeric(df['Model_ID'], errors='coerce').astype('Int64')

    # Après typage
    print(f"  Après : Make_ID = {df['Make_ID'].dtype}, Model_ID = {df['Model_ID'].dtype}")

    # Vérifier les valeurs nulles après conversion
    null_make = df['Make_ID'].isna().sum()
    null_model = df['Model_ID'].isna().sum()

    if null_make > 0 or null_model > 0:
        print(f"  ⚠ Valeurs nulles détectées : Make_ID={null_make}, Model_ID={null_model}")
        # Supprimer les lignes avec IDs invalides
        df = df.dropna(subset=['Make_ID', 'Model_ID'])
        print(f"  ✓ Lignes supprimées : {null_make + null_model}")

    print(f"  ✓ Shape après typage : {df.shape}")

    # 3. Suppression des espaces (strip)
    print("\n[3/5] Suppression des espaces en début/fin...")

    # Compter les espaces avant nettoyage
    spaces_make = df['Make_Name'].str.strip().ne(df['Make_Name']).sum()
    spaces_model = df['Model_Name'].str.strip().ne(df['Model_Name']).sum()

    df['Make_Name'] = df['Make_Name'].str.strip()
    df['Model_Name'] = df['Model_Name'].str.strip()

    print(f"  ✓ Make_Name : {spaces_make} valeurs nettoyées")
    print(f"  ✓ Model_Name : {spaces_model} valeurs nettoyées")

    # 4. Normalisation des noms de marques en MAJUSCULES
    print("\n[4/5] Normalisation des noms de marques (MAJUSCULES)...")

    # Exemples avant normalisation
    print(f"  Avant : {df['Make_Name'].unique()[:5].tolist()}")

    df['Make_Name'] = df['Make_Name'].str.upper()

    # Exemples après normalisation
    print(f"  Après : {df['Make_Name'].unique()[:5].tolist()}")

    # 5. Déduplication
    print("\n[5/5] Déduplication des modèles...")

    print(f"  Shape avant déduplication : {df.shape}")

    # Compter les doublons
    duplicates_all = df.duplicated().sum()
    duplicates_model = df.duplicated(subset=['Model_ID']).sum()
    duplicates_name_make = df.duplicated(subset=['Model_Name', 'Make_ID']).sum()

    print(f"  ✓ Doublons complets : {duplicates_all}")
    print(f"  ✓ Doublons Model_ID : {duplicates_model}")
    print(f"  ✓ Doublons (Model_Name, Make_ID) : {duplicates_name_make}")

    # Stratégie de déduplication : garder la première occurrence par Model_ID
    df_clean = df.drop_duplicates(subset=['Model_ID'], keep='first')

    print(f"  ✓ Shape après déduplication : {df_clean.shape}")
    print(f"  ✓ {df.shape[0] - df_clean.shape[0]} doublons supprimés")

    # Création des tables MARQUE et MODELE
    print("\n" + "=" * 80)
    print("CRÉATION DES TABLES NORMALISÉES")
    print("=" * 80)

    # Table MARQUE (dédupliquée)
    print("\n[Table MARQUE]")
    df_marques = df_clean[['Make_ID', 'Make_Name']].drop_duplicates(subset=['Make_ID'])
    df_marques = df_marques.sort_values('Make_ID').reset_index(drop=True)

    # Renommer les colonnes selon le schéma SQL
    df_marques.columns = ['make_id', 'make_name']

    print(f"  ✓ {len(df_marques)} marques uniques")
    print(f"  ✓ Colonnes : {list(df_marques.columns)}")

    # Table MODELE
    print("\n[Table MODELE]")
    df_modeles = df_clean[['Model_ID', 'Model_Name', 'Make_ID']].copy()
    df_modeles = df_modeles.sort_values('Model_ID').reset_index(drop=True)

    # Renommer les colonnes selon le schéma SQL
    df_modeles.columns = ['model_id', 'model_name', 'make_id']

    print(f"  ✓ {len(df_modeles)} modèles uniques")
    print(f"  ✓ Colonnes : {list(df_modeles.columns)}")

    # Statistiques finales
    print("\n" + "=" * 80)
    print("STATISTIQUES DES DONNÉES NETTOYÉES")
    print("=" * 80)

    print("\n[MARQUES]")
    print(df_marques.head(10).to_string(index=False))

    print("\n[MODÈLES - Aperçu]")
    print(df_modeles.head(10).to_string(index=False))

    print(f"\n[STATISTIQUES PAR MARQUE]")
    models_per_brand = df_modeles.groupby('make_id').size().reset_index(name='count')
    models_per_brand = models_per_brand.merge(df_marques, on='make_id')
    models_per_brand = models_per_brand.sort_values('count', ascending=False)

    print(models_per_brand.to_string(index=False))

    return df_marques, df_modeles


def save_cleaned_data(df_marques: pd.DataFrame, df_modeles: pd.DataFrame):
    """
    Sauvegarde les données nettoyées en CSV (pour inspection)

    Args:
        df_marques: DataFrame des marques nettoyé
        df_modeles: DataFrame des modèles nettoyé
    """

    print("\n" + "=" * 80)
    print("SAUVEGARDE DES DONNÉES NETTOYÉES")
    print("=" * 80)

    # Créer le dossier silver temporaire pour les CSV
    Path("silver/cleaned").mkdir(parents=True, exist_ok=True)

    # Sauvegarder les DataFrames
    marques_path = "silver/cleaned/marques_cleaned.csv"
    modeles_path = "silver/cleaned/modeles_cleaned.csv"

    df_marques.to_csv(marques_path, index=False, encoding='utf-8')
    df_modeles.to_csv(modeles_path, index=False, encoding='utf-8')

    print(f"\n✓ Marques nettoyées : {marques_path}")
    print(f"✓ Modèles nettoyés : {modeles_path}")


def main():
    """Point d'entrée principal"""

    print("=" * 80)
    print("ÉTAPE 4 : NETTOYAGE ET NORMALISATION DES DONNÉES")
    print("=" * 80)
    print()

    # 1. Charger les données Bronze
    bronze_data_list = load_bronze_data()

    # 2. Extraire les enregistrements bruts
    raw_records = extract_raw_records(bronze_data_list)

    # 3. Nettoyer et normaliser
    df_marques, df_modeles = clean_and_normalize(raw_records)

    # 4. Sauvegarder pour inspection
    save_cleaned_data(df_marques, df_modeles)

    print("\n" + "=" * 80)
    print("✓ ÉTAPE 4 TERMINÉE - DONNÉES NETTOYÉES ET NORMALISÉES")
    print("=" * 80)

    return df_marques, df_modeles


if __name__ == "__main__":
    df_marques, df_modeles = main()
