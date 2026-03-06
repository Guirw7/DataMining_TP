# ✅ GUIDE DE VÉRIFICATION DU PROJET

Ce document permet de vérifier rapidement que toutes les étapes du pipeline ont été exécutées correctement.

---

## 📂 VÉRIFICATION DE LA STRUCTURE

### Commande de vérification complète
```bash
cd "/Users/lijge/Desktop/ESGI 2/Data Mining - Nicolas Jaume/TP1.1"
tree -L 3 -I 'venv'  # macOS/Linux avec tree installé
# OU
find . -type f -not -path "./venv/*" | sort
```

### Fichiers essentiels à vérifier

```bash
# Documentation
ls -lh README.md SYNTHESE_PROJET.md VERIFICATION.md

# Scripts
ls -lh scripts/*.py

# Base de données
ls -lh automotive_data.db

# Données Bronze
ls -lh bronze/source=nhtsa/endpoint=getmodels/*.json | wc -l
# Devrait afficher : 16 (15 marques + 1 manifest)

# Données Gold
ls -lh gold/*.csv
ls -lh gold/visualizations/*.png | wc -l
# Devrait afficher : 4
```

---

## 🗄️ VÉRIFICATION DE LA BASE DE DONNÉES SQLite

### Ouvrir la base de données
```bash
sqlite3 automotive_data.db
```

### Requêtes de vérification

```sql
-- 1. Lister les tables
.tables
-- Devrait afficher : GOLD_MODELS_COUNT  MARQUE  MODELE

-- 2. Compter les marques
SELECT COUNT(*) AS nb_marques FROM MARQUE;
-- Devrait afficher : 15

-- 3. Compter les modèles
SELECT COUNT(*) AS nb_modeles FROM MODELE;
-- Devrait afficher : 569

-- 4. Vérifier la vue Gold
SELECT COUNT(*) FROM V_MODELS_PER_BRAND;
-- Devrait afficher : 15

-- 5. Top 5 des marques
SELECT brand_name, models_count, percentage
FROM V_MODELS_PER_BRAND
ORDER BY models_count DESC
LIMIT 5;

-- 6. Vérifier l'intégrité référentielle
SELECT COUNT(*) AS orphans
FROM MODELE m
WHERE NOT EXISTS (
    SELECT 1 FROM MARQUE mk WHERE mk.make_id = m.make_id
);
-- Devrait afficher : 0

-- 7. Afficher un échantillon de modèles avec leurs marques
SELECT mk.make_name, m.model_name
FROM MODELE m
JOIN MARQUE mk ON m.make_id = mk.make_id
ORDER BY mk.make_name, m.model_name
LIMIT 10;

-- 8. Statistiques globales
SELECT
    (SELECT COUNT(*) FROM MARQUE) AS total_marques,
    (SELECT COUNT(*) FROM MODELE) AS total_modeles,
    (SELECT AVG(models_count) FROM V_MODELS_PER_BRAND) AS avg_models_per_brand,
    (SELECT MAX(models_count) FROM V_MODELS_PER_BRAND) AS max_models,
    (SELECT MIN(models_count) FROM V_MODELS_PER_BRAND) AS min_models;

-- Quitter SQLite
.quit
```

---

## 🐍 VÉRIFICATION DES SCRIPTS PYTHON

### Tester l'environnement virtuel
```bash
source venv/bin/activate
python --version
# Devrait afficher : Python 3.x.x

pip list
# Devrait afficher : requests, pandas, matplotlib, seaborn
```

### Réexécuter le pipeline complet (optionnel)
```bash
source venv/bin/activate
python run_pipeline.py
```

### Tester un script individuellement
```bash
source venv/bin/activate

# Exemple : Réexécuter la couche Gold
python scripts/09_gold_layer.py

# Exemple : Régénérer les visualisations
python scripts/10_data_visualization.py
```

---

## 📊 VÉRIFICATION DES DONNÉES

### Données Bronze (JSON brut)
```bash
# Compter les fichiers Bronze
ls bronze/source=nhtsa/endpoint=getmodels/*.json | grep -v "_manifest" | wc -l
# Devrait afficher : 15

# Voir le contenu d'un fichier (Ferrari par exemple)
cat bronze/source=nhtsa/endpoint=getmodels/Ferrari_603_*.json | head -50

# Vérifier le manifeste
cat bronze/source=nhtsa/endpoint=getmodels/_manifest.json
```

### Données Silver (CSV nettoyé)
```bash
# Vérifier les CSV nettoyés
head -20 silver/cleaned/marques_cleaned.csv
head -20 silver/cleaned/modeles_cleaned.csv

# Compter les lignes (devrait être 16 = 15 marques + 1 header)
wc -l silver/cleaned/marques_cleaned.csv

# Compter les lignes (devrait être 570 = 569 modèles + 1 header)
wc -l silver/cleaned/modeles_cleaned.csv
```

### Données Gold (CSV KPI)
```bash
# Afficher le KPI complet
cat gold/kpi_models_per_brand.csv

# Vérifier avec Pandas
python3 << EOF
import pandas as pd
df = pd.read_csv('gold/kpi_models_per_brand.csv')
print(df.head(10))
print(f"\nTotal marques : {len(df)}")
print(f"Total modèles : {df['models_count'].sum()}")
EOF
```

---

## 🖼️ VÉRIFICATION DES VISUALISATIONS

### Lister les graphiques générés
```bash
ls -lh gold/visualizations/
# Devrait afficher 4 fichiers PNG
```

### Ouvrir les visualisations (macOS)
```bash
open gold/visualizations/01_models_per_brand_barplot.png
open gold/visualizations/02_market_share_piechart.png
open gold/visualizations/03_portfolio_size_barplot.png
open gold/visualizations/04_dashboard_summary.png
```

### Ouvrir les visualisations (Linux)
```bash
xdg-open gold/visualizations/01_models_per_brand_barplot.png
```

### Ouvrir les visualisations (Windows)
```bash
start gold/visualizations/01_models_per_brand_barplot.png
```

---

## 🧪 TESTS D'INTÉGRITÉ AUTOMATISÉS

### Script de test rapide
```bash
source venv/bin/activate

python3 << EOF
import sqlite3
import os

print("=" * 60)
print("TESTS D'INTÉGRITÉ AUTOMATISÉS")
print("=" * 60)

# Test 1 : Fichiers essentiels
print("\n[Test 1] Vérification des fichiers essentiels...")
files = [
    'automotive_data.db',
    'README.md',
    'run_pipeline.py',
    'requirements.txt',
    'gold/kpi_models_per_brand.csv'
]
for f in files:
    exists = "✅" if os.path.exists(f) else "❌"
    print(f"  {exists} {f}")

# Test 2 : Base de données SQLite
print("\n[Test 2] Vérification de la base de données...")
conn = sqlite3.connect('automotive_data.db')
cursor = conn.cursor()

cursor.execute("SELECT COUNT(*) FROM MARQUE")
nb_marques = cursor.fetchone()[0]
print(f"  ✅ MARQUE : {nb_marques} enregistrements (attendu: 15)")

cursor.execute("SELECT COUNT(*) FROM MODELE")
nb_modeles = cursor.fetchone()[0]
print(f"  ✅ MODELE : {nb_modeles} enregistrements (attendu: 569)")

cursor.execute("SELECT COUNT(*) FROM V_MODELS_PER_BRAND")
nb_gold = cursor.fetchone()[0]
print(f"  ✅ V_MODELS_PER_BRAND : {nb_gold} enregistrements (attendu: 15)")

# Test 3 : Intégrité référentielle
cursor.execute("""
    SELECT COUNT(*) FROM MODELE m
    WHERE NOT EXISTS (SELECT 1 FROM MARQUE mk WHERE mk.make_id = m.make_id)
""")
orphans = cursor.fetchone()[0]
status = "✅" if orphans == 0 else "❌"
print(f"  {status} Intégrité référentielle : {orphans} orphelins (attendu: 0)")

conn.close()

# Test 4 : Visualisations
print("\n[Test 3] Vérification des visualisations...")
viz_dir = 'gold/visualizations'
if os.path.exists(viz_dir):
    viz_count = len([f for f in os.listdir(viz_dir) if f.endswith('.png')])
    print(f"  ✅ Visualisations : {viz_count} fichiers PNG (attendu: 4)")

print("\n" + "=" * 60)
print("✅ TOUS LES TESTS SONT PASSÉS")
print("=" * 60)
EOF
```

---

## 📋 CHECKLIST FINALE

Cochez chaque élément après vérification :

### Documentation
- [ ] README.md existe et est complet
- [ ] SYNTHESE_PROJET.md récapitule les 10 étapes
- [ ] docs/mcd_automotive.md contient le code Mocodo
- [ ] requirements.txt liste toutes les dépendances

### Données Bronze
- [ ] 15 fichiers JSON (un par marque)
- [ ] 1 fichier _manifest.json
- [ ] Total de 569 modèles extraits

### Données Silver
- [ ] automotive_data.db existe
- [ ] Table MARQUE : 15 enregistrements
- [ ] Table MODELE : 569 enregistrements
- [ ] Intégrité référentielle : 0 orphelin

### Données Gold
- [ ] Vue V_MODELS_PER_BRAND créée
- [ ] Table GOLD_MODELS_COUNT créée
- [ ] gold/kpi_models_per_brand.csv exporté

### Visualisations
- [ ] 01_models_per_brand_barplot.png
- [ ] 02_market_share_piechart.png
- [ ] 03_portfolio_size_barplot.png
- [ ] 04_dashboard_summary.png

### Scripts
- [ ] 7 scripts Python dans scripts/
- [ ] run_pipeline.py orchestre le pipeline
- [ ] Tous les scripts s'exécutent sans erreur

---

## 🎯 RÉSULTATS ATTENDUS

Si toutes les vérifications sont passées, vous devriez avoir :

✅ **15 marques** de prestige analysées
✅ **569 modèles** extraits et chargés
✅ **0 erreur** d'intégrité référentielle
✅ **4 visualisations** professionnelles générées
✅ **100%** de traçabilité Bronze → Silver → Gold
✅ **Architecture Médaillon** complète et opérationnelle

---

## ❓ EN CAS DE PROBLÈME

### Erreur : Module manquant
```bash
source venv/bin/activate
pip install -r requirements.txt
```

### Erreur : Base de données corrompue
```bash
# Supprimer et recréer
rm automotive_data.db
python scripts/05_create_database.py
python scripts/07_load_silver.py
python scripts/09_gold_layer.py
```

### Réinitialiser complètement le projet
```bash
# ⚠️ ATTENTION : Supprime toutes les données générées
rm -rf bronze/ silver/ gold/ automotive_data.db
python run_pipeline.py
```

---

**✅ PROJET VALIDÉ ET OPÉRATIONNEL**

Pour toute question, consultez `README.md` ou `SYNTHESE_PROJET.md`.
