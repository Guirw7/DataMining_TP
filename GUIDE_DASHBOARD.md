# 🚀 Guide du Dashboard Interactif

## 📊 Présentation

Le **Dashboard Automobile de Prestige** est une application web interactive développée avec **Streamlit** et **Plotly** qui permet d'explorer visuellement les données de l'architecture Médaillon (couche Gold).

---

## ✨ Fonctionnalités

### 🎛️ Filtres Dynamiques
- ✅ Sélection multiple de marques
- ✅ Plage de nombre de modèles (slider)
- ✅ Filtrage par taille de portefeuille
- ✅ Recherche de modèles en temps réel

### 📈 Visualisations Interactives
- **Barplot horizontal** : Nombre de modèles par marque avec ligne de moyenne
- **Pie Chart (Donut)** : Répartition des parts de marché
- **Distribution** : Nombre de marques par taille de portefeuille
- **Sunburst** : Visualisation hiérarchique interactive
- **Treemap** : Proportions visuelles des volumes

### 📊 KPIs Dynamiques
- Nombre de marques filtrées
- Total de modèles
- Moyenne de modèles par marque
- Top marque et sa part de marché
- Part du leader

### 🔍 Exploration des Données
- Tableau interactif des modèles avec recherche
- Statistiques détaillées en temps réel
- Tableau récapitulatif avec tri

### 💾 Export
- Export CSV (KPI et modèles)
- Export JSON (KPI)
- Téléchargement direct depuis le navigateur

---

## 🚀 Lancement du Dashboard

### Méthode 1 : Commande simple

```bash
# 1. Activer l'environnement virtuel
cd "/Users/lijge/Desktop/ESGI 2/Data Mining - Nicolas Jaume/TP1.1"
source venv/bin/activate

# 2. Lancer le dashboard
streamlit run dashboard_app.py
```

### Méthode 2 : Avec options

```bash
# Lancer sur un port spécifique
streamlit run dashboard_app.py --server.port 8080

# Ouvrir automatiquement le navigateur
streamlit run dashboard_app.py --server.headless false

# Mode sombre
streamlit run dashboard_app.py --theme.base dark
```

### Méthode 3 : Script de lancement (créé ci-dessous)

```bash
./launch_dashboard.sh
```

---

## 🖥️ Interface du Dashboard

### Barre Latérale (Sidebar)
```
🎛️ FILTRES
├── Marques
│   ├── ☑ Sélectionner toutes les marques
│   └── 🔽 Choix multiple
├── Nombre de modèles
│   └── ━━●━━━━ Slider (min - max)
└── Taille de portefeuille
    └── 🔽 Sélection multiple

ℹ️ À PROPOS
└── Informations sur le dashboard
```

### Onglets Principaux
1. **📊 Vue d'ensemble**
   - Barplot principal
   - Pie chart
   - Distribution par portefeuille

2. **📈 Graphiques Avancés**
   - Sunburst hiérarchique
   - Treemap proportionnel

3. **🔍 Détails des Modèles**
   - Tableau interactif
   - Recherche en temps réel
   - Filtrage dynamique

4. **📉 Statistiques**
   - Stats descriptives
   - Distribution détaillée
   - Tableau récapitulatif

5. **💾 Export**
   - Boutons de téléchargement
   - CSV et JSON
   - Métadonnées d'export

---

## 🎨 Exemples d'Utilisation

### Cas d'usage 1 : Analyser les marques de luxe
```
1. Filtrer sur "Très Petit" et "Petit" dans "Taille de portefeuille"
2. Observer le graphique Sunburst
3. Exporter les données filtrées
```

### Cas d'usage 2 : Comparer BMW aux autres
```
1. Sélectionner uniquement BMW, Mercedes-Benz, Audi
2. Observer les KPIs en haut
3. Naviguer vers l'onglet "Statistiques"
```

### Cas d'usage 3 : Rechercher un modèle spécifique
```
1. Aller dans l'onglet "Détails des Modèles"
2. Taper "Ferrari" dans la barre de recherche
3. Explorer la liste filtrée
```

### Cas d'usage 4 : Présentation client
```
1. Mode plein écran (F11 dans le navigateur)
2. Onglet "Vue d'ensemble"
3. Interagir avec les graphiques en direct
```

---

## 🎨 Personnalisation

### Thèmes disponibles
```bash
# Thème clair (par défaut)
streamlit run dashboard_app.py

# Thème sombre
streamlit run dashboard_app.py --theme.base dark
```

### Modifier le port
```bash
# Port personnalisé
streamlit run dashboard_app.py --server.port 8501
```

### Accès réseau local
```bash
# Accessible depuis d'autres machines du réseau
streamlit run dashboard_app.py --server.address 0.0.0.0
```

---

## 📱 Responsive Design

Le dashboard s'adapte automatiquement :
- 🖥️ **Desktop** : Affichage complet sur 2 colonnes
- 💻 **Laptop** : Layout optimisé
- 📱 **Mobile** : Colonnes empilées (responsive)

---

## ⌨️ Raccourcis Clavier

| Raccourci | Action |
|-----------|--------|
| `R` | Rafraîchir l'application |
| `F` | Basculer en plein écran |
| `Ctrl + Shift + R` | Réinitialiser le cache |
| `Ctrl + Click` | Ouvrir dans un nouvel onglet |

---

## 🔧 Dépannage

### Erreur : "streamlit: command not found"
```bash
# Activer l'environnement virtuel
source venv/bin/activate

# Réinstaller Streamlit
pip install streamlit
```

### Erreur : "Cannot connect to database"
```bash
# Vérifier que la base de données existe
ls -lh automotive_data.db

# Si manquante, recréer
python scripts/05_create_database.py
python scripts/07_load_silver.py
```

### Port déjà utilisé
```bash
# Utiliser un autre port
streamlit run dashboard_app.py --server.port 8502
```

### Cache corrompu
```bash
# Supprimer le cache
rm -rf .streamlit/cache

# Ou dans l'interface : Menu > Clear cache
```

---

## 🌐 Déploiement en Production

### Streamlit Community Cloud (gratuit)
```bash
# 1. Créer un compte sur https://share.streamlit.io/
# 2. Connecter votre repo GitHub
# 3. Sélectionner dashboard_app.py
# 4. Déployer !
```

### Docker
```dockerfile
FROM python:3.10-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

EXPOSE 8501

CMD ["streamlit", "run", "dashboard_app.py"]
```

### Heroku
```bash
# Créer un Procfile
echo "web: streamlit run dashboard_app.py --server.port=$PORT" > Procfile

# Déployer
heroku create mon-dashboard-auto
git push heroku main
```

---

## 📊 Captures d'Écran

### Vue d'ensemble
```
┌─────────────────────────────────────────────────────┐
│ 🏢 Marques  🚗 Modèles  📊 Moyenne  🏆 Top  📈 Part│
│    15          569        37.9      BMW    45.3%   │
└─────────────────────────────────────────────────────┘

┌──────────────────────────────┬──────────────────────┐
│                              │                      │
│   Barplot Horizontal         │    Pie Chart        │
│                              │                      │
│   ████████████ BMW (258)     │      ●●●●●          │
│   ███ Mercedes (60)          │     ●BMW●●●         │
│   ███ Ferrari (60)           │      ●●●●●          │
│   ...                        │                      │
└──────────────────────────────┴──────────────────────┘
```

---

## 🎓 Avantages du Dashboard Interactif

✅ **Exploration intuitive** : Filtres dynamiques en temps réel
✅ **Visualisations modernes** : Plotly interactif (zoom, pan, hover)
✅ **Responsive** : S'adapte à tous les écrans
✅ **Export facile** : CSV/JSON en un clic
✅ **Performance** : Cache intelligent pour rapidité
✅ **Accessible** : Aucune connaissance en code requise
✅ **Partageable** : URL simple à envoyer
✅ **Professionnel** : Design moderne et épuré

---

## 📞 Support

### Documentation officielle
- Streamlit : https://docs.streamlit.io/
- Plotly : https://plotly.com/python/

### Aide
```bash
streamlit help
streamlit config show
```

---

## 🚀 Commandes Rapides

```bash
# Installation complète
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Lancement
streamlit run dashboard_app.py

# Arrêt
Ctrl + C dans le terminal
```

---

**🎉 Profitez de votre Dashboard Interactif ! 🎉**

Pour toute question : voir `README.md` ou `SYNTHESE_PROJET.md`
