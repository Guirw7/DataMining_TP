# Pipeline Data Engineering - Architecture Médaillon

## 📋 Description du Projet

Implémentation complète d'un pipeline Data Engineering suivant l'**Architecture Médaillon** (Bronze/Silver/Gold) pour l'analyse des marques automobiles de prestige via l'API NHTSA vPIC.

**Cours** : Data Mining - Nicolas Jaume
**Thématique** : Automobile de prestige et luxe
**Méthodologie** : Architecture Médaillon (Medallion Architecture)

---

## 🎯 Objectifs

Ce projet implémente les **10 étapes** définies dans le cours (page 54) :

1. ✅ **Analyse de la documentation API** - Endpoint GetModelsForMakeId
2. ✅ **Modélisation MCD** - Relation MARQUE (1,N) ↔ (1,1) MODELE
3. ✅ **Couche Bronze** - Extraction des données brutes JSON
4. ✅ **Nettoyage/Normalisation** - Typage, normalisation, déduplication
5. ✅ **Création de la base de données** - SQLite avec schéma relationnel
6. ✅ **Modèle Silver** - Schéma relationnel normalisé (3NF)
7. ✅ **Couche Silver** - Chargement et validation d'intégrité
8. ✅ **Besoins métiers (Gold)** - KPI : Volume de modèles par marque
9. ✅ **Couche Gold** - Vue SQL agrégée et table matérialisée
10. ✅ **Data Visualisation** - Graphiques Matplotlib/Seaborn

---

## 🏗️ Architecture du Projet

```
TP1.1/
├── README.md                          # Documentation principale
├── run_pipeline.py                    # Script orchestrateur du pipeline
├── automotive_data.db                 # Base de données SQLite (Silver/Gold)
│
├── bronze/                            # 🟤 COUCHE BRONZE (Données brutes)
│   └── source=nhtsa/
│       └── endpoint=getmodels/
│           ├── Aston_Martin_440_*.json
│           ├── Ferrari_603_*.json
│           ├── ... (15 fichiers JSON)
│           └── _manifest.json         # Manifeste d'extraction
│
├── silver/                            # ⚪ COUCHE SILVER (Données nettoyées)
│   └── cleaned/
│       ├── marques_cleaned.csv
│       └── modeles_cleaned.csv
│
├── gold/                              # 🟡 COUCHE GOLD (Données agrégées)
│   ├── kpi_models_per_brand.csv      # KPI exporté
│   └── visualizations/
│       ├── 01_models_per_brand_barplot.png
│       ├── 02_market_share_piechart.png
│       ├── 03_portfolio_size_barplot.png
│       └── 04_dashboard_summary.png
│
├── docs/                              # 📚 DOCUMENTATION
│   ├── mcd_automotive.md              # Modèle Conceptuel de Données (Mocodo)
│   └── brand_makeids.json             # Mapping marques → MakeIds
│
├── scripts/                           # 📜 SCRIPTS PYTHON
│   ├── 01_api_exploration.py          # Étape 1 : Analyse API
│   ├── 03_bronze_extraction.py        # Étape 3 : Extraction Bronze
│   ├── 04_data_cleaning.py            # Étape 4 : Nettoyage
│   ├── 05_create_database.py          # Étape 5 : Création DB
│   ├── 07_load_silver.py              # Étape 7 : Chargement Silver
│   ├── 09_gold_layer.py               # Étape 9 : Couche Gold
│   └── 10_data_visualization.py       # Étape 10 : Visualisation
│
└── venv/                              # Environnement virtuel Python
```

---

## 📊 Source de Données

**API** : NHTSA vPIC (Vehicle Product Information Catalog)
**URL** : https://vpic.nhtsa.dot.gov/api/
**Endpoint** : `GetModelsForMakeId/{MakeId}?format=json`
**Authentification** : Aucune (API publique)

### Marques analysées (15)

Ferrari • Lamborghini • Porsche • Bugatti • Koenigsegg • Pagani • Aston Martin • McLaren • Rolls-Royce • Bentley • Maserati • Lotus • BMW • Audi • Mercedes-Benz

---

## 🗄️ Modèle de Données

### MCD (Modèle Conceptuel de Données)

```
MARQUE: make_id, make_name
POSSEDE, 1N MARQUE, 11 MODELE
MODELE: model_id, model_name, #make_id
```

### Schéma Relationnel (3NF)

```sql
MARQUE(
    make_id INTEGER PRIMARY KEY,
    make_name TEXT NOT NULL UNIQUE
)

MODELE(
    model_id INTEGER PRIMARY KEY,
    model_name TEXT NOT NULL,
    make_id INTEGER NOT NULL,
    FOREIGN KEY (make_id) REFERENCES MARQUE(make_id) ON DELETE CASCADE,
    UNIQUE(model_name, make_id)
)
```

**Contraintes d'intégrité** :
- Clés primaires (PK) sur `make_id` et `model_id`
- Clé étrangère (FK) : `MODELE.make_id` → `MARQUE.make_id`
- Contraintes CHECK : IDs > 0, noms non vides
- Contrainte UNIQUE : (model_name, make_id)
- Intégrité référentielle : CASCADE ON DELETE/UPDATE

---

## 🚀 Installation et Exécution

### Prérequis

- Python 3.8+
- pip (gestionnaire de paquets Python)

### Installation

```bash
# 1. Créer l'environnement virtuel
python3 -m venv venv

# 2. Activer l'environnement virtuel
source venv/bin/activate  # macOS/Linux
# ou
venv\Scripts\activate  # Windows

# 3. Installer les dépendances
pip install requests pandas matplotlib seaborn
```

### Exécution du Pipeline Complet

```bash
# Activer l'environnement virtuel
source venv/bin/activate

# Exécuter le pipeline complet (10 étapes)
python run_pipeline.py
```

### Exécution Étape par Étape

```bash
# Étape 1 : Analyse API
python scripts/01_api_exploration.py

# Étape 3 : Extraction Bronze
python scripts/03_bronze_extraction.py

# Étape 4 : Nettoyage
python scripts/04_data_cleaning.py

# Étape 5 : Création DB
python scripts/05_create_database.py

# Étape 7 : Chargement Silver
python scripts/07_load_silver.py

# Étape 9 : Couche Gold
python scripts/09_gold_layer.py

# Étape 10 : Visualisation
python scripts/10_data_visualization.py
```

---

## 📈 Résultats

### Statistiques Globales

- **15 marques** de prestige analysées
- **569 modèles** au total extraits
- **0 doublons** après nettoyage
- **100%** d'intégrité référentielle validée

### KPI Métier : Volume de Modèles par Marque

| Marque | Modèles | Pourcentage | Catégorie |
|--------|---------|-------------|-----------|
| BMW | 258 | 45.34% | Très Large |
| Mercedes-Benz | 60 | 10.54% | Large |
| Ferrari | 60 | 10.54% | Large |
| Audi | 55 | 9.67% | Large |
| Lotus | 19 | 3.34% | Petit |
| McLaren | 19 | 3.34% | Petit |
| Aston Martin | 18 | 3.16% | Petit |
| ... | ... | ... | ... |
| Pagani | 2 | 0.35% | Très Petit |

### Insights Clés

1. **BMW domine largement** avec 258 modèles (45% du total)
2. **Grande disparité** entre marques (écart-type : 63.93)
3. **Médiane** : 15 modèles par marque
4. **8 marques** ont un petit portefeuille (<20 modèles)
5. **3 marques ultra-exclusives** : Pagani (2), Bugatti (6), Koenigsegg (6)

---

## 📂 Fichiers Générés

### Couche Bronze
- `bronze/source=nhtsa/endpoint=getmodels/*.json` - 15 fichiers JSON bruts
- `bronze/source=nhtsa/endpoint=getmodels/_manifest.json` - Manifeste d'extraction

### Couche Silver
- `automotive_data.db` - Base de données SQLite
  - Table `MARQUE` (15 enregistrements)
  - Table `MODELE` (569 enregistrements)

### Couche Gold
- `gold/kpi_models_per_brand.csv` - KPI exporté en CSV
- Vue SQL : `V_MODELS_PER_BRAND`
- Table matérialisée : `GOLD_MODELS_COUNT`

### Visualisations
- `01_models_per_brand_barplot.png` - Barplot horizontal
- `02_market_share_piechart.png` - Pie chart des parts
- `03_portfolio_size_barplot.png` - Barplot catégorisé
- `04_dashboard_summary.png` - Dashboard récapitulatif

---

## 🔧 Technologies Utilisées

| Technologie | Usage |
|-------------|-------|
| **Python 3** | Langage principal |
| **requests** | Requêtes HTTP vers l'API |
| **pandas** | Manipulation et nettoyage des données |
| **sqlite3** | Base de données relationnelle |
| **matplotlib** | Génération de graphiques |
| **seaborn** | Visualisations statistiques |

---

## 📐 Principes d'Architecture

### Architecture Médaillon

1. **🟤 Bronze (Raw Data)**
   - Données brutes immuables
   - "Le brut est sacré"
   - Format JSON tel quel depuis l'API
   - Traçabilité complète avec métadonnées

2. **⚪ Silver (Cleaned Data)**
   - Données nettoyées et normalisées
   - Typage strict (INT, TEXT)
   - Déduplication
   - Intégrité référentielle validée

3. **🟡 Gold (Aggregated Data)**
   - Données agrégées pour analyses
   - KPI métiers
   - Vues SQL optimisées
   - Prêt pour visualisation et BI

### Principes Appliqués

- ✅ **Immuabilité** des données Bronze
- ✅ **Idempotence** des transformations
- ✅ **Traçabilité** complète (Bronze → Silver → Gold)
- ✅ **Schéma normalisé** (3NF)
- ✅ **Intégrité référentielle** garantie
- ✅ **Déduplication** systématique

---

## 🧪 Validation et Tests

### Tests d'Intégrité (Étape 7)

✅ Comptage des enregistrements (15 marques, 569 modèles)
✅ Intégrité référentielle (0 modèle orphelin)
✅ Contraintes UNIQUE (0 doublon)
✅ Contraintes CHECK (tous les IDs > 0)
✅ Jointures fonctionnelles (MARQUE ↔ MODELE)

### Validation des Transformations

| Transformation | Avant | Après | Résultat |
|----------------|-------|-------|----------|
| Typage IDs | object | Int64 | ✅ |
| Normalisation make_name | Mixed Case | UPPERCASE | ✅ |
| Déduplication | 569 | 569 | ✅ (0 doublon) |
| Espaces superflus | 0 | 0 | ✅ |

---

## 📖 Documentation Supplémentaire

- **MCD complet** : `docs/mcd_automotive.md`
- **Mapping MakeIds** : `docs/brand_makeids.json`
- **Code Mocodo** : Voir `docs/mcd_automotive.md`

---

## 👨‍💻 Auteur

**Humains** : Camille DEPREST et Guillaume BARBAN
**Cours** : Data Mining - Nicolas Jaume
**Institution** : ESGI
**Date** : 2026

---

## 📝 Notes Techniques

### Choix Technologiques

- **SQLite** : Base de données légère, sans serveur, parfaite pour le prototypage
- **Pandas** : Manipulation efficace des données tabulaires
- **Architecture Médaillon** : Standard moderne pour les data pipelines
- **Environnement virtuel** : Isolation des dépendances

### Améliorations Possibles

1. **Orchestration** : Intégrer Apache Airflow pour l'ordonnancement
2. **Cloud** : Déployer sur AWS S3 (Bronze), Redshift (Silver/Gold)
3. **Incrémental** : Implémenter des charges incrémentales (CDC)
4. **Monitoring** : Ajouter des métriques de qualité des données
5. **Tests unitaires** : Pytest pour valider chaque transformation
6. **CI/CD** : Pipeline GitLab/GitHub Actions

---

## 📄 Licence

Ce projet est un travail académique réalisé dans le cadre du cours de Data Mining à l'ESGI.

---

## 🔗 Liens Utiles

- [API NHTSA vPIC](https://vpic.nhtsa.dot.gov/api/)
- [Documentation Pandas](https://pandas.pydata.org/docs/)
- [Medallion Architecture](https://www.databricks.com/glossary/medallion-architecture)
- [SQLite Documentation](https://www.sqlite.org/docs.html)

---

**🎉 Projet Data Engineering - Architecture Médaillon Complète 🎉**
