"""
Étape 1 : Analyse de la documentation API NHTSA vPIC
=======================================================

Endpoint testé : GetModelsForMakeId
URL Base : https://vpic.nhtsa.dot.gov/api/

Objectif :
- Comprendre la structure de l'endpoint GetModelsForMakeId
- Tester avec une marque exemple (Ferrari)
- Récupérer les MakeIds pour les 15 marques de prestige
"""

import requests
import json
from typing import Dict, List

# Configuration API
BASE_URL = "https://vpic.nhtsa.dot.gov/api"

# Marques de prestige à analyser
LUXURY_BRANDS = [
    "Ferrari", "Lamborghini", "Porsche", "Bugatti", "Koenigsegg",
    "Pagani", "Aston Martin", "McLaren", "Rolls-Royce", "Bentley",
    "Maserati", "Lotus", "BMW", "Audi", "Mercedes-Benz"
]


def test_api_endpoint():
    """Teste l'endpoint GetModelsForMakeId avec Ferrari (MakeId=440)"""

    print("=" * 80)
    print("TEST 1 : Endpoint GetModelsForMakeId avec Ferrari")
    print("=" * 80)

    # Exemple avec Ferrari (MakeId connu : 440)
    make_id = 440
    url = f"{BASE_URL}/vehicles/GetModelsForMakeId/{make_id}?format=json"

    print(f"\nURL : {url}")

    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()

        data = response.json()

        print(f"\nStatut : {response.status_code}")
        print(f"Nombre de modèles : {data.get('Count', 0)}")

        # Afficher la structure du premier résultat
        if data.get('Results') and len(data['Results']) > 0:
            print("\nStructure d'un modèle (premier résultat) :")
            print(json.dumps(data['Results'][0], indent=2))

            print("\nChamps disponibles :")
            for key in data['Results'][0].keys():
                print(f"  - {key}")

        return data

    except requests.exceptions.RequestException as e:
        print(f"Erreur lors de la requête : {e}")
        return None


def get_all_makes() -> List[Dict]:
    """Récupère toutes les marques depuis l'API pour trouver les MakeIds"""

    print("\n" + "=" * 80)
    print("TEST 2 : Récupération de toutes les marques pour obtenir les MakeIds")
    print("=" * 80)

    url = f"{BASE_URL}/vehicles/GetAllMakes?format=json"

    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()

        data = response.json()

        print(f"\nNombre total de marques : {data.get('Count', 0)}")

        return data.get('Results', [])

    except requests.exceptions.RequestException as e:
        print(f"Erreur lors de la requête : {e}")
        return []


def find_luxury_brand_ids(all_makes: List[Dict]) -> Dict[str, int]:
    """Trouve les MakeIds pour les marques de prestige"""

    print("\n" + "=" * 80)
    print("TEST 3 : Mapping des marques de prestige avec leurs MakeIds")
    print("=" * 80)

    brand_mapping = {}

    # Créer un dictionnaire pour recherche rapide (insensible à la casse)
    makes_dict = {make['Make_Name'].upper(): make['Make_ID']
                  for make in all_makes if make.get('Make_Name')}

    print("\nRecherche des MakeIds :\n")

    for brand in LUXURY_BRANDS:
        brand_upper = brand.upper()

        # Recherche exacte
        if brand_upper in makes_dict:
            make_id = makes_dict[brand_upper]
            brand_mapping[brand] = make_id
            print(f"✓ {brand:20s} -> MakeId: {make_id}")
        else:
            # Recherche partielle
            found = False
            for make_name, make_id in makes_dict.items():
                if brand_upper in make_name or make_name in brand_upper:
                    brand_mapping[brand] = make_id
                    print(f"≈ {brand:20s} -> MakeId: {make_id} (trouvé via '{make_name}')")
                    found = True
                    break

            if not found:
                print(f"✗ {brand:20s} -> NON TROUVÉ")

    print(f"\nTotal trouvé : {len(brand_mapping)}/{len(LUXURY_BRANDS)}")

    return brand_mapping


def save_brand_mapping(brand_mapping: Dict[str, int], filename: str = "brand_makeids.json"):
    """Sauvegarde le mapping marque -> MakeId"""

    filepath = f"docs/{filename}"

    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(brand_mapping, f, indent=2, ensure_ascii=False)

    print(f"\n✓ Mapping sauvegardé dans : {filepath}")


def main():
    """Point d'entrée principal"""

    print("\n" + "=" * 80)
    print("ÉTAPE 1 : ANALYSE DE LA DOCUMENTATION API NHTSA vPIC")
    print("=" * 80)

    # Test 1 : Tester l'endpoint avec Ferrari
    test_api_endpoint()

    # Test 2 : Récupérer toutes les marques
    all_makes = get_all_makes()

    # Test 3 : Trouver les MakeIds des marques de prestige
    if all_makes:
        brand_mapping = find_luxury_brand_ids(all_makes)

        # Sauvegarder le mapping
        if brand_mapping:
            save_brand_mapping(brand_mapping)

    print("\n" + "=" * 80)
    print("✓ ÉTAPE 1 TERMINÉE")
    print("=" * 80)


if __name__ == "__main__":
    main()
