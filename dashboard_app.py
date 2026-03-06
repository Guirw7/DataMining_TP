"""
Dashboard Interactif - Marques Automobiles de Prestige
=======================================================

Dashboard web interactif avec Streamlit et Plotly pour visualiser
les données de l'architecture Médaillon (couche Gold).

Fonctionnalités :
- Filtres interactifs (marques, plage de modèles, taille de portefeuille)
- KPIs dynamiques
- Graphiques interactifs (Plotly)
- Tableaux de données filtrables
- Export de données

Pour lancer : streamlit run dashboard_app.py
"""

from typing import Optional, Any
from datetime import datetime
import sqlite3

try:
    import streamlit as st
    import pandas as pd
    import plotly.express as px
except ImportError as e:
    raise RuntimeError(
        "Missing required packages: streamlit, pandas, plotly. "
        "Install with: pip install streamlit pandas plotly"
    ) from e

def _ensure_env():
    """No-op at runtime since we import modules at module load time."""
    return None


def _init_streamlit_page():
    """Initialise la configuration de la page Streamlit et le CSS.

    This must be called after _ensure_env().
    """
    _ensure_env()

    st.set_page_config(
        page_title="Dashboard Automobile de Prestige",
        page_icon="🏎️",
        layout="wide",
        initial_sidebar_state="expanded"
    )

    # Style CSS personnalisé
    st.markdown("""
        <style>
        .main {
            padding: 0rem 1rem;
        }
        .stMetric {
            background-color: #f0f2f6;
            padding: 15px;
            border-radius: 10px;
            box-shadow: 2px 2px 5px rgba(0,0,0,0.1);
        }
        h1 {
            color: #1f77b4;
        }
        h2 {
            color: #ff7f0e;
        }
        .stTabs [data-baseweb="tab-list"] {
            gap: 24px;
        }
        .stTabs [data-baseweb="tab"] {
            height: 50px;
            padding-left: 20px;
            padding-right: 20px;
        }
        </style>
    """, unsafe_allow_html=True)


# Fonction de chargement des données
def load_data():
    """Charge les données depuis la base de données SQLite.

    Cette fonction est résiliente : si la base ou les vues/tables
    manquent, elle renvoie des DataFrame vides avec les colonnes attendues.
    """

    # Colonnes attendues
    gold_cols = ['make_id', 'brand_name', 'models_count', 'percentage', 'portfolio_size']
    models_cols = ['model_id', 'model_name', 'make_id', 'brand_name']
    brands_cols = ['make_id', 'brand_name']

    try:
        conn = sqlite3.connect('automotive_data.db')
    except sqlite3.Error:
        # Retourner des DataFrames vides si la DB n'est pas accessible
        return (
            pd.DataFrame(columns=gold_cols),
            pd.DataFrame(columns=models_cols),
            pd.DataFrame(columns=brands_cols),
        )

    # Charger les données Gold
    query_gold = """
    SELECT
        make_id,
        brand_name,
        models_count,
        percentage,
        portfolio_size
    FROM V_MODELS_PER_BRAND
    ORDER BY models_count DESC;
    """
    try:
        df_gold = pd.read_sql_query(query_gold, conn)
    except Exception:
        df_gold = pd.DataFrame(columns=gold_cols)

    # Charger les modèles détaillés
    query_models = """
    SELECT
        m.model_id,
        m.model_name,
        mk.make_id,
        mk.make_name AS brand_name
    FROM MODELE m
    JOIN MARQUE mk ON m.make_id = mk.make_id
    ORDER BY mk.make_name, m.model_name;
    """
    try:
        df_models = pd.read_sql_query(query_models, conn)
    except Exception:
        df_models = pd.DataFrame(columns=models_cols)

    # Charger les marques
    query_brands = """
    SELECT make_id, make_name AS brand_name
    FROM MARQUE
    ORDER BY make_name;
    """
    try:
        df_brands = pd.read_sql_query(query_brands, conn)
    except Exception:
        df_brands = pd.DataFrame(columns=brands_cols)

    try:
        conn.close()
    except Exception:
        pass

    return df_gold, df_models, df_brands


# Fonction pour créer des KPIs
def display_kpis(df_filtered: Any, df_gold: Optional[Any] = None):
    """Affiche les KPIs en haut du dashboard.

    df_filtered: DataFrame filtré affiché
    df_gold: (optionnel) DataFrame gold complet, utilisé pour calculer des pourcentages globaux
    """

    _ensure_env()

    col1, col2, col3, col4, col5 = st.columns(5)

    # Totaux
    total_brands = len(df_filtered)
    total_models = int(df_filtered['models_count'].sum()) if not df_filtered.empty and 'models_count' in df_filtered.columns else 0
    avg_models = float(df_filtered['models_count'].mean()) if not df_filtered.empty and 'models_count' in df_filtered.columns else 0.0

    # Utiliser df_gold pour le contexte si fourni
    if df_gold is None:
        df_gold = df_filtered

    total_models_all = int(df_gold['models_count'].sum()) if df_gold is not None and not df_gold.empty and 'models_count' in df_gold.columns else total_models

    # Top marque (protégé)
    if not df_filtered.empty:
        df_filtered_sorted = df_filtered.sort_values('models_count', ascending=False)
        top_row = df_filtered_sorted.iloc[0]
        max_brand = top_row.get('brand_name', '-')
        max_models = int(top_row.get('models_count', 0)) if 'models_count' in top_row else 0
        leader_pct = float(top_row.get('percentage', 0.0)) if 'percentage' in top_row else 0.0
    else:
        max_brand = '-'
        max_models = 0
        leader_pct = 0.0

    with col1:
        st.metric(
            label="🏢 Marques",
            value=f"{total_brands}",
            delta=f"Sur {len(df_gold)} totales" if df_gold is not None else ""
        )

    with col2:
        percent_of_total = (total_models / total_models_all * 100) if total_models_all else 0.0
        st.metric(
            label="🚗 Modèles",
            value=f"{total_models}",
            delta=f"{percent_of_total:.1f}% du total"
        )

    with col3:
        st.metric(
            label="📊 Moyenne",
            value=f"{avg_models:.1f}",
            delta="modèles/marque"
        )

    with col4:
        st.metric(
            label="🏆 Top Marque",
            value=max_brand,
            delta=f"{max_models} modèles"
        )

    with col5:
        st.metric(
            label="📈 Part du Leader",
            value=f"{leader_pct:.1f}%",
            delta="du marché"
        )


# Fonction pour le graphique interactif principal
def create_main_chart(df_filtered: Any) -> Any:
    """Crée le graphique principal interactif"""

    _ensure_env()

    # Couleurs par taille de portefeuille
    color_map = {
        'Très Large': '#1f77b4',
        'Large': '#ff7f0e',
        'Moyen': '#2ca02c',
        'Petit': '#d62728',
        'Très Petit': '#9467bd'
    }

    fig = px.bar(
        df_filtered,
        x='models_count',
        y='brand_name',
        orientation='h',
        color='portfolio_size',
        color_discrete_map=color_map,
        title='Nombre de Modèles par Marque',
        labels={
            'models_count': 'Nombre de Modèles',
            'brand_name': 'Marque',
            'portfolio_size': 'Taille de Portefeuille'
        },
        hover_data={
            'models_count': True,
            'percentage': ':.2f',
            'portfolio_size': True
        },
        height=600
    )

    # Personnalisation
    fig.update_layout(
        xaxis_title="Nombre de Modèles",
        yaxis_title="Marque",
        yaxis={'categoryorder': 'total ascending'},
        hovermode='closest',
        font=dict(size=12),
        showlegend=True,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        )
    )

    # Ligne de moyenne
    if not df_filtered.empty and 'models_count' in df_filtered.columns:
        avg_models = df_filtered['models_count'].mean()
        fig.add_vline(
            x=avg_models,
            line_dash="dash",
            line_color="red",
            annotation_text=f"Moyenne: {avg_models:.1f}",
            annotation_position="top"
        )

    return fig


# Fonction pour le pie chart interactif
def create_pie_chart(df_filtered: Any) -> Any:
    """Crée un pie chart interactif des parts de marché"""

    _ensure_env()

    fig = px.pie(
        df_filtered,
        values='models_count',
        names='brand_name',
        title='Répartition des Parts de Marché',
        hole=0.4,  # Donut chart
        color_discrete_sequence=px.colors.qualitative.Set3
    )

    fig.update_traces(
        textposition='inside',
        textinfo='percent+label',
        hovertemplate='<b>%{label}</b><br>Modèles: %{value}<br>Part: %{percent}<extra></extra>'
    )

    fig.update_layout(
        height=500,
        showlegend=True,
        legend=dict(
            orientation="v",
            yanchor="middle",
            y=0.5,
            xanchor="left",
            x=1.05
        )
    )

    return fig


# Fonction pour le graphique de distribution
def create_distribution_chart(df_filtered: Any) -> Any:
    """Crée un graphique de distribution par taille de portefeuille"""

    _ensure_env()

    portfolio_counts = df_filtered['portfolio_size'].value_counts().reset_index() if 'portfolio_size' in df_filtered.columns else pd.DataFrame(columns=['portfolio_size','count'])
    portfolio_counts.columns = ['portfolio_size', 'count']

    # Ordre personnalisé
    order = ['Très Large', 'Large', 'Moyen', 'Petit', 'Très Petit']
    portfolio_counts['portfolio_size'] = pd.Categorical(
        portfolio_counts['portfolio_size'],
        categories=order,
        ordered=True
    )
    portfolio_counts = portfolio_counts.sort_values('portfolio_size')

    fig = px.bar(
        portfolio_counts,
        x='portfolio_size',
        y='count',
        title='Distribution par Taille de Portefeuille',
        labels={
            'portfolio_size': 'Taille de Portefeuille',
            'count': 'Nombre de Marques'
        },
        color='count',
        color_continuous_scale='Blues',
        text='count'
    )

    fig.update_traces(textposition='outside')
    fig.update_layout(
        height=400,
        xaxis_tickangle=-45,
        showlegend=False
    )

    return fig


# Fonction pour le graphique sunburst
def create_sunburst(df_filtered: Any) -> Any:
    """Crée un graphique sunburst hiérarchique"""

    _ensure_env()

    # Préparer les données
    df_sunburst = df_filtered.copy()
    if 'All' not in df_sunburst.columns:
        df_sunburst['All'] = 'Toutes les Marques'

    fig = px.sunburst(
        df_sunburst,
        path=['All', 'portfolio_size', 'brand_name'],
        values='models_count',
        title='Vue Hiérarchique : Portefeuille → Marques',
        color='models_count',
        color_continuous_scale='RdYlBu_r',
        hover_data={'models_count': True, 'percentage': ':.2f'}
    )

    fig.update_layout(height=600)

    return fig


# Fonction pour le graphique treemap
def create_treemap(df_filtered: Any) -> Any:
    """Crée un treemap pour visualiser les proportions"""

    _ensure_env()

    fig = px.treemap(
        df_filtered,
        path=['portfolio_size', 'brand_name'],
        values='models_count',
        title='Treemap : Volumes par Marque',
        color='models_count',
        color_continuous_scale='Viridis',
        hover_data={'models_count': True, 'percentage': ':.2f'}
    )

    fig.update_traces(
        textinfo="label+value+percent parent",
        hovertemplate='<b>%{label}</b><br>Modèles: %{value}<br>Pourcentage: %{percentParent}<extra></extra>'
    )

    fig.update_layout(height=600)

    return fig


# Fonction pour afficher les détails des modèles
def display_models_table(df_models_filtered: Any, df_gold_filtered: Any):
    """Affiche le tableau des modèles avec recherche"""

    _ensure_env()

    st.subheader("🔍 Explorer les Modèles")

    # Recherche
    search = st.text_input("Rechercher un modèle", placeholder="Tapez un nom de modèle...")

    if search and 'model_name' in df_models_filtered.columns:
        df_models_filtered = df_models_filtered[
            df_models_filtered['model_name'].str.contains(search, case=False, na=False)
        ]

    # Afficher le tableau
    st.dataframe(
        df_models_filtered,
        use_container_width=True,
        height=400,
        column_config={
            "model_id": "ID",
            "model_name": st.column_config.TextColumn("Modèle", width="medium") if 'model_name' in df_models_filtered.columns else "Modèle",
            "brand_name": st.column_config.TextColumn("Marque", width="medium") if 'brand_name' in df_models_filtered.columns else "Marque",
        },
        hide_index=True
    )

    st.caption(f"Affichage de {len(df_models_filtered)} modèle(s)")


# Fonction pour les statistiques détaillées
def display_detailed_stats(df_filtered: Any):
    """Affiche des statistiques détaillées"""

    _ensure_env()

    st.subheader("📊 Statistiques Détaillées")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("**Distribution des modèles :**")
        stats = df_filtered['models_count'].describe() if 'models_count' in df_filtered.columns else None
        stats_df = pd.DataFrame({
            'Statistique': ['Nombre de marques', 'Total modèles', 'Moyenne', 'Médiane', 'Écart-type', 'Min', 'Max'],
            'Valeur': [
                len(df_filtered),
                int(df_filtered['models_count'].sum()) if stats is not None else 0,
                f"{stats['mean']:.2f}" if stats is not None else "0.00",
                f"{stats['50%']:.2f}" if stats is not None else "0.00",
                f"{stats['std']:.2f}" if stats is not None else "0.00",
                int(stats['min']) if stats is not None else 0,
                int(stats['max']) if stats is not None else 0
            ]
        })
        st.dataframe(stats_df, use_container_width=True, hide_index=True)

    with col2:
        st.markdown("**Distribution par taille de portefeuille :**")
        portfolio_dist = df_filtered['portfolio_size'].value_counts().reset_index() if 'portfolio_size' in df_filtered.columns else pd.DataFrame(columns=['Taille','Nombre de marques'])
        if not portfolio_dist.empty:
            portfolio_dist.columns = ['Taille', 'Nombre de marques']

            # Ordre personnalisé
            order = ['Très Large', 'Large', 'Moyen', 'Petit', 'Très Petit']
            portfolio_dist['Taille'] = pd.Categorical(
                portfolio_dist['Taille'],
                categories=order,
                ordered=True
            )
            portfolio_dist = portfolio_dist.sort_values('Taille')

        st.dataframe(portfolio_dist, use_container_width=True, hide_index=True)


# Fonction principale
def main():
    """Fonction principale du dashboard"""

    _init_streamlit_page()

    # Titre
    st.title("🏎️ Dashboard Automobile de Prestige")
    st.markdown("**Analyse des marques et modèles automobiles de luxe** | Source : API NHTSA vPIC")
    st.markdown("---")

    # Charger les données
    global df_gold, df_models, df_brands
    df_gold, df_models, df_brands = load_data()

    # Sidebar - Filtres
    st.sidebar.header("🎛️ Filtres")

    # Filtre 1 : Sélection des marques
    st.sidebar.subheader("Marques")
    all_brands = df_gold['brand_name'].tolist() if 'brand_name' in df_gold.columns else []

    select_all = st.sidebar.checkbox("Sélectionner toutes les marques", value=True)

    if select_all:
        selected_brands = all_brands
    else:
        selected_brands = st.sidebar.multiselect(
            "Choisir les marques",
            options=all_brands,
            default=all_brands[:5]
        )

    # Filtre 2 : Plage de nombre de modèles
    st.sidebar.subheader("Nombre de modèles")
    min_models = int(df_gold['models_count'].min()) if 'models_count' in df_gold.columns and not df_gold['models_count'].isnull().all() else 0
    max_models = int(df_gold['models_count'].max()) if 'models_count' in df_gold.columns and not df_gold['models_count'].isnull().all() else 0

    models_range = st.sidebar.slider(
        "Plage de modèles",
        min_value=min_models,
        max_value=max_models,
        value=(min_models, max_models)
    )

    # Filtre 3 : Taille de portefeuille
    st.sidebar.subheader("Taille de portefeuille")
    portfolio_sizes = df_gold['portfolio_size'].unique().tolist() if 'portfolio_size' in df_gold.columns else []
    selected_portfolios = st.sidebar.multiselect(
        "Sélectionner les tailles",
        options=['Très Large', 'Large', 'Moyen', 'Petit', 'Très Petit'],
        default=portfolio_sizes
    )

    # Appliquer les filtres
    df_filtered = df_gold[
        (df_gold['brand_name'].isin(selected_brands)) &
        (df_gold['models_count'] >= models_range[0]) &
        (df_gold['models_count'] <= models_range[1]) &
        (df_gold['portfolio_size'].isin(selected_portfolios))
    ] if not df_gold.empty else pd.DataFrame(columns=df_gold.columns)

    # Filtrer les modèles correspondants
    df_models_filtered = df_models[df_models['brand_name'].isin(selected_brands)] if not df_models.empty and 'brand_name' in df_models.columns else pd.DataFrame(columns=df_models.columns)

    # Vérifier si des données sont disponibles
    if len(df_filtered) == 0:
        st.warning("⚠️ Aucune marque ne correspond aux filtres sélectionnés. Veuillez ajuster vos critères.")
        return

    # Afficher les KPIs
    display_kpis(df_filtered, df_gold)

    st.markdown("---")

    # Tabs pour organiser le contenu
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📊 Vue d'ensemble",
        "📈 Graphiques Avancés",
        "🔍 Détails des Modèles",
        "📉 Statistiques",
        "💾 Export"
    ])

    # TAB 1 : Vue d'ensemble
    with tab1:
        st.header("Vue d'ensemble")

        col1, col2 = st.columns([2, 1])

        with col1:
            # Graphique principal
            fig_main = create_main_chart(df_filtered)
            st.plotly_chart(fig_main, use_container_width=True)

        with col2:
            # Pie chart
            fig_pie = create_pie_chart(df_filtered)
            st.plotly_chart(fig_pie, use_container_width=True)

        # Distribution
        fig_dist = create_distribution_chart(df_filtered)
        st.plotly_chart(fig_dist, use_container_width=True)

    # TAB 2 : Graphiques avancés
    with tab2:
        st.header("Graphiques Avancés")

        graph_type = st.radio(
            "Choisir le type de visualisation",
            ["Sunburst (Hiérarchique)", "Treemap (Proportions)"],
            horizontal=True
        )

        if graph_type == "Sunburst (Hiérarchique)":
            fig_sunburst = create_sunburst(df_filtered)
            st.plotly_chart(fig_sunburst, use_container_width=True)
            st.info("💡 Cliquez sur une section pour zoomer. Cliquez au centre pour dézoomer.")
        else:
            fig_treemap = create_treemap(df_filtered)
            st.plotly_chart(fig_treemap, use_container_width=True)
            st.info("💡 La taille des rectangles représente le nombre de modèles.")

    # TAB 3 : Détails des modèles
    with tab3:
        display_models_table(df_models_filtered, df_filtered)

    # TAB 4 : Statistiques
    with tab4:
        display_detailed_stats(df_filtered)

        st.markdown("---")

        # Tableau détaillé
        st.subheader("📋 Tableau Récapitulatif")
        st.dataframe(
            df_filtered,
            use_container_width=True,
            column_config={
                "make_id": "ID",
                "brand_name": st.column_config.TextColumn("Marque", width="medium") if 'brand_name' in df_filtered.columns else "Marque",
                "models_count": st.column_config.NumberColumn("Modèles", format="%d") if 'models_count' in df_filtered.columns else "Modèles",
                "percentage": st.column_config.NumberColumn("Part (%)", format="%.2f") if 'percentage' in df_filtered.columns else "Part (%)",
                "portfolio_size": st.column_config.TextColumn("Taille", width="medium") if 'portfolio_size' in df_filtered.columns else "Taille"
            },
            hide_index=True
        )

    # TAB 5 : Export
    with tab5:
        st.header("💾 Exporter les Données")

        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Export CSV")

            # Export KPI
            csv_kpi = df_filtered.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="📥 Télécharger les KPI (CSV)",
                data=csv_kpi,
                file_name=f"kpi_marques_{datetime.now().strftime('%Y%m%d')}.csv",
                mime="text/csv"
            )

            # Export modèles
            csv_models = df_models_filtered.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="📥 Télécharger les Modèles (CSV)",
                data=csv_models,
                file_name=f"modeles_{datetime.now().strftime('%Y%m%d')}.csv",
                mime="text/csv"
            )

        with col2:
            st.subheader("Export JSON")

            # Export JSON
            json_data = df_filtered.to_json(orient='records', indent=2)
            st.download_button(
                label="📥 Télécharger les KPI (JSON)",
                data=json_data,
                file_name=f"kpi_marques_{datetime.now().strftime('%Y%m%d')}.json",
                mime="application/json"
            )

        st.markdown("---")

        # Informations sur les données
        st.subheader("ℹ️ Informations sur les Données")

        info_col1, info_col2, info_col3 = st.columns(3)

        with info_col1:
            st.metric("Données filtrées", f"{len(df_filtered)}/{len(df_gold)} marques")

        with info_col2:
            st.metric("Modèles filtrés", f"{len(df_models_filtered)}/{len(df_models)}")

        with info_col3:
            st.metric("Dernière mise à jour", datetime.now().strftime("%Y-%m-%d %H:%M"))

    # Footer
    st.markdown("---")
    st.markdown(
        """
        <div style='text-align: center; color: gray;'>
        <p>Architecture Médaillon (Bronze/Silver/Gold) |
        Source : API NHTSA vPIC</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    # Sidebar - Informations
    st.sidebar.markdown("---")
    st.sidebar.subheader("ℹ️ À propos")
    st.sidebar.info(
        """
        **Dashboard Automobile de Prestige**

        Ce dashboard analyse les données de 15 marques
        automobiles de luxe extraites de l'API NHTSA vPIC.

        **Fonctionnalités :**
        - Filtres dynamiques
        - Graphiques interactifs
        - Export de données
        - Recherche avancée

        **Architecture :**
        Bronze → Silver → Gold
        """
    )

    st.sidebar.markdown("---")
    st.sidebar.markdown("**Raccourcis clavier :**")
    st.sidebar.code("R : Rafraîchir\nF : Plein écran")


# Point d'entrée
if __name__ == "__main__":
    main()
