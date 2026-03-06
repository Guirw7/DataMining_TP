"""
Étape 10 : Data Visualisation
==============================

Génération de graphiques (Matplotlib/Seaborn) à partir de la couche Gold :
- Graphique 1 : Barplot horizontal - Nombre de modèles par marque
- Graphique 2 : Pie chart - Distribution des parts de marché
- Graphique 3 : Barplot catégorisé - Par taille de portefeuille

Source : Vue V_MODELS_PER_BRAND (Couche Gold)
"""

import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path


# Configuration
DB_NAME = "automotive_data.db"
OUTPUT_DIR = "gold/visualizations"

# Style Seaborn
sns.set_theme(style="whitegrid", palette="husl")
plt.rcParams['figure.figsize'] = (14, 8)
plt.rcParams['font.size'] = 10


def load_gold_data():
    """
    Charge les données depuis la couche Gold

    Returns:
        DataFrame avec les données Gold
    """

    print("=" * 80)
    print("CHARGEMENT DES DONNÉES GOLD")
    print("=" * 80)

    conn = sqlite3.connect(DB_NAME)

    query = """
    SELECT
        make_id,
        brand_name,
        models_count,
        percentage,
        portfolio_size
    FROM V_MODELS_PER_BRAND
    ORDER BY models_count DESC;
    """

    df_gold = pd.read_sql_query(query, conn)
    conn.close()

    print(f"\n✓ {len(df_gold)} marques chargées depuis V_MODELS_PER_BRAND")
    print(f"✓ Total modèles : {df_gold['models_count'].sum()}")

    return df_gold


def create_horizontal_barplot(df_gold: pd.DataFrame):
    """
    Graphique 1 : Barplot horizontal - Nombre de modèles par marque

    Args:
        df_gold: DataFrame Gold
    """

    print("\n" + "=" * 80)
    print("GRAPHIQUE 1 : Barplot Horizontal - Modèles par Marque")
    print("=" * 80)

    fig, ax = plt.subplots(figsize=(12, 10))

    # Palette de couleurs dégradée
    colors = sns.color_palette("rocket_r", n_colors=len(df_gold))

    # Créer le barplot horizontal
    bars = ax.barh(df_gold['brand_name'], df_gold['models_count'], color=colors)

    # Ajouter les valeurs sur les barres
    for i, (count, pct) in enumerate(zip(df_gold['models_count'], df_gold['percentage'])):
        ax.text(count + 5, i, f"{count} ({pct:.1f}%)",
                va='center', ha='left', fontsize=9, fontweight='bold')

    # Ligne de moyenne
    mean_models = df_gold['models_count'].mean()
    ax.axvline(mean_models, color='red', linestyle='--', linewidth=2,
               label=f'Moyenne: {mean_models:.1f}')

    # Personnalisation
    ax.set_xlabel('Nombre de Modèles', fontsize=12, fontweight='bold')
    ax.set_ylabel('Marque', fontsize=12, fontweight='bold')
    ax.set_title('Nombre de Modèles par Marque de Prestige\n(Source: API NHTSA vPIC)',
                 fontsize=14, fontweight='bold', pad=20)
    ax.legend(loc='lower right', fontsize=10)
    ax.grid(axis='x', alpha=0.3)

    # Inverser l'axe Y pour avoir le top en haut
    ax.invert_yaxis()

    plt.tight_layout()

    # Sauvegarder
    output_path = f"{OUTPUT_DIR}/01_models_per_brand_barplot.png"
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    print(f"\n✓ Graphique sauvegardé : {output_path}")

    plt.close()


def create_pie_chart(df_gold: pd.DataFrame):
    """
    Graphique 2 : Pie chart - Distribution des parts de marché

    Args:
        df_gold: DataFrame Gold
    """

    print("\n" + "=" * 80)
    print("GRAPHIQUE 2 : Pie Chart - Distribution des Parts de Marché")
    print("=" * 80)

    # Séparer BMW (dominant) des autres
    df_bmw = df_gold[df_gold['brand_name'] == 'BMW']
    df_others = df_gold[df_gold['brand_name'] != 'BMW'].copy()

    # Grouper les petites marques (<2%)
    df_major = df_others[df_others['percentage'] >= 2.0]
    df_minor = df_others[df_others['percentage'] < 2.0]

    # Créer la liste finale pour le pie chart
    labels = []
    sizes = []
    colors_list = []

    # Palette de couleurs
    colors = sns.color_palette("Set3", n_colors=len(df_major) + 2)

    # BMW
    labels.append('BMW')
    sizes.append(df_bmw['models_count'].values[0])
    colors_list.append(colors[0])

    # Marques majeures
    for i, (_, row) in enumerate(df_major.iterrows(), start=1):
        labels.append(row['brand_name'])
        sizes.append(row['models_count'])
        colors_list.append(colors[i])

    # Autres (groupées)
    if len(df_minor) > 0:
        labels.append(f'Autres ({len(df_minor)} marques)')
        sizes.append(df_minor['models_count'].sum())
        colors_list.append('#CCCCCC')

    # Créer le pie chart
    fig, ax = plt.subplots(figsize=(12, 8))

    wedges, texts, autotexts = ax.pie(
        sizes,
        labels=labels,
        autopct='%1.1f%%',
        startangle=90,
        colors=colors_list,
        explode=[0.1] + [0] * (len(sizes) - 1),  # Exploser BMW
        shadow=True
    )

    # Personnaliser les textes
    for text in texts:
        text.set_fontsize(11)
        text.set_fontweight('bold')

    for autotext in autotexts:
        autotext.set_color('white')
        autotext.set_fontsize(10)
        autotext.set_fontweight('bold')

    ax.set_title('Distribution des Parts de Marché\n(Nombre de Modèles par Marque)',
                 fontsize=14, fontweight='bold', pad=20)

    plt.tight_layout()

    # Sauvegarder
    output_path = f"{OUTPUT_DIR}/02_market_share_piechart.png"
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    print(f"\n✓ Graphique sauvegardé : {output_path}")

    plt.close()


def create_portfolio_barplot(df_gold: pd.DataFrame):
    """
    Graphique 3 : Barplot catégorisé - Par taille de portefeuille

    Args:
        df_gold: DataFrame Gold
    """

    print("\n" + "=" * 80)
    print("GRAPHIQUE 3 : Barplot Catégorisé - Par Taille de Portefeuille")
    print("=" * 80)

    # Définir l'ordre des catégories
    portfolio_order = ['Très Large', 'Large', 'Moyen', 'Petit', 'Très Petit']

    fig, ax = plt.subplots(figsize=(14, 8))

    # Créer le barplot groupé
    x_pos = 0
    x_ticks = []
    x_labels = []

    for portfolio_size in portfolio_order:
        df_cat = df_gold[df_gold['portfolio_size'] == portfolio_size]

        if len(df_cat) == 0:
            continue

        # Couleur par catégorie
        if portfolio_size == 'Très Large':
            color = '#1f77b4'
        elif portfolio_size == 'Large':
            color = '#ff7f0e'
        elif portfolio_size == 'Moyen':
            color = '#2ca02c'
        elif portfolio_size == 'Petit':
            color = '#d62728'
        else:  # Très Petit
            color = '#9467bd'

        # Plot les barres pour cette catégorie
        x_positions = range(x_pos, x_pos + len(df_cat))

        bars = ax.bar(
            x_positions,
            df_cat['models_count'],
            color=color,
            alpha=0.8,
            label=portfolio_size
        )

        # Ajouter les labels de marques
        for i, (x, brand) in enumerate(zip(x_positions, df_cat['brand_name'])):
            x_ticks.append(x)
            x_labels.append(brand)

            # Ajouter le nombre sur la barre
            height = df_cat.iloc[i]['models_count']
            ax.text(x, height + 5, str(height),
                    ha='center', va='bottom', fontsize=9, fontweight='bold')

        x_pos += len(df_cat) + 1  # Espace entre groupes

    # Personnalisation
    ax.set_xticks(x_ticks)
    ax.set_xticklabels(x_labels, rotation=45, ha='right')
    ax.set_xlabel('Marque', fontsize=12, fontweight='bold')
    ax.set_ylabel('Nombre de Modèles', fontsize=12, fontweight='bold')
    ax.set_title('Nombre de Modèles par Marque (Groupé par Taille de Portefeuille)\n(Source: API NHTSA vPIC)',
                 fontsize=14, fontweight='bold', pad=20)
    ax.legend(title='Taille de Portefeuille', loc='upper right', fontsize=10)
    ax.grid(axis='y', alpha=0.3)

    plt.tight_layout()

    # Sauvegarder
    output_path = f"{OUTPUT_DIR}/03_portfolio_size_barplot.png"
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    print(f"\n✓ Graphique sauvegardé : {output_path}")

    plt.close()


def create_summary_dashboard(df_gold: pd.DataFrame):
    """
    Graphique 4 : Dashboard récapitulatif

    Args:
        df_gold: DataFrame Gold
    """

    print("\n" + "=" * 80)
    print("GRAPHIQUE 4 : Dashboard Récapitulatif")
    print("=" * 80)

    fig = plt.figure(figsize=(16, 10))
    gs = fig.add_gridspec(2, 2, hspace=0.3, wspace=0.3)

    # Subplot 1 : Top 10 marques (barplot)
    ax1 = fig.add_subplot(gs[0, 0])
    top10 = df_gold.head(10)
    colors1 = sns.color_palette("viridis", n_colors=len(top10))
    ax1.barh(range(len(top10)), top10['models_count'], color=colors1)
    ax1.set_yticks(range(len(top10)))
    ax1.set_yticklabels(top10['brand_name'])
    ax1.invert_yaxis()
    ax1.set_xlabel('Nombre de Modèles')
    ax1.set_title('Top 10 des Marques', fontweight='bold')
    ax1.grid(axis='x', alpha=0.3)

    # Subplot 2 : Distribution par taille de portefeuille (countplot)
    ax2 = fig.add_subplot(gs[0, 1])
    portfolio_counts = df_gold['portfolio_size'].value_counts()
    colors2 = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd']
    ax2.bar(range(len(portfolio_counts)), portfolio_counts.values, color=colors2[:len(portfolio_counts)])
    ax2.set_xticks(range(len(portfolio_counts)))
    ax2.set_xticklabels(portfolio_counts.index, rotation=45, ha='right')
    ax2.set_ylabel('Nombre de Marques')
    ax2.set_title('Distribution par Taille de Portefeuille', fontweight='bold')
    ax2.grid(axis='y', alpha=0.3)

    # Subplot 3 : Boxplot de la distribution
    ax3 = fig.add_subplot(gs[1, 0])
    ax3.boxplot([df_gold['models_count']], vert=True, patch_artist=True,
                boxprops=dict(facecolor='lightblue', alpha=0.7))
    ax3.set_ylabel('Nombre de Modèles')
    ax3.set_xticklabels(['Toutes marques'])
    ax3.set_title('Distribution du Nombre de Modèles', fontweight='bold')
    ax3.grid(axis='y', alpha=0.3)

    # Ajouter des statistiques
    stats_text = f"Moyenne: {df_gold['models_count'].mean():.1f}\n"
    stats_text += f"Médiane: {df_gold['models_count'].median():.0f}\n"
    stats_text += f"Écart-type: {df_gold['models_count'].std():.1f}"
    ax3.text(0.5, df_gold['models_count'].max() * 0.8, stats_text,
             ha='left', va='top', fontsize=10, bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))

    # Subplot 4 : Texte récapitulatif
    ax4 = fig.add_subplot(gs[1, 1])
    ax4.axis('off')

    summary_text = "RÉSUMÉ ANALYTIQUE\n\n"
    summary_text += f"Total de marques analysées : {len(df_gold)}\n"
    summary_text += f"Total de modèles : {df_gold['models_count'].sum()}\n\n"

    summary_text += "TOP 3 MARQUES :\n"
    for i, row in df_gold.head(3).iterrows():
        summary_text += f"  {i+1}. {row['brand_name']}: {row['models_count']} modèles ({row['percentage']:.1f}%)\n"

    summary_text += "\nBOTTOM 3 MARQUES :\n"
    for i, row in df_gold.tail(3).iterrows():
        summary_text += f"  • {row['brand_name']}: {row['models_count']} modèles\n"

    summary_text += f"\nSource : API NHTSA vPIC\n"
    summary_text += f"Architecture : Médaillon (Bronze/Silver/Gold)\n"
    summary_text += f"KPI : Volume de modèles par marque"

    ax4.text(0.1, 0.9, summary_text, transform=ax4.transAxes,
             fontsize=11, verticalalignment='top', fontfamily='monospace',
             bbox=dict(boxstyle='round', facecolor='aliceblue', alpha=0.8))

    # Titre global
    fig.suptitle('Dashboard Analytique - Marques Automobiles de Prestige',
                 fontsize=16, fontweight='bold', y=0.98)

    plt.tight_layout()

    # Sauvegarder
    output_path = f"{OUTPUT_DIR}/04_dashboard_summary.png"
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    print(f"\n✓ Dashboard sauvegardé : {output_path}")

    plt.close()


def main():
    """Point d'entrée principal"""

    print("=" * 80)
    print("ÉTAPE 10 : DATA VISUALISATION")
    print("=" * 80)
    print()

    # Créer le dossier de sortie
    Path(OUTPUT_DIR).mkdir(parents=True, exist_ok=True)
    print(f"✓ Dossier de sortie : {OUTPUT_DIR}\n")

    # Charger les données Gold
    df_gold = load_gold_data()

    # Créer les graphiques
    create_horizontal_barplot(df_gold)
    create_pie_chart(df_gold)
    create_portfolio_barplot(df_gold)
    create_summary_dashboard(df_gold)

    # Résumé
    print("\n" + "=" * 80)
    print("RÉSUMÉ DES VISUALISATIONS")
    print("=" * 80)

    print(f"\n✓ 4 graphiques générés dans {OUTPUT_DIR}/")
    print("\nFichiers créés :")
    print("  1. 01_models_per_brand_barplot.png - Barplot horizontal")
    print("  2. 02_market_share_piechart.png - Pie chart des parts")
    print("  3. 03_portfolio_size_barplot.png - Barplot catégorisé")
    print("  4. 04_dashboard_summary.png - Dashboard récapitulatif")

    print("\n" + "=" * 80)
    print("✓ ÉTAPE 10 TERMINÉE - VISUALISATIONS COMPLÈTES")
    print("=" * 80)


if __name__ == "__main__":
    main()
