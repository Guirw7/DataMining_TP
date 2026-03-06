"""
Génération du PowerPoint de présentation DataMining TP
Architecture Médaillon - Marques Automobiles de Prestige
"""

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt
import copy

# ─── Palette couleurs ────────────────────────────────────────────────────────
DARK_BG    = RGBColor(0x1A, 0x1A, 0x2E)   # fond foncé bleu-marine
ACCENT     = RGBColor(0xE6, 0xB8, 0x00)   # or (accent)
SILVER_C   = RGBColor(0xC0, 0xC0, 0xC8)  # argenté
BRONZE_C   = RGBColor(0xCD, 0x7F, 0x32)   # bronze
GOLD_C     = RGBColor(0xFF, 0xD7, 0x00)   # gold
WHITE      = RGBColor(0xFF, 0xFF, 0xFF)
LIGHT_GREY = RGBColor(0xDD, 0xDD, 0xDD)
MID_GREY   = RGBColor(0x88, 0x88, 0x99)
BLUE_ACC   = RGBColor(0x4A, 0x9F, 0xFF)   # bleu clair accent

prs = Presentation()
prs.slide_width  = Inches(13.33)
prs.slide_height = Inches(7.5)

BLANK = prs.slide_layouts[6]   # layout vide


# ─── Helpers ─────────────────────────────────────────────────────────────────

def add_rect(slide, l, t, w, h, fill=None, line_color=None, line_width=Pt(0)):
    shape = slide.shapes.add_shape(1, Inches(l), Inches(t), Inches(w), Inches(h))
    shape.line.width = line_width
    if fill:
        shape.fill.solid()
        shape.fill.fore_color.rgb = fill
    else:
        shape.fill.background()
    if line_color:
        shape.line.color.rgb = line_color
        shape.line.width = line_width if line_width else Pt(1)
    else:
        shape.line.fill.background()
    return shape


def add_text(slide, text, l, t, w, h,
             size=18, bold=False, color=WHITE,
             align=PP_ALIGN.LEFT, italic=False, wrap=True):
    txBox = slide.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h))
    txBox.word_wrap = wrap
    tf = txBox.text_frame
    tf.word_wrap = wrap
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color
    return txBox


def add_bg(slide, color=DARK_BG):
    add_rect(slide, 0, 0, 13.33, 7.5, fill=color)


def add_accent_bar(slide, y=0.55, color=ACCENT):
    add_rect(slide, 0.5, y, 12.33, 0.04, fill=color)


def slide_title(slide, title, subtitle=None, title_y=0.22):
    add_text(slide, title, 0.5, title_y, 12.33, 0.65,
             size=34, bold=True, color=ACCENT, align=PP_ALIGN.LEFT)
    add_accent_bar(slide, y=title_y + 0.65)
    if subtitle:
        add_text(slide, subtitle, 0.5, title_y + 0.72, 12.33, 0.45,
                 size=16, color=MID_GREY, italic=True)


# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 1  –  Titre principal
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
add_bg(s)

# Bande déco en haut
add_rect(s, 0, 0, 13.33, 1.2, fill=RGBColor(0x10, 0x10, 0x20))
# Barre or
add_rect(s, 0, 1.2, 13.33, 0.06, fill=ACCENT)

# Titre principal
add_text(s, "Pipeline Data Engineering", 0.6, 1.45, 12.1, 0.9,
         size=44, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
add_text(s, "Architecture Médaillon — Marques Automobiles de Prestige",
         0.6, 2.35, 12.1, 0.6,
         size=22, bold=False, color=ACCENT, align=PP_ALIGN.CENTER)

# Ligne séparatrice
add_rect(s, 2.5, 3.1, 8.33, 0.04, fill=SILVER_C)

# Infos
add_text(s, "Cours : Data Mining — Nicolas Jaume  |  ESGI  |  2026",
         0.6, 3.25, 12.1, 0.5,
         size=15, color=LIGHT_GREY, align=PP_ALIGN.CENTER)
add_text(s, "Présentation réalisée en binôme",
         0.6, 3.75, 12.1, 0.45,
         size=14, color=MID_GREY, align=PP_ALIGN.CENTER, italic=True)

# Badges Bronze / Silver / Gold
badge_data = [
    ("BRONZE", BRONZE_C, 2.8),
    ("SILVER", SILVER_C, 5.37),
    ("GOLD",   GOLD_C,   7.94),
]
for label, col, lx in badge_data:
    add_rect(s, lx, 4.5, 2.2, 0.75, fill=col)
    add_text(s, label, lx, 4.52, 2.2, 0.72,
             size=20, bold=True, color=DARK_BG, align=PP_ALIGN.CENTER)

add_text(s, "Couche Bronze    →    Couche Silver    →    Couche Gold",
         1.0, 5.4, 11.33, 0.5,
         size=13, color=MID_GREY, align=PP_ALIGN.CENTER, italic=True)

# Pied de page
add_rect(s, 0, 7.1, 13.33, 0.4, fill=RGBColor(0x10, 0x10, 0x20))
add_text(s, "Data Mining TP  |  ESGI  |  2026", 0.5, 7.12, 12.33, 0.32,
         size=11, color=MID_GREY, align=PP_ALIGN.CENTER)


# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 2  –  Plan / Sommaire
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
add_bg(s)
slide_title(s, "Plan de la présentation")

items = [
    ("01", "Problématique",       "Quel défi avons-nous relevé ?"),
    ("02", "Solution mise en œuvre", "Architecture Médaillon & Pipeline"),
    ("03", "Démonstration technique", "Les 10 étapes du TP"),
    ("04", "Résultats & Insights", "Données, KPI, Visualisations"),
    ("05", "Réponse à la problématique", "Conclusions & apports"),
]
for i, (num, title, sub) in enumerate(items):
    y = 1.35 + i * 1.15
    add_rect(s, 0.5, y, 0.7, 0.85, fill=ACCENT)
    add_text(s, num, 0.5, y + 0.05, 0.7, 0.75,
             size=22, bold=True, color=DARK_BG, align=PP_ALIGN.CENTER)
    add_text(s, title, 1.35, y + 0.02, 5.5, 0.45,
             size=18, bold=True, color=WHITE)
    add_text(s, sub, 1.35, y + 0.42, 10.5, 0.38,
             size=13, color=MID_GREY, italic=True)

add_rect(s, 0, 7.1, 13.33, 0.4, fill=RGBColor(0x10, 0x10, 0x20))
add_text(s, "Data Mining TP  |  ESGI  |  2026", 0.5, 7.12, 12.33, 0.32,
         size=11, color=MID_GREY, align=PP_ALIGN.CENTER)


# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 3  –  Problématique
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
add_bg(s)
slide_title(s, "Problématique", "Quel défi avons-nous relevé ?")

# Bloc question centrale
add_rect(s, 0.5, 1.4, 12.33, 1.15, fill=RGBColor(0x24, 0x24, 0x40),
         line_color=ACCENT, line_width=Pt(2))
add_text(s,
         "Comment construire un pipeline de données structuré et fiable pour extraire,\n"
         "nettoyer et analyser les données de l'API NHTSA vPIC sur les marques automobiles de prestige ?",
         0.65, 1.5, 12.0, 1.0,
         size=16, bold=True, color=WHITE, align=PP_ALIGN.CENTER)

# Contraintes
constraints = [
    ("Source unique", "API REST publique NHTSA vPIC, sans authentification"),
    ("Données hétérogènes", "Format JSON brut, typage inconsistant, doublons potentiels"),
    ("Traçabilité requise", "Immuabilité des données brutes — \"Le brut est sacré\""),
    ("Analyse métier", "Produire des KPI exploitables sur le portefeuille de modèles"),
    ("Qualité garantie", "100 % d'intégrité référentielle & déduplication complète"),
]
add_text(s, "Contraintes identifiées :", 0.5, 2.7, 5.0, 0.4,
         size=14, bold=True, color=ACCENT)
for i, (titre, detail) in enumerate(constraints):
    y = 3.15 + i * 0.72
    add_rect(s, 0.5, y, 0.05, 0.4, fill=ACCENT)
    add_text(s, f"{titre} :", 0.7, y, 2.8, 0.4, size=13, bold=True, color=ACCENT)
    add_text(s, detail, 3.55, y, 9.2, 0.4, size=13, color=LIGHT_GREY)

add_rect(s, 0, 7.1, 13.33, 0.4, fill=RGBColor(0x10, 0x10, 0x20))
add_text(s, "Data Mining TP  |  ESGI  |  2026", 0.5, 7.12, 12.33, 0.32,
         size=11, color=MID_GREY, align=PP_ALIGN.CENTER)


# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 4  –  Solution : Architecture Médaillon (vue d'ensemble)
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
add_bg(s)
slide_title(s, "Notre solution : Architecture Médaillon",
            "Bronze  →  Silver  →  Gold")

layers = [
    ("BRONZE", BRONZE_C, 0.55,
     "Données brutes",
     ["Extraction API NHTSA vPIC", "15 fichiers JSON immuables",
      "569 modèles extraits", "Arborescence : bronze/source=nhtsa/endpoint=getmodels/"]),
    ("SILVER", SILVER_C, 4.75,
     "Données nettoyées",
     ["Nettoyage & normalisation", "Base SQLite – 2 tables", "Typage strict, MAJUSCULES",
      "0 doublon · 0 orphelin"]),
    ("GOLD", GOLD_C, 8.95,
     "Données agrégées",
     ["KPI métiers (GROUP BY)", "Vue SQL + table matérialisée",
      "Export CSV · 4 graphiques", "Dashboard Matplotlib/Seaborn"]),
]

for label, col, lx, sub, bullets in layers:
    add_rect(s, lx, 1.35, 3.8, 0.6, fill=col)
    add_text(s, label, lx, 1.37, 3.8, 0.58,
             size=22, bold=True, color=DARK_BG, align=PP_ALIGN.CENTER)
    add_rect(s, lx, 1.95, 3.8, 0.32, fill=RGBColor(0x28, 0x28, 0x3A))
    add_text(s, sub, lx, 1.97, 3.8, 0.30,
             size=12, italic=True, color=MID_GREY, align=PP_ALIGN.CENTER)
    add_rect(s, lx, 2.27, 3.8, 4.3, fill=RGBColor(0x20, 0x20, 0x34),
             line_color=col, line_width=Pt(1))
    for j, b in enumerate(bullets):
        add_text(s, f"• {b}", lx + 0.12, 2.38 + j * 0.88, 3.56, 0.75,
                 size=13, color=LIGHT_GREY)

# Flèches entre couches
for ax in [4.46, 8.66]:
    add_text(s, "→", ax - 0.05, 2.9, 0.35, 0.5,
             size=26, bold=True, color=ACCENT, align=PP_ALIGN.CENTER)

add_rect(s, 0, 7.1, 13.33, 0.4, fill=RGBColor(0x10, 0x10, 0x20))
add_text(s, "Data Mining TP  |  ESGI  |  2026", 0.5, 7.12, 12.33, 0.32,
         size=11, color=MID_GREY, align=PP_ALIGN.CENTER)


# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 5  –  Les 10 étapes du TP
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
add_bg(s)
slide_title(s, "Les 10 étapes du TP", "Chaque étape = un script Python dédié")

steps_left = [
    ("01", "Analyse de la documentation API", BRONZE_C),
    ("02", "Modélisation MCD (Mocodo)",        BRONZE_C),
    ("03", "Couche Bronze — Extraction JSON",  BRONZE_C),
    ("04", "Nettoyage / Normalisation",        BRONZE_C),
    ("05", "Création de la base de données",   SILVER_C),
]
steps_right = [
    ("06", "Modèle de données Silver (3NF)",   SILVER_C),
    ("07", "Chargement couche Silver",          SILVER_C),
    ("08", "Besoins métiers – KPI Gold",        GOLD_C),
    ("09", "Couche Gold – Agrégation SQL",      GOLD_C),
    ("10", "Data Visualisation",                GOLD_C),
]

for i, (num, label, col) in enumerate(steps_left):
    y = 1.35 + i * 1.1
    add_rect(s, 0.5, y, 0.55, 0.7, fill=col)
    add_text(s, num, 0.5, y + 0.06, 0.55, 0.58,
             size=16, bold=True, color=DARK_BG, align=PP_ALIGN.CENTER)
    add_text(s, label, 1.15, y + 0.1, 5.4, 0.52, size=14, color=WHITE)

for i, (num, label, col) in enumerate(steps_right):
    y = 1.35 + i * 1.1
    add_rect(s, 6.9, y, 0.55, 0.7, fill=col)
    add_text(s, num, 6.9, y + 0.06, 0.55, 0.58,
             size=16, bold=True, color=DARK_BG, align=PP_ALIGN.CENTER)
    add_text(s, label, 7.55, y + 0.1, 5.2, 0.52, size=14, color=WHITE)

# Séparateur vertical
add_rect(s, 6.6, 1.35, 0.04, 5.4, fill=MID_GREY)

# Légende couleurs
for lx, col, label in [(0.5, BRONZE_C, "Bronze"), (2.2, SILVER_C, "Silver"), (3.9, GOLD_C, "Gold")]:
    add_rect(s, lx, 6.85, 0.25, 0.18, fill=col)
    add_text(s, f"= {label}", lx + 0.3, 6.82, 1.3, 0.25, size=11, color=MID_GREY)

add_rect(s, 0, 7.1, 13.33, 0.4, fill=RGBColor(0x10, 0x10, 0x20))
add_text(s, "Data Mining TP  |  ESGI  |  2026", 0.5, 7.12, 12.33, 0.32,
         size=11, color=MID_GREY, align=PP_ALIGN.CENTER)


# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 6  –  Détail technique : Bronze → Silver
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
add_bg(s)
slide_title(s, "Détail technique — Bronze vers Silver",
            "Extraction API · Nettoyage · Modélisation relationnelle")

# Bloc API
add_rect(s, 0.5, 1.3, 5.7, 2.6, fill=RGBColor(0x20, 0x18, 0x10),
         line_color=BRONZE_C, line_width=Pt(1.5))
add_text(s, "COUCHE BRONZE", 0.5, 1.3, 5.7, 0.45,
         size=14, bold=True, color=BRONZE_C, align=PP_ALIGN.CENTER)
bronze_pts = [
    "API : NHTSA vPIC (GetModelsForMakeId)",
    "Endpoint : /vehicles/GetModelsForMakeId/{id}?format=json",
    "15 requêtes HTTP GET — 1 par marque",
    "Stockage JSON brut immuable",
    "Manifeste d'extraction (_manifest.json)",
    "100 % de succès — 0 erreur",
]
for j, pt in enumerate(bronze_pts):
    add_text(s, f"• {pt}", 0.65, 1.78 + j * 0.35, 5.4, 0.33, size=12, color=LIGHT_GREY)

# Flèche
add_text(s, "→", 6.3, 2.35, 0.6, 0.6,
         size=30, bold=True, color=ACCENT, align=PP_ALIGN.CENTER)
add_text(s, "Nettoyage\n& Normalisation", 6.15, 2.9, 0.9, 0.7,
         size=9, color=MID_GREY, align=PP_ALIGN.CENTER)

# Bloc Silver
add_rect(s, 7.1, 1.3, 5.72, 2.6, fill=RGBColor(0x18, 0x18, 0x28),
         line_color=SILVER_C, line_width=Pt(1.5))
add_text(s, "COUCHE SILVER", 7.1, 1.3, 5.72, 0.45,
         size=14, bold=True, color=SILVER_C, align=PP_ALIGN.CENTER)
silver_pts = [
    "Typage strict : IDs → INTEGER",
    "Normalisation : make_name → MAJUSCULES",
    "Déduplication sur (model_name, make_id)",
    "Trimming des espaces superflus",
    "Table MARQUE (15 lignes) + MODELE (569 lignes)",
    "Schéma 3NF · FK · UNIQUE · CHECK",
]
for j, pt in enumerate(silver_pts):
    add_text(s, f"• {pt}", 7.25, 1.78 + j * 0.35, 5.5, 0.33, size=12, color=LIGHT_GREY)

# MCD simplifié
add_rect(s, 0.5, 4.05, 12.33, 2.65, fill=RGBColor(0x18, 0x18, 0x28),
         line_color=MID_GREY, line_width=Pt(1))
add_text(s, "MCD & Schéma Relationnel", 0.65, 4.1, 5.0, 0.38,
         size=13, bold=True, color=ACCENT)

mcd_lines = [
    "MARQUE( make_id INT PK,  make_name VARCHAR NOT NULL UNIQUE )",
    "MODELE( model_id INT PK,  model_name VARCHAR NOT NULL,  make_id INT FK → MARQUE )",
    "Relation :  MARQUE  1 ──────────────── N  MODELE",
    "Contraintes : CASCADE ON DELETE · CHECK (id > 0) · UNIQUE(model_name, make_id)",
]
for j, line in enumerate(mcd_lines):
    col = GOLD_C if j == 2 else LIGHT_GREY
    add_text(s, line, 0.65, 4.52 + j * 0.52, 12.0, 0.48, size=12.5, color=col)

add_rect(s, 0, 7.1, 13.33, 0.4, fill=RGBColor(0x10, 0x10, 0x20))
add_text(s, "Data Mining TP  |  ESGI  |  2026", 0.5, 7.12, 12.33, 0.32,
         size=11, color=MID_GREY, align=PP_ALIGN.CENTER)


# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 7  –  Couche Gold & KPI
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
add_bg(s)
slide_title(s, "Couche Gold — KPI Métiers",
            "Agrégation SQL · Vue matérialisée · Export CSV")

# Bloc SQL
add_rect(s, 0.5, 1.3, 6.5, 2.55, fill=RGBColor(0x10, 0x10, 0x1E),
         line_color=GOLD_C, line_width=Pt(1.5))
add_text(s, "Vue SQL — V_MODELS_PER_BRAND", 0.65, 1.32, 6.2, 0.4,
         size=13, bold=True, color=GOLD_C)
sql_code = [
    "SELECT mk.make_name       AS brand_name,",
    "       COUNT(m.model_id)  AS models_count,",
    "       ROUND(COUNT(*)*100.0/",
    "         (SELECT COUNT(*) FROM MODELE),2) AS percentage",
    "FROM MARQUE mk",
    "JOIN MODELE m ON mk.make_id = m.make_id",
    "GROUP BY mk.make_id",
    "ORDER BY models_count DESC;",
]
for j, line in enumerate(sql_code):
    add_text(s, line, 0.65, 1.75 + j * 0.265, 6.2, 0.28,
             size=11.5, color=BLUE_ACC if line.startswith("SELECT") or line.startswith("FROM") or
             line.startswith("JOIN") or line.startswith("GROUP") or line.startswith("ORDER")
             else LIGHT_GREY)

# Tableau KPI (Top 5 + bas)
add_rect(s, 7.2, 1.3, 5.6, 2.55, fill=RGBColor(0x10, 0x10, 0x1E),
         line_color=GOLD_C, line_width=Pt(1.5))
add_text(s, "Top KPI par marque", 7.35, 1.32, 5.3, 0.4,
         size=13, bold=True, color=GOLD_C)

headers = ["Marque", "Modèles", "%"]
col_x = [7.35, 10.3, 11.55]
col_w = [2.9, 1.2, 1.2]
add_rect(s, 7.2, 1.72, 5.6, 0.32, fill=RGBColor(0x30, 0x28, 0x00))
for h, cx, cw in zip(headers, col_x, col_w):
    add_text(s, h, cx, 1.74, cw, 0.28, size=12, bold=True, color=GOLD_C)

kpi_data = [
    ("BMW",           "258", "45.34%", ACCENT),
    ("Mercedes-Benz", "60",  "10.54%", WHITE),
    ("Ferrari",       "60",  "10.54%", WHITE),
    ("Audi",          "55",   "9.67%", WHITE),
    ("Lotus",         "19",   "3.34%", WHITE),
    ("...",           "...",  "...",   MID_GREY),
    ("Pagani",        "2",    "0.35%", MID_GREY),
]
for i, (name, cnt, pct, col) in enumerate(kpi_data):
    ry = 2.04 + i * 0.265
    if i % 2 == 0:
        add_rect(s, 7.2, ry, 5.6, 0.265, fill=RGBColor(0x18, 0x18, 0x2A))
    for val, cx, cw in zip([name, cnt, pct], col_x, col_w):
        add_text(s, val, cx, ry + 0.02, cw, 0.25, size=11.5, color=col)

# Stats globales
add_rect(s, 0.5, 3.95, 12.33, 2.75, fill=RGBColor(0x18, 0x14, 0x00),
         line_color=ACCENT, line_width=Pt(1))
add_text(s, "Statistiques globales", 0.65, 3.97, 5.0, 0.38,
         size=13, bold=True, color=ACCENT)
stats = [
    ("15", "marques analysées", 0.65),
    ("569", "modèles extraits", 3.45),
    ("45.34%", "BMW (1er)", 6.25),
    ("0.35%", "Pagani (dernier)", 9.05),
]
for val, lbl, lx in stats:
    add_text(s, val, lx, 4.42, 2.5, 0.6, size=26, bold=True, color=GOLD_C, align=PP_ALIGN.CENTER)
    add_text(s, lbl, lx, 4.98, 2.5, 0.38, size=12, color=LIGHT_GREY, align=PP_ALIGN.CENTER)

add_text(s, "Moyenne : 37.9 modèles/marque  ·  Médiane : 15  ·  Écart-type : 63.93",
         0.65, 5.55, 12.0, 0.38, size=13, color=MID_GREY, align=PP_ALIGN.CENTER, italic=True)

add_rect(s, 0, 7.1, 13.33, 0.4, fill=RGBColor(0x10, 0x10, 0x20))
add_text(s, "Data Mining TP  |  ESGI  |  2026", 0.5, 7.12, 12.33, 0.32,
         size=11, color=MID_GREY, align=PP_ALIGN.CENTER)


# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 8  –  Résultats & Visualisations
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
add_bg(s)
slide_title(s, "Résultats & Visualisations",
            "4 graphiques professionnels — Matplotlib / Seaborn")

viz_items = [
    ("01", "Barplot horizontal", "Nombre de modèles par marque (trié)", BRONZE_C),
    ("02", "Pie chart", "Parts de marché par marque (% du total)", SILVER_C),
    ("03", "Barplot catégorisé", "Taille de portefeuille (Très Large → Très Petit)", GOLD_C),
    ("04", "Dashboard", "Récapitulatif global — 4 vues combinées", BLUE_ACC),
]
for i, (num, title, desc, col) in enumerate(viz_items):
    lx = 0.4 + (i % 2) * 6.4
    ty = 1.35 + (i // 2) * 2.8
    add_rect(s, lx, ty, 6.3, 2.55, fill=RGBColor(0x18, 0x18, 0x28),
             line_color=col, line_width=Pt(1.5))
    add_rect(s, lx, ty, 0.65, 2.55, fill=col)
    add_text(s, num, lx, ty + 0.9, 0.65, 0.75,
             size=18, bold=True, color=DARK_BG, align=PP_ALIGN.CENTER)
    add_text(s, title, lx + 0.75, ty + 0.2, 5.45, 0.5,
             size=16, bold=True, color=WHITE)
    add_text(s, desc, lx + 0.75, ty + 0.75, 5.45, 0.6,
             size=13, color=LIGHT_GREY, italic=True)
    add_text(s, f"gold/visualizations/0{num}_*.png",
             lx + 0.75, ty + 1.42, 5.45, 0.38,
             size=11, color=MID_GREY)

# Note résolution
add_rect(s, 0.4, 6.95, 12.53, 0.42, fill=RGBColor(0x10, 0x10, 0x20))
add_text(s, "Tous les graphiques générés en PNG 300 DPI  —  Script : scripts/10_data_visualization.py",
         0.5, 6.97, 12.33, 0.35, size=12, color=MID_GREY, align=PP_ALIGN.CENTER, italic=True)

add_rect(s, 0, 7.1, 13.33, 0.4, fill=RGBColor(0x10, 0x10, 0x20))
add_text(s, "Data Mining TP  |  ESGI  |  2026", 0.5, 7.12, 12.33, 0.32,
         size=11, color=MID_GREY, align=PP_ALIGN.CENTER)


# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 9  –  Insights métiers
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
add_bg(s)
slide_title(s, "Insights Métiers",
            "Ce que les données révèlent sur le marché du prestige automobile")

insights = [
    (ACCENT,   "BMW domine massivement",
     "258 modèles = 45.34 % du total  —  Stratégie de diversification maximale"),
    (SILVER_C, "Bloc allemand très fort",
     "BMW + Mercedes-Benz + Audi = 373 modèles = 65.55 %  —  Domination du segment premium"),
    (RGBColor(0xFF,0x80,0x80), "Grande disparité",
     "Médiane : 15 modèles  ·  Écart-type : 63.93  —  Clivage marques généralistes / ultra-exclusives"),
    (GOLD_C,   "Ultra-exclusivité réelle",
     "Pagani : 2 modèles · Bugatti : 6 · Koenigsegg : 6  —  Rareté comme positionnement"),
    (BLUE_ACC, "Marques italiennes équilibrées",
     "Ferrari : 60  ·  Maserati : 14  ·  Lamborghini : 10  —  Luxe segmenté"),
]

for i, (col, title, detail) in enumerate(insights):
    y = 1.35 + i * 1.1
    add_rect(s, 0.5, y, 0.08, 0.7, fill=col)
    add_text(s, title, 0.75, y + 0.02, 4.5, 0.42, size=15, bold=True, color=col)
    add_text(s, detail, 0.75, y + 0.44, 12.0, 0.42, size=13, color=LIGHT_GREY, italic=True)

add_rect(s, 0, 7.1, 13.33, 0.4, fill=RGBColor(0x10, 0x10, 0x20))
add_text(s, "Data Mining TP  |  ESGI  |  2026", 0.5, 7.12, 12.33, 0.32,
         size=11, color=MID_GREY, align=PP_ALIGN.CENTER)


# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 10  –  Réponse à la problématique / Conclusion
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
add_bg(s)
slide_title(s, "Réponse à la problématique",
            "Un pipeline complet, fiable et reproductible")

# Bloc réponse
add_rect(s, 0.5, 1.3, 12.33, 1.0, fill=RGBColor(0x22, 0x20, 0x00),
         line_color=GOLD_C, line_width=Pt(2))
add_text(s,
         "Nous avons construit un pipeline Data Engineering en 10 étapes suivant l'Architecture Médaillon\n"
         "permettant d'extraire, nettoyer, agréger et visualiser 569 modèles de 15 marques de prestige.",
         0.65, 1.38, 12.0, 0.88,
         size=15, bold=True, color=WHITE, align=PP_ALIGN.CENTER)

# Checklist apports
apports_l = [
    ("Architecture Médaillon complète", "3 couches : Bronze · Silver · Gold"),
    ("10 étapes du TP réalisées", "Conformité totale avec les spécifications"),
    ("Pipeline automatisé", "run_pipeline.py — ~15 secondes d'exécution"),
    ("Qualité 100 %", "Complétude · Validité · Déduplication · Intégrité FK"),
    ("4 visualisations", "Barplot · Pie chart · Catégoriel · Dashboard"),
]
apports_r = [
    ("Stack Python pur", "requests · pandas · sqlite3 · matplotlib · seaborn"),
    ("API publique NHTSA vPIC", "Sans authentification — données officielles US"),
    ("MCD + 3NF", "Modélisation relationnelle rigoureuse"),
    ("Traçabilité complète", "JSON bruts immuables → KPI Gold"),
    ("Documentation exhaustive", "README · SYNTHESE · ARCHITECTURE · MCD"),
]

for i, ((t1, d1), (t2, d2)) in enumerate(zip(apports_l, apports_r)):
    y = 2.45 + i * 0.82
    add_rect(s, 0.5, y + 0.02, 0.35, 0.5, fill=GOLD_C)
    add_text(s, "✓", 0.5, y + 0.04, 0.35, 0.48,
             size=16, bold=True, color=DARK_BG, align=PP_ALIGN.CENTER)
    add_text(s, t1, 0.95, y + 0.02, 3.5, 0.32, size=13, bold=True, color=GOLD_C)
    add_text(s, d1, 0.95, y + 0.34, 5.9, 0.3, size=11.5, color=LIGHT_GREY, italic=True)

    add_rect(s, 6.9, y + 0.02, 0.35, 0.5, fill=ACCENT)
    add_text(s, "✓", 6.9, y + 0.04, 0.35, 0.48,
             size=16, bold=True, color=DARK_BG, align=PP_ALIGN.CENTER)
    add_text(s, t2, 7.35, y + 0.02, 3.5, 0.32, size=13, bold=True, color=ACCENT)
    add_text(s, d2, 7.35, y + 0.34, 5.55, 0.3, size=11.5, color=LIGHT_GREY, italic=True)

add_rect(s, 0, 7.1, 13.33, 0.4, fill=RGBColor(0x10, 0x10, 0x20))
add_text(s, "Data Mining TP  |  ESGI  |  2026", 0.5, 7.12, 12.33, 0.32,
         size=11, color=MID_GREY, align=PP_ALIGN.CENTER)


# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 11  –  Questions techniques anticipées
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
add_bg(s)
slide_title(s, "Questions techniques — Ce qu'il faut savoir",
            "Préparation aux questions du jury")

qa = [
    ("Pourquoi l'Architecture Médaillon ?",
     "Séparation des responsabilités : Bronze = immuable, Silver = nettoyé, Gold = exploitable. "
     "Standard industrie (Databricks, Azure Data Lake)."),
    ("Qu'est-ce que '\"Le brut est sacré\"' signifie ?",
     "Les fichiers JSON Bronze ne sont JAMAIS modifiés après extraction. "
     "Toute transformation se fait en aval (Silver). Garantit la traçabilité et la reproductibilité."),
    ("Pourquoi SQLite et non PostgreSQL/MySQL ?",
     "SQLite est sans serveur, léger, parfait pour prototypage académique. "
     "Toute la logique relationnelle (FK, UNIQUE, CHECK) est identique."),
    ("Comment avez-vous géré les doublons ?",
     "Contrainte UNIQUE(model_name, make_id) en base + déduplication Pandas avant insertion. "
     "Résultat : 0 doublon sur 569 enregistrements."),
    ("Qu'est-ce qu'une vue matérialisée en SQLite ?",
     "SQLite ne supporte pas les vues matérialisées natives : on crée une TABLE "
     "GOLD_MODELS_COUNT peuplée par INSERT INTO … SELECT depuis la vue V_MODELS_PER_BRAND."),
]

for i, (q, a) in enumerate(qa):
    y = 1.35 + i * 1.12
    add_rect(s, 0.5, y, 12.33, 1.08, fill=RGBColor(0x1E, 0x1E, 0x30),
             line_color=BLUE_ACC, line_width=Pt(1))
    add_text(s, f"Q : {q}", 0.65, y + 0.04, 12.0, 0.38,
             size=13, bold=True, color=BLUE_ACC)
    add_text(s, f"R : {a}", 0.65, y + 0.46, 12.0, 0.52,
             size=12, color=LIGHT_GREY)

add_rect(s, 0, 7.1, 13.33, 0.4, fill=RGBColor(0x10, 0x10, 0x20))
add_text(s, "Data Mining TP  |  ESGI  |  2026", 0.5, 7.12, 12.33, 0.32,
         size=11, color=MID_GREY, align=PP_ALIGN.CENTER)


# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 12  –  Slide finale
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
add_bg(s)
add_rect(s, 0, 0, 13.33, 1.2, fill=RGBColor(0x10, 0x10, 0x20))
add_rect(s, 0, 1.2, 13.33, 0.06, fill=ACCENT)

add_text(s, "Merci pour votre attention",
         0.6, 1.7, 12.1, 0.9,
         size=42, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
add_text(s, "Questions ?",
         0.6, 2.65, 12.1, 0.65,
         size=28, color=ACCENT, align=PP_ALIGN.CENTER)

add_rect(s, 2.5, 3.5, 8.33, 0.04, fill=SILVER_C)

recap = [
    ("15", "marques"),
    ("569", "modèles"),
    ("10", "étapes"),
    ("100%", "qualité"),
]
for i, (val, lbl) in enumerate(recap):
    lx = 1.5 + i * 2.65
    add_text(s, val, lx, 3.7, 2.3, 0.75,
             size=36, bold=True, color=GOLD_C, align=PP_ALIGN.CENTER)
    add_text(s, lbl, lx, 4.45, 2.3, 0.38,
             size=14, color=LIGHT_GREY, align=PP_ALIGN.CENTER)

add_rect(s, 2.5, 5.0, 8.33, 0.04, fill=SILVER_C)

add_text(s, "Pipeline Data Engineering — Architecture Médaillon",
         0.6, 5.2, 12.1, 0.5,
         size=16, color=MID_GREY, align=PP_ALIGN.CENTER, italic=True)
add_text(s, "ESGI  ·  Data Mining — Nicolas Jaume  ·  2026",
         0.6, 5.7, 12.1, 0.45,
         size=14, color=MID_GREY, align=PP_ALIGN.CENTER)

add_rect(s, 0, 7.1, 13.33, 0.4, fill=RGBColor(0x10, 0x10, 0x20))
add_text(s, "Data Mining TP  |  ESGI  |  2026", 0.5, 7.12, 12.33, 0.32,
         size=11, color=MID_GREY, align=PP_ALIGN.CENTER)


# ─── Sauvegarde ──────────────────────────────────────────────────────────────
output = r"D:\ESGI\Année-2\DataManing\DataMining_TP\Presentation_DataMining_TP.pptx"
prs.save(output)
print(f"PowerPoint généré : {output}")
print(f"Nombre de slides  : {len(prs.slides)}")
