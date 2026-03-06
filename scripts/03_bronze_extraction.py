"""
Étape 3 : Couche Bronze - Extraction des données brutes
========================================================

Principe : "Le brut est sacré"
- Extraction des données JSON telles quelles depuis l'API
- Stockage immuable sans transformation
- Arborescence : bronze/source=nhtsa/endpoint=getmodels/
- Un fichier JSON par marque
- Métadonnées d'extraction (timestamp, statut, count)

Architecture Médaillon - Bronze Layer
"""

import requests
import json
import os
from datetime import datetime
from typing import Dict, List, Tuple
from pathlib import Path


# Configuration
BASE_URL = "https://vpic.nhtsa.dot.gov/api"
BRONZE_DIR = "bronze/source=nhtsa/endpoint=getmodels"


def load_brand_mapping(filepath: str = "docs/brand_makeids.json") -> Dict[str, int]:
    """Charge le mapping marque -> MakeId"""

    with open(filepath, 'r', encoding='utf-8') as f:
        return json.load(f)


def extract_models_for_make(make_id: int, brand_name: str) -> Tuple[Dict, bool]:
    """
    Extrait les modèles pour une marque depuis l'API NHTSA

    Args:
        make_id: Identifiant de la marque
        brand_name: Nom de la marque (pour logging)

    Returns:
        Tuple (données_brutes, succès)
    """

    url = f"{BASE_URL}/vehicles/GetModelsForMakeId/{make_id}?format=json"

    print(f"  ↓ Extraction depuis : {url}")

    try:
        response = requests.get(url, timeout=15)
        response.raise_for_status()

        data = response.json()

        # Ajouter des métadonnées d'extraction (sans modifier les Results)
        extraction_metadata = {
            "extraction_timestamp": datetime.utcnow().isoformat() + "Z",
            "source_api": "NHTSA vPIC",
            "endpoint": "GetModelsForMakeId",
            "make_id": make_id,
            "brand_name": brand_name,
            "http_status": response.status_code,
            "records_count": data.get('Count', 0)
        }

        # Structure finale : métadonnées + données brutes
        bronze_data = {
            "_metadata": extraction_metadata,
            "raw_response": data  # Données API non transformées
        }

        print(f"  ✓ {data.get('Count', 0)} modèles extraits")

        return bronze_data, True

    except requests.exceptions.RequestException as e:
        print(f"  ✗ Erreur : {e}")

        error_data = {
            "_metadata": {
                "extraction_timestamp": datetime.utcnow().isoformat() + "Z",
                "source_api": "NHTSA vPIC",
                "endpoint": "GetModelsForMakeId",
                "make_id": make_id,
                "brand_name": brand_name,
                "http_status": "ERROR",
                "error_message": str(e)
            },
            "raw_response": None
        }

        return error_data, False


def save_to_bronze(data: Dict, brand_name: str, make_id: int) -> str:
    """
    Sauvegarde les données brutes dans la couche Bronze

    Args:
        data: Données brutes avec métadonnées
        brand_name: Nom de la marque
        make_id: ID de la marque

    Returns:
        Chemin du fichier sauvegardé
    """

    # Créer le répertoire si nécessaire
    Path(BRONZE_DIR).mkdir(parents=True, exist_ok=True)

    # Nom de fichier : brand_makeid_timestamp.json
    timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    filename = f"{brand_name.replace(' ', '_').replace('-', '_')}_{make_id}_{timestamp}.json"
    filepath = os.path.join(BRONZE_DIR, filename)

    # Sauvegarde en JSON (avec indentation pour lisibilité)
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    print(f"  ✓ Sauvegardé : {filepath}")

    return filepath


def create_bronze_manifest(results: List[Dict]) -> str:
    """
    Crée un manifeste récapitulatif de l'extraction Bronze

    Args:
        results: Liste des résultats d'extraction

    Returns:
        Chemin du fichier manifest
    """

    manifest = {
        "extraction_date": datetime.utcnow().isoformat() + "Z",
        "layer": "bronze",
        "source": "nhtsa_vpic",
        "endpoint": "GetModelsForMakeId",
        "total_brands": len(results),
        "successful_extractions": sum(1 for r in results if r['success']),
        "failed_extractions": sum(1 for r in results if not r['success']),
        "total_models_extracted": sum(r.get('count', 0) for r in results),
        "extractions": results
    }

    manifest_path = os.path.join(BRONZE_DIR, "_manifest.json")

    with open(manifest_path, 'w', encoding='utf-8') as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)

    print(f"\n✓ Manifeste créé : {manifest_path}")

    return manifest_path


def main():
    """Point d'entrée principal"""

    print("=" * 80)
    print("ÉTAPE 3 : COUCHE BRONZE - EXTRACTION DES DONNÉES BRUTES")
    print("=" * 80)
    print("\nPrincipe : 'Le brut est sacré'")
    print("Stockage immuable des données JSON sans transformation\n")

    # Charger le mapping des marques
    print("Chargement du mapping marques -> MakeIds...")
    brand_mapping = load_brand_mapping()
    print(f"✓ {len(brand_mapping)} marques chargées\n")

    # Extraction pour chaque marque
    print("Extraction des modèles pour chaque marque :\n")

    results = []

    for brand_name, make_id in sorted(brand_mapping.items()):
        print(f"[{len(results) + 1}/{len(brand_mapping)}] {brand_name} (MakeId: {make_id})")

        # Extraire les données
        bronze_data, success = extract_models_for_make(make_id, brand_name)

        # Sauvegarder dans Bronze
        filepath = save_to_bronze(bronze_data, brand_name, make_id)

        # Enregistrer le résultat
        results.append({
            "brand_name": brand_name,
            "make_id": make_id,
            "success": success,
            "count": bronze_data.get("_metadata", {}).get("records_count", 0),
            "filepath": filepath,
            "timestamp": bronze_data.get("_metadata", {}).get("extraction_timestamp")
        })

        print()  # Ligne vide entre les marques

    # Créer le manifeste
    create_bronze_manifest(results)

    # Résumé
    print("\n" + "=" * 80)
    print("RÉSUMÉ DE L'EXTRACTION BRONZE")
    print("=" * 80)

    total_brands = len(results)
    successful = sum(1 for r in results if r['success'])
    failed = sum(1 for r in results if not r['success'])
    total_models = sum(r.get('count', 0) for r in results)

    print(f"\nMarques traitées    : {total_brands}")
    print(f"Extractions réussies : {successful}")
    print(f"Extractions échouées : {failed}")
    print(f"Total modèles extraits : {total_models}")

    print(f"\nDonnées Bronze stockées dans : {BRONZE_DIR}/")

    # Liste des fichiers créés
    print("\nFichiers créés :")
    for result in results:
        status = "✓" if result['success'] else "✗"
        print(f"  {status} {result['filepath']} ({result['count']} modèles)")

    print("\n" + "=" * 80)
    print("✓ ÉTAPE 3 TERMINÉE - COUCHE BRONZE COMPLÈTE")
    print("=" * 80)


if __name__ == "__main__":
    main()
