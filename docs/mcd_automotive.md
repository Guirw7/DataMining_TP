# Modèle Conceptuel de Données (MCD) - Données Automobiles de Prestige

## Description du Modèle

Le modèle relationnel représente la relation entre les **MARQUES** automobiles et leurs **MODÈLES** :

- Une **MARQUE** peut avoir plusieurs **MODÈLES** (relation 1,N)
- Un **MODÈLE** appartient à une et une seule **MARQUE** (relation 1,1)

## Code Mocodo

```
MARQUE: make_id, make_name
POSSEDE, 1N MARQUE, 11 MODELE
MODELE: model_id, model_name, #make_id
```

## Explication des Entités

### Entité MARQUE
- **make_id** (INT, PK) : Identifiant unique de la marque
- **make_name** (VARCHAR, NOT NULL) : Nom de la marque (MAJUSCULES)

### Relation POSSEDE
- **Cardinalité** : 1,N (une marque possède plusieurs modèles)
- **Type** : Relation hiérarchique

### Entité MODELE
- **model_id** (INT, PK) : Identifiant unique du modèle
- **model_name** (VARCHAR, NOT NULL) : Nom du modèle
- **make_id** (INT, FK) : Clé étrangère vers MARQUE (NOT NULL)

## Schéma Relationnel Normalisé (3NF)

```
MARQUE(make_id INT PK, make_name VARCHAR NOT NULL UNIQUE)

MODELE(model_id INT PK,
       model_name VARCHAR NOT NULL,
       make_id INT NOT NULL,
       FOREIGN KEY (make_id) REFERENCES MARQUE(make_id),
       UNIQUE(model_name, make_id))
```

## Contraintes d'Intégrité

1. **Intégrité de domaine** :
   - make_id et model_id : entiers positifs
   - make_name et model_name : chaînes non vides

2. **Intégrité de clé** :
   - make_id (PK) dans MARQUE
   - model_id (PK) dans MODELE

3. **Intégrité référentielle** :
   - make_id (FK) dans MODELE référence MARQUE(make_id)
   - CASCADE on DELETE pour maintenir la cohérence

4. **Intégrité métier** :
   - make_name en MAJUSCULES
   - Pas de doublons de modèles pour une même marque
   - Dédoublonnage basé sur (model_name, make_id)

## Diagramme ASCII

```
+------------------+          +------------------+
|     MARQUE       |          |     MODELE       |
+------------------+          +------------------+
| make_id (PK)     |1--------N| model_id (PK)    |
| make_name        |          | model_name       |
+------------------+          | make_id (FK)     |
                              +------------------+
```

## Source de Données

- **API** : NHTSA vPIC
- **Endpoint** : GetModelsForMakeId/{MakeId}
- **Format** : JSON
- **Mapping** :
  - Make_ID → make_id
  - Make_Name → make_name (normalisé en MAJUSCULES)
  - Model_ID → model_id
  - Model_Name → model_name (nettoyé, trimé)
