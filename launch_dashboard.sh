#!/bin/bash

# Script de lancement du Dashboard Interactif
# ===========================================

echo "╔══════════════════════════════════════════════════════════╗"
echo "║                                                          ║"
echo "║     🏎️  Dashboard Automobile de Prestige 🏎️             ║"
echo "║                                                          ║"
echo "╚══════════════════════════════════════════════════════════╝"
echo ""
echo "🚀 Lancement du dashboard interactif..."
echo ""

# Vérifier si l'environnement virtuel existe
if [ ! -d "venv" ]; then
    echo "❌ Environnement virtuel non trouvé."
    echo "   Création en cours..."
    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt --quiet
    echo "✅ Environnement créé et dépendances installées"
else
    echo "✅ Environnement virtuel trouvé"
fi

# Activer l'environnement virtuel
source venv/bin/activate
echo "✅ Environnement activé"

# Vérifier si Streamlit est installé
if ! command -v streamlit &> /dev/null; then
    echo "❌ Streamlit non installé. Installation..."
    pip install streamlit plotly --quiet
    echo "✅ Streamlit et Plotly installés"
fi

# Vérifier si la base de données existe
if [ ! -f "automotive_data.db" ]; then
    echo "❌ Base de données non trouvée."
    echo "   Veuillez d'abord exécuter : python run_pipeline.py"
    exit 1
fi

echo "✅ Base de données trouvée"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "📊 Le dashboard va s'ouvrir dans votre navigateur"
echo "   URL : http://localhost:8501"
echo ""
echo "⌨️  Commandes :"
echo "   • R : Rafraîchir"
echo "   • Ctrl+C : Arrêter le serveur"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Lancer Streamlit
streamlit run dashboard_app.py \
    --server.port 8501 \
    --server.headless false \
    --browser.gatherUsageStats false
