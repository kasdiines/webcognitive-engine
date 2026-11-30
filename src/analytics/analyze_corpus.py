
import json
import re
import html
from collections import Counter
from pathlib import Path

import plotly.graph_objects as go


# ==================================================
# 1. CONFIGURATION
# ==================================================

ROOT_DIR = Path(__file__).resolve().parents[2]

CHUNKS_FILE = ROOT_DIR / "data" / "chunks" / "chunks_500_100.jsonl"

OUTPUT_DIR = ROOT_DIR / "reports" / "analytics"

OUTPUT_HTML = OUTPUT_DIR / "dashboard_corpus.html"
OUTPUT_JSON = OUTPUT_DIR / "corpus_statistics.json"

KEYWORDS = [
    "énergie",
    "électricité",
    "éolien",
    "solaire",
    "nucléaire",
    "hydrogène",
    "carbone",
    "renouvelable",
    "consommation",
    "production",
]

# Palette WebCognitive
BLUE = "#3867F5"
DARK_BLUE = "#172B4D"
LIGHT_BLUE = "#EEF3FF"
PALE_BLUE = "#F6F8FF"
PURPLE = "#8067E8"
GREEN = "#19B88A"
ORANGE = "#F4A340"
RED = "#EF665C"
GREY = "#718096"


# ==================================================
# 2. FONCTIONS UTILITAIRES
# ==================================================

def normalize_text(value):
    """Normalise un texte pour faciliter les recherches."""
    return str(value or "").lower()


def safe_number(value, default=0):
    """Convertit une valeur en nombre entier."""
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def make_chart(figure, include_plotlyjs=False):
    """Transforme un graphique Plotly en fragment HTML."""
    return figure.to_html(
        full_html=False,
        include_plotlyjs=include_plotlyjs,
        config={
            "responsive": True,
            "displaylogo": False,
            "modeBarButtonsToRemove": ["lasso2d", "select2d"],
        },
    )


def base_layout(title, height=390):
    """Applique une présentation commune aux graphiques."""
    return dict(
        title=dict(
            text=title,
            font=dict(size=17, color=DARK_BLUE),
            x=0.03,
        ),
        height=height,
        paper_bgcolor="white",
        plot_bgcolor="white",
        font=dict(
            family="Arial, sans-serif",
            color=DARK_BLUE,
            size=12,
        ),
        margin=dict(l=45, r=25, t=65, b=55),
        hoverlabel=dict(
            bgcolor="white",
            font_size=13,
            font_family="Arial",
        ),
    )


# ==================================================
# 3. LECTURE DES CHUNKS
# ==================================================

def load_chunks():
    if not CHUNKS_FILE.exists():
        raise FileNotFoundError(
            f"Fichier introuvable : {CHUNKS_FILE}"
        )

    chunks = []

    with CHUNKS_FILE.open("r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):

            if not line.strip():
                continue

            try:
                chunk = json.loads(line)
                chunks.append(chunk)

            except json.JSONDecodeError as error:
                print(
                    f"Ligne {line_number} ignorée : {error}"
                )

    if not chunks:
        raise ValueError("Aucun chunk valide trouvé.")

    return chunks


# ==================================================
# 4. ANALYSE DU CORPUS
# ==================================================

def analyze_corpus(chunks):

    documents = {}
    lengths = []

    for chunk in chunks:

        source = (
            chunk.get("source_file")
            or chunk.get("doc_id")
            or "Inconnu"
        )

        if source not in documents:
            documents[source] = {
                "title": chunk.get("title") or source,
                "format": str(
                    chunk.get("format") or "inconnu"
                ).lower().lstrip("."),
                "chunks": 0,
                "characters": 0,
                "text": [],
            }

        text = str(chunk.get("text", ""))

        char_count = safe_number(
            chunk.get("n_chars"),
            len(text),
        )

        documents[source]["chunks"] += 1
        documents[source]["characters"] += char_count
        documents[source]["text"].append(text)

        lengths.append(char_count)

    format_counts = Counter(
        document["format"]
        for document in documents.values()
    )

    average_length = (
        sum(lengths) / len(lengths)
        if lengths else 0
    )

    statistics = {
        "chunk_file": str(
            CHUNKS_FILE.relative_to(ROOT_DIR)
        ),
        "number_of_documents": len(documents),
        "number_of_chunks": len(chunks),
        "average_chunk_length": round(average_length, 2),
        "minimum_chunk_length": min(lengths),
        "maximum_chunk_length": max(lengths),
        "formats": dict(format_counts),
    }

    return documents, lengths, format_counts, statistics


# ==================================================
# 5. ANALYSE DES MOTS-CLÉS
# ==================================================

def analyze_keywords(documents):

    keyword_counts = Counter()
    keyword_documents = Counter()

    for document in documents.values():

        document_text = normalize_text(
            document["title"]
            + " "
            + " ".join(document["text"])
        )

        for keyword in KEYWORDS:

            pattern = (
                r"(?<!\w)"
                + re.escape(keyword)
                + r"(?!\w)"
            )

            count = len(
                re.findall(pattern, document_text)
            )

            keyword_counts[keyword] += count

            if count > 0:
                keyword_documents[keyword] += 1

    return keyword_counts, keyword_documents


# ==================================================
# 6. EXPORT JSON
# ==================================================

def export_statistics(
    statistics,
    keyword_counts,
    keyword_documents,
):

    statistics["keywords_occurrences"] = dict(
        keyword_counts
    )

    statistics["documents_containing_keywords"] = dict(
        keyword_documents
    )

    with OUTPUT_JSON.open("w", encoding="utf-8") as file:
        json.dump(
            statistics,
            file,
            ensure_ascii=False,
            indent=2,
        )


# ==================================================
# 7. GRAPHIQUES PLOTLY
# ==================================================

def create_charts(
    documents,
    lengths,
    format_counts,
    keyword_counts,
    keyword_documents,
):

    # Graphique 1 : répartition des formats

    pie = go.Figure(
        go.Pie(
            labels=list(format_counts.keys()),
            values=list(format_counts.values()),
            hole=0.60,
            textinfo="label+percent",
            marker=dict(
                colors=[
                    BLUE,
                    PURPLE,
                    GREEN,
                    ORANGE,
                    RED,
                ],
                line=dict(color="white", width=3),
            ),
            hovertemplate=(
                "<b>%{label}</b><br>"
                "Documents : %{value}<br>"
                "Part : %{percent}"
                "<extra></extra>"
            ),
        )
    )

    pie.update_layout(
        **base_layout("Répartition des formats"),
        showlegend=True,
        legend=dict(orientation="h", y=-0.12),
        annotations=[
            dict(
                text=f"<b>{sum(format_counts.values())}</b><br>documents",
                x=0.5,
                y=0.5,
                showarrow=False,
                font=dict(size=17, color=DARK_BLUE),
            )
        ],
    )

    # Graphique 2 : documents par format

    sorted_formats = sorted(
        format_counts.items(),
        key=lambda item: item[1],
        reverse=True,
    )

    formats = [item[0].upper() for item in sorted_formats]
    format_values = [item[1] for item in sorted_formats]

    bars = go.Figure(
        go.Bar(
            x=formats,
            y=format_values,
            text=format_values,
            textposition="outside",
            marker=dict(
                color=BLUE,
                line=dict(width=0),
            ),
            hovertemplate=(
                "<b>%{x}</b><br>"
                "Documents : %{y}"
                "<extra></extra>"
            ),
        )
    )

    bars.update_layout(
        **base_layout("Documents par format"),
        showlegend=False,
        yaxis=dict(
            title="Nombre de documents",
            rangemode="tozero",
            gridcolor="#E8EDF7",
        ),
        xaxis=dict(title="Format"),
    )

    # Graphique 3 : distribution des chunks

    histogram = go.Figure(
        go.Histogram(
            x=lengths,
            nbinsx=30,
            marker=dict(
                color=GREEN,
                line=dict(color="white", width=1),
            ),
            hovertemplate=(
                "Longueur : %{x}<br>"
                "Nombre de chunks : %{y}"
                "<extra></extra>"
            ),
        )
    )

    histogram.update_layout(
        **base_layout("Distribution de la longueur des chunks"),
        showlegend=False,
        xaxis=dict(
            title="Nombre de caractères",
            gridcolor="#E8EDF7",
        ),
        yaxis=dict(
            title="Nombre de chunks",
            gridcolor="#E8EDF7",
        ),
    )

    # Graphique 4 : occurrences des mots-clés

    sorted_keywords = sorted(
        keyword_counts.items(),
        key=lambda item: item[1],
    )

    keyword_names = [
        item[0] for item in sorted_keywords
    ]

    keyword_values = [
        item[1] for item in sorted_keywords
    ]

    keywords_chart = go.Figure(
        go.Bar(
            x=keyword_values,
            y=keyword_names,
            orientation="h",
            marker=dict(
                color=PURPLE,
                line=dict(width=0),
            ),
            hovertemplate=(
                "<b>%{y}</b><br>"
                "Occurrences : %{x}"
                "<extra></extra>"
            ),
        )
    )

    keywords_chart.update_layout(
        **base_layout(
            "Fréquence des mots-clés stratégiques",
            height=430,
        ),
        showlegend=False,
        xaxis=dict(
            title="Occurrences",
            gridcolor="#E8EDF7",
        ),
        yaxis=dict(title="Mot-clé"),
    )

    # Graphique 5 : nombre de documents par mot-clé

    coverage = go.Figure(
        go.Bar(
            x=list(keyword_documents.keys()),
            y=list(keyword_documents.values()),
            marker=dict(
                color=GREEN,
                line=dict(width=0),
            ),
            text=list(keyword_documents.values()),
            textposition="outside",
            hovertemplate=(
                "<b>%{x}</b><br>"
                "Documents concernés : %{y}"
                "<extra></extra>"
            ),
        )
    )

    coverage.update_layout(
        **base_layout(
            "Présence des mots-clés dans les documents",
            height=430,
        ),
        showlegend=False,
        xaxis=dict(
            title="Mot-clé",
            tickangle=-30,
        ),
        yaxis=dict(
            title="Nombre de documents",
            gridcolor="#E8EDF7",
            rangemode="tozero",
        ),
    )

    return [
        pie,
        bars,
        histogram,
        keywords_chart,
        coverage,
    ]


# ==================================================
# 8. TABLEAU DES DOCUMENTS
# ==================================================

def create_documents_table(documents):

    sorted_documents = sorted(
        documents.items(),
        key=lambda item: item[1]["chunks"],
        reverse=True,
    )

    rows = []

    for source, document in sorted_documents:

        title = html.escape(str(document["title"]))
        source_name = html.escape(str(source))
        doc_format = html.escape(
            document["format"].upper()
        )

        rows.append(
            f"""
            <tr>
                <td>
                    <strong>{title}</strong>
                    <small>{source_name}</small>
                </td>
                <td>
                    <span class="format-badge">
                        {doc_format}
                    </span>
                </td>
                <td>{document["chunks"]}</td>
                <td>{document["characters"]:,}</td>
            </tr>
            """
        )

    return "\n".join(rows)


# ==================================================
# 9. GÉNÉRATION DU TABLEAU DE BORD HTML
# ==================================================

def generate_dashboard(
    documents,
    statistics,
    charts,
):

    cards = [
        (
            "Documents indexés",
            statistics["number_of_documents"],
            "Sources documentaires",
            BLUE,
        ),
        (
            "Chunks analysés",
            f'{statistics["number_of_chunks"]:,}',
            "Segments textuels",
            GREEN,
        ),
        (
            "Longueur moyenne",
            f'{statistics["average_chunk_length"]:,.2f}',
            "Caractères par chunk",
            PURPLE,
        ),
        (
            "Formats présents",
            len(statistics["formats"]),
            "Types de documents",
            ORANGE,
        ),
    ]

    cards_html = ""

    for label, value, subtitle, color in cards:

        cards_html += f"""
        <div class="kpi-card" style="--accent:{color}">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{value}</div>
            <div class="kpi-subtitle">{subtitle}</div>
        </div>
        """

    # Plotly.js est inclus dans le premier graphique uniquement.
    chart_html = []

    for index, chart in enumerate(charts):
        chart_html.append(
            make_chart(
                chart,
                include_plotlyjs=(index == 0),
            )
        )

    documents_table = create_documents_table(documents)

    source_path = html.escape(
        str(CHUNKS_FILE.relative_to(ROOT_DIR))
    )

    page_html = f"""
<!DOCTYPE html>
<html lang="fr">

<head>
    <meta charset="UTF-8">
    <meta name="viewport"
          content="width=device-width, initial-scale=1">

    <title>WebCognitive - Tableau de bord</title>

    <style>

        * {{
            box-sizing: border-box;
        }}

        body {{
            margin: 0;
            background: #F5F7FC;
            color: #172B4D;
            font-family: Arial, sans-serif;
        }}

        .header {{
            background: white;
            padding: 22px 5%;
            border-bottom: 1px solid #E6EAF2;
            display: flex;
            align-items: center;
            justify-content: space-between;
            flex-wrap: wrap;
            gap: 16px;
        }}

        .brand {{
            display: flex;
            align-items: center;
            gap: 13px;
        }}

        .brand-logo {{
            width: 48px;
            height: 48px;
            border-radius: 15px;
            background: linear-gradient(135deg, #3867F5, #8067E8);
            color: white;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 26px;
            font-weight: bold;
        }}

        .brand-name {{
            font-size: 20px;
            font-weight: bold;
        }}

        .brand-subtitle {{
            font-size: 11px;
            color: #718096;
            letter-spacing: 2px;
            margin-top: 4px;
        }}

        .navigation {{
            display: flex;
            gap: 10px;
            flex-wrap: wrap;
        }}

        .nav-link {{
            text-decoration: none;
            padding: 11px 17px;
            border-radius: 9px;
            color: #3867F5;
            font-weight: bold;
            background: #EEF3FF;
        }}

        .nav-link:hover {{
            background: #DDE7FF;
        }}

        .main {{
            max-width: 1500px;
            margin: auto;
            padding: 35px 4%;
        }}

        .intro {{
            margin-bottom: 27px;
        }}

        .eyebrow {{
            color: #3867F5;
            font-size: 12px;
            font-weight: bold;
            letter-spacing: 2px;
        }}

        h1 {{
            font-size: 32px;
            margin: 10px 0;
            color: #172B4D;
        }}

        .description {{
            color: #718096;
            font-size: 15px;
            line-height: 1.6;
        }}

        .status {{
            display: inline-flex;
            align-items: center;
            gap: 8px;
            background: #E9F9F2;
            color: #16845F;
            padding: 9px 14px;
            border-radius: 30px;
            font-size: 13px;
            font-weight: bold;
            margin-top: 12px;
        }}

        .status-dot {{
            width: 8px;
            height: 8px;
            border-radius: 50%;
            background: #19B88A;
        }}

        .kpi-grid {{
            display: grid;
            grid-template-columns: repeat(4, minmax(0, 1fr));
            gap: 18px;
            margin: 27px 0;
        }}

        .kpi-card {{
            background: white;
            padding: 23px;
            border-radius: 15px;
            border: 1px solid #E8EDF7;
            border-top: 4px solid var(--accent);
            box-shadow: 0 4px 15px rgba(30, 55, 100, 0.04);
        }}

        .kpi-label {{
            color: #718096;
            font-size: 14px;
        }}

        .kpi-value {{
            font-size: 29px;
            font-weight: bold;
            margin: 12px 0 6px;
            color: #172B4D;
            overflow-wrap: anywhere;
        }}

        .kpi-subtitle {{
            color: #A0AEC0;
            font-size: 12px;
        }}

        .section-heading {{
            margin: 38px 0 17px;
        }}

        .section-heading h2 {{
            font-size: 20px;
            margin: 0 0 7px;
        }}

        .section-heading p {{
            margin: 0;
            font-size: 13px;
            color: #718096;
        }}

        .chart-grid {{
            display: grid;
            grid-template-columns: repeat(2, minmax(0, 1fr));
            gap: 20px;
        }}

        .chart-card {{
            min-width: 0;
            background: white;
            border: 1px solid #E8EDF7;
            border-radius: 15px;
            padding: 12px;
            box-shadow: 0 4px 15px rgba(30, 55, 100, 0.04);
            overflow: hidden;
        }}

        .chart-card.full {{
            grid-column: 1 / -1;
        }}

        .table-card {{
            background: white;
            border: 1px solid #E8EDF7;
            border-radius: 15px;
            overflow: hidden;
            box-shadow: 0 4px 15px rgba(30, 55, 100, 0.04);
        }}

        .table-wrapper {{
            overflow-x: auto;
        }}

        table {{
            width: 100%;
            border-collapse: collapse;
            text-align: left;
        }}

        th {{
            background: #F1F5FF;
            color: #526582;
            font-size: 12px;
            padding: 16px;
        }}

        td {{
            padding: 15px 16px;
            border-top: 1px solid #EDF0F6;
            font-size: 13px;
        }}

        td small {{
            display: block;
            margin-top: 5px;
            color: #A0AEC0;
            overflow-wrap: anywhere;
        }}

        tr:hover {{
            background: #F8FAFF;
        }}

        .format-badge {{
            background: #EEF3FF;
            color: #3867F5;
            padding: 6px 10px;
            border-radius: 7px;
            font-weight: bold;
            font-size: 11px;
        }}

        .footer {{
            margin-top: 40px;
            padding: 25px 0;
            border-top: 1px solid #E5EAF3;
            color: #8793A8;
            font-size: 12px;
            line-height: 1.8;
        }}

        @media (max-width: 1000px) {{
            .kpi-grid {{
                grid-template-columns: repeat(2, 1fr);
            }}
        }}

        @media (max-width: 700px) {{
            .main {{
                padding: 24px 16px;
            }}

            .chart-grid {{
                grid-template-columns: 1fr;
            }}

            .chart-card.full {{
                grid-column: auto;
            }}

            .kpi-grid {{
                grid-template-columns: 1fr 1fr;
                gap: 10px;
            }}

            .kpi-card {{
                padding: 15px;
            }}

            .kpi-value {{
                font-size: 22px;
            }}

            h1 {{
                font-size: 26px;
            }}
        }}

        @media (max-width: 390px) {{
            .kpi-grid {{
                grid-template-columns: 1fr;
            }}
        }}

    </style>
</head>

<body>

    <header class="header">

        <div class="brand">
            <div class="brand-logo">W</div>

            <div>
                <div class="brand-name">WebCognitive</div>
                <div class="brand-subtitle">ENGINE RAG</div>
            </div>
        </div>

        <nav class="navigation">
            <a class="nav-link" href="/app/">
                ← Retour au chat documentaire
            </a>
        </nav>

    </header>


    <main class="main">

        <section class="intro">

            <div class="eyebrow">
                VOTRE ESPACE DOCUMENTAIRE
            </div>

            <h1>Tableau de bord analytique</h1>

            <p class="description">
                Explorez les caractéristiques et les tendances
                de votre corpus documentaire sur la transition
                énergétique en France.
            </p>

            <div class="status">
                <span class="status-dot"></span>
                Analyse du corpus disponible
            </div>

        </section>


        <section class="kpi-grid">
            {cards_html}
        </section>


        <section>

            <div class="section-heading">
                <h2>Analyse documentaire</h2>
                <p>
                    Répartition et caractéristiques
                    des documents indexés.
                </p>
            </div>

            <div class="chart-grid">

                <div class="chart-card">
                    {chart_html[0]}
                </div>

                <div class="chart-card">
                    {chart_html[1]}
                </div>

            </div>

        </section>


        <section>

            <div class="section-heading">
                <h2>Analyse des segments textuels</h2>
                <p>
                    Étude de la distribution des longueurs
                    des chunks.
                </p>
            </div>

            <div class="chart-grid">

                <div class="chart-card full">
                    {chart_html[2]}
                </div>

            </div>

        </section>


        <section>

            <div class="section-heading">
                <h2>Analyse thématique</h2>
                <p>
                    Fréquence et présence des mots-clés
                    stratégiques dans les documents.
                </p>
            </div>

            <div class="chart-grid">

                <div class="chart-card">
                    {chart_html[3]}
                </div>

                <div class="chart-card">
                    {chart_html[4]}
                </div>

            </div>

        </section>


        <section>

            <div class="section-heading">
                <h2>Documents indexés</h2>
                <p>
                    Vue détaillée des sources présentes
                    dans les chunks analysés.
                </p>
            </div>

            <div class="table-card">
                <div class="table-wrapper">

                    <table>

                        <thead>
                            <tr>
                                <th>Document</th>
                                <th>Format</th>
                                <th>Chunks</th>
                                <th>Caractères cumulés des chunks</th>
                            </tr>
                        </thead>

                        <tbody>
                            {documents_table}
                        </tbody>

                    </table>

                </div>
            </div>

        </section>


        <footer class="footer">

            <strong>WebCognitive Engine</strong><br>

            Source des données : {source_path}<br>

            Les indicateurs et graphiques sont calculés
            à partir des chunks disponibles dans le corpus.

            <br>
            Tableau de bord généré localement avec Python
            et Plotly.

        </footer>

    </main>

</body>
</html>
"""

    OUTPUT_HTML.write_text(
        page_html,
        encoding="utf-8",
    )


# ==================================================
# 10. PROGRAMME PRINCIPAL
# ==================================================

def main():

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    print("\nLecture des chunks...")

    chunks = load_chunks()

    print("Analyse du corpus...")

    (
        documents,
        lengths,
        format_counts,
        statistics,
    ) = analyze_corpus(chunks)

    print("Analyse des mots-clés...")

    (
        keyword_counts,
        keyword_documents,
    ) = analyze_keywords(documents)

    print("Export des statistiques...")

    export_statistics(
        statistics,
        keyword_counts,
        keyword_documents,
    )

    print("Création des graphiques...")

    charts = create_charts(
        documents,
        lengths,
        format_counts,
        keyword_counts,
        keyword_documents,
    )

    print("Génération du tableau de bord...")

    generate_dashboard(
        documents,
        statistics,
        charts,
    )

    print("\n===================================")
    print("   ANALYSE DU CORPUS TERMINÉE")
    print("===================================")

    print(
        f"Documents : "
        f"{statistics['number_of_documents']}"
    )

    print(
        f"Chunks : "
        f"{statistics['number_of_chunks']}"
    )

    print(
        f"Longueur moyenne : "
        f"{statistics['average_chunk_length']} caractères"
    )

    print(
        f"Formats : "
        f"{statistics['formats']}"
    )

    print(f"\nTableau de bord : {OUTPUT_HTML}")
    print(f"Statistiques JSON : {OUTPUT_JSON}")


if __name__ == "__main__":
    main()
