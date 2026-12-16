import marimo

__generated_with = "0.25.2"
app = marimo.App()


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Impact du milieu socio-économique sur les résultats PISA (2015–2025)

    Exploration des tables PISA de l'OCDE (`k68msa.xlsx`) sur la part de la variance des scores expliquée par l'indice socio-économique et culturel ESCS ($R^2$, en %) :
    - `Table I.B1.2b.25` : Sciences
    - `Table I.B1.2b.26` : Compréhension de l'écrit
    - `Table I.B1.2b.27` : Mathématiques
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 1 - Import des packages
    """)
    return


@app.cell
def _():
    from pathlib import Path

    import marimo as mo
    import openpyxl
    import plotly.graph_objects as go
    import polars as pl
    import requests

    return Path, go, mo, openpyxl, pl, requests


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 2 - Chargement et mise en forme des données

    Dans les trois onglets, les données commencent à la ligne 10 et les valeurs manquantes sont codées `'m'`. Les colonnes B, D, F et H contiennent le pourcentage de variance expliquée ($R^2$) pour 2015, 2018, 2022 et 2025 (avec l'erreur-type dans la colonne suivante).
    """)
    return


@app.cell
def _(Path, openpyxl, pl, requests):
    excel_path = Path(__file__).parent / "temp_data" / "k68msa.xlsx"

    onglets = {
        "Mathématiques": "Table I.B1.2b.27",
        "Compréhension de l'écrit": "Table I.B1.2b.26",
        "Sciences": "Table I.B1.2b.25",
    }

    # Liste des 38 pays membres de l'OCDE (orthographe anglaise du fichier PISA)
    # Source : https://www.oecd.org/en/about/members-partners.html

    pays_ocde = {
        "Australia",
        "Austria",
        "Belgium",
        "Canada",
        "Chile",
        "Colombia",
        "Costa Rica",
        "Czechia",
        "Denmark",
        "Estonia",
        "Finland",
        "France",
        "Germany",
        "Greece",
        "Hungary",
        "Iceland",
        "Ireland",
        "Israel",
        "Italy",
        "Japan",
        "Korea",
        "Latvia",
        "Lithuania",
        "Luxembourg",
        "Mexico",
        "Netherlands",
        "New Zealand",
        "Norway",
        "Poland",
        "Portugal",
        "Slovak Republic",
        "Slovenia",
        "Spain",
        "Sweden",
        "Switzerland",
        "Türkiye",
        "United Kingdom",
        "United States",
    }

    # Liste des 27 États membres de l'Union européenne (orthographe anglaise du fichier PISA)
    # Source : https://european-union.europa.eu/principles-countries-history/eu-countries_fr

    pays_ue = {
        "Austria",
        "Belgium",
        "Bulgaria",
        "Croatia",
        "Cyprus",
        "Czechia",
        "Denmark",
        "Estonia",
        "Finland",
        "France",
        "Germany",
        "Greece",
        "Hungary",
        "Ireland",
        "Italy",
        "Latvia",
        "Lithuania",
        "Luxembourg",
        "Malta",
        "Netherlands",
        "Poland",
        "Portugal",
        "Romania",
        "Slovak Republic",
        "Slovenia",
        "Spain",
        "Sweden",
    }

    # Correspondance noms anglais PISA -> noms français usuels
    # Source : Code de rédaction interinstitutionnel de l'UE (Annexe A5)
    # https://style-guide.europa.eu/fr/content/-/isg/topic?identifier=annex-a5-list-of-countries-territories-and-currencies

    noms_fr = {
        "Australia": "Australie",
        "Austria": "Autriche",
        "Belgium": "Belgique",
        "Bulgaria": "Bulgarie",
        "Canada": "Canada",
        "Chile": "Chili",
        "Colombia": "Colombie",
        "Costa Rica": "Costa Rica",
        "Croatia": "Croatie",
        "Cyprus": "Chypre",
        "Czechia": "Tchéquie",
        "Denmark": "Danemark",
        "Estonia": "Estonie",
        "Finland": "Finlande",
        "France": "France",
        "Germany": "Allemagne",
        "Greece": "Grèce",
        "Hungary": "Hongrie",
        "Iceland": "Islande",
        "Ireland": "Irlande",
        "Israel": "Israël",
        "Italy": "Italie",
        "Japan": "Japon",
        "Korea": "Corée du Sud",
        "Latvia": "Lettonie",
        "Lithuania": "Lituanie",
        "Luxembourg": "Luxembourg",
        "Malta": "Malte",
        "Mexico": "Mexique",
        "Netherlands": "Pays-Bas",
        "New Zealand": "Nouvelle-Zélande",
        "Norway": "Norvège",
        "Poland": "Pologne",
        "Portugal": "Portugal",
        "Romania": "Roumanie",
        "Slovak Republic": "Slovaquie",
        "Slovenia": "Slovénie",
        "Spain": "Espagne",
        "Sweden": "Suède",
        "Switzerland": "Suisse",
        "Türkiye": "Turquie",
        "United Kingdom": "Royaume-Uni",
        "United States": "États-Unis",
    }

    # Index de colonne (0-based) pour chaque vague PISA
    colonnes_annees = [(2015, 1), (2018, 3), (2022, 5), (2025, 7)]

    def parse_float(val):
        return float(val) if isinstance(val, (int, float)) else None

    rows = []

    # Télécharge le fichier PISA de l'OCDE en local s'il n'est pas déjà présent
    url_pisa = "https://stat.link/files/73451bc5-en/k68msa.xlsx"
    if not excel_path.exists():
        excel_path.parent.mkdir(parents=True, exist_ok=True)
        resp = requests.get(url_pisa, timeout=60)
        resp.raise_for_status()
        excel_path.write_bytes(resp.content)

    wb = openpyxl.load_workbook(excel_path, data_only=True, read_only=True)
    for matiere, sheet_name in onglets.items():
        ws = wb[sheet_name]
        all_rows = list(ws.iter_rows(values_only=True))
        for row in all_rows[9:]:
            raw_name = row[0]
            if not isinstance(raw_name, str) or not raw_name.strip():
                continue
            # Ignore les notes en bas de feuille qui n'ont rien dans les colonnes de chiffres
            if not any(v is not None for v in row[1:]):
                continue

            pays = raw_name.strip().rstrip("*").strip()
            for annee, col_idx in colonnes_annees:
                rows.append(
                    {
                        "matiere": matiere,
                        "pays": pays,
                        "pays_fr": noms_fr.get(pays, pays),
                        "est_ocde": pays in pays_ocde,
                        "est_ue": pays in pays_ue,
                        "annee": annee,
                        "vague": f"PISA {annee}",
                        "variance_pct": parse_float(row[col_idx]),
                        "se": parse_float(row[col_idx + 1]),
                    }
                )
    wb.close()

    df = pl.DataFrame(rows)
    return (df,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 3 - Aperçu des données
    """)
    return


@app.cell
def _(df):
    df.describe()
    return


@app.cell
def _(df, mo):
    mo.ui.table(df)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 4 - Évolution de la variance expliquée par l'origine sociale (2015–2025)

    On représente chaque vague PISA sur une ligne horizontale pour situer la **France** et la **moyenne OCDE / UE** dans la distribution des pays (du minimum au maximum).
    """)
    return


@app.cell
def _(mo):
    matiere_filter = mo.ui.dropdown(
        options=["Mathématiques", "Compréhension de l'écrit", "Sciences"],
        value="Mathématiques",
        label="Matière",
    )
    perimetre_filter = mo.ui.dropdown(
        options=["OCDE", "UE"],
        value="OCDE",
        label="Périmètre",
    )
    return matiere_filter, perimetre_filter


@app.cell
def _(df, go, matiere_filter, mo, perimetre_filter, pl):
    df_mat = df.filter(
        (pl.col("matiere") == matiere_filter.value)
        & pl.col("variance_pct").is_not_null()
    )

    if perimetre_filter.value == "OCDE":
        df_pays = df_mat.filter(pl.col("est_ocde"))
        df_moyenne = df_mat.filter(pl.col("pays") == "OECD average-35")
        label_moyenne = "Moyenne OCDE-35"
    else:
        df_pays = df_mat.filter(pl.col("est_ue"))
        df_moyenne = (
            df_pays.group_by(["annee", "vague"])
            .agg(pl.col("variance_pct").mean())
            .sort("annee")
        )
        label_moyenne = "Moyenne UE"

    # Pays minimum et maximum pour chaque vague
    df_min = (
        df_pays.sort(["annee", "variance_pct"])
        .group_by("annee", maintain_order=True)
        .first()
    )
    df_max = (
        df_pays.sort(["annee", "variance_pct"], descending=[False, True])
        .group_by("annee", maintain_order=True)
        .first()
    )
    df_france = df_pays.filter(pl.col("pays") == "France")

    fig = go.Figure()

    # 1. Segments horizontaux min -> max
    for r_min, r_max in zip(df_min.iter_rows(named=True), df_max.iter_rows(named=True)):
        fig.add_shape(
            type="line",
            x0=r_min["variance_pct"],
            x1=r_max["variance_pct"],
            y0=r_min["vague"],
            y1=r_min["vague"],
            line=dict(color="#b0b0b0", width=2),
            layer="below",
        )

    # 2. Tous les pays (points gris)
    fig.add_trace(
        go.Scatter(
            x=df_pays["variance_pct"],
            y=df_pays["vague"],
            mode="markers",
            name="Autres pays",
            text=df_pays["pays_fr"],
            hovertemplate="%{text} (%{y}) : %{x:.1f}%<extra></extra>",
            marker=dict(
                color=df_pays["variance_pct"],
                colorscale="RdYlGn_r",  # Vert (faible, à gauche) -> Rouge (élevé, à droite)
                size=9,
                opacity=0.6,
            ),
        )
    )

    # 3. Minimum (barre verte + nom du pays en dessous)
    fig.add_trace(
        go.Scatter(
            x=df_min["variance_pct"],
            y=df_min["vague"],
            mode="markers+text",
            name="Valeur minimale",
            text=df_min["pays_fr"],
            textposition="bottom center",
            hovertemplate="Min : %{text} : %{x:.1f}%<extra></extra>",
            marker=dict(symbol="line-ns", size=16, line=dict(color="#00897b", width=3)),
        )
    )

    # 4. Maximum (barre violette + nom du pays en dessous)
    fig.add_trace(
        go.Scatter(
            x=df_max["variance_pct"],
            y=df_max["vague"],
            mode="markers+text",
            name="Valeur maximale",
            text=df_max["pays_fr"],
            textposition="bottom center",
            hovertemplate="Max : %{text} : %{x:.1f}%<extra></extra>",
            marker=dict(symbol="line-ns", size=16, line=dict(color="#b91c1c", width=3)),
        )
    )

    # 5. Moyenne OCDE / UE (rond bleu + valeur au-dessus)
    fig.add_trace(
        go.Scatter(
            x=df_moyenne["variance_pct"],
            y=df_moyenne["vague"],
            mode="markers+text",
            name=label_moyenne,
            text=[f"{v:.1f}" for v in df_moyenne["variance_pct"]],
            textposition="top center",
            textfont=dict(color="#2b59a2"),
            hovertemplate=f"{label_moyenne} (%{{y}}) : %{{x:.1f}}%<extra></extra>",
            marker=dict(symbol="circle", size=13, color="#2b59a2"),
        )
    )

    # 6. France (triangle orange + valeur au-dessus)
    fig.add_trace(
        go.Scatter(
            x=df_france["variance_pct"],
            y=df_france["vague"],
            mode="markers+text",
            name="France",
            text=[f"{v:.1f}" for v in df_france["variance_pct"]],
            textposition="top center",
            textfont=dict(color="#e66c2c"),
            hovertemplate="France (%{y}) : %{x:.1f}%<extra></extra>",
            marker=dict(
                symbol="triangle-up",
                size=15,
                color="#e66c2c",
                line=dict(color="black", width=1.5),
            ),
        )
    )

    fig.update_layout(
        title=f"{matiere_filter.value} : variance expliquée par l'origine sociale ({perimetre_filter.value})",
        xaxis=dict(
            title="Variance expliquée par l'indice ESCS (%)",
            range=[0, float(df_max["variance_pct"].max()) + 3],
        ),
        yaxis=dict(
            categoryorder="array",
            categoryarray=["PISA 2025", "PISA 2022", "PISA 2018", "PISA 2015"],
        ),
        legend=dict(orientation="h", y=-0.22, x=0.5, xanchor="center"),
        height=420,
        width=720,
        template="simple_white",
    )

    mo.vstack([mo.hstack([matiere_filter, perimetre_filter]), fig])
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 5 - Observations

    Sur l'ensemble des trois matières, la part de la variance expliquée par l'origine sociale en France reste nettement au-dessus de la moyenne OCDE (et UE) entre 2015 et 2022, autour de 20 % en mathématiques et en sciences contre 12 à 15 % en moyenne.

    En 2025, l'indicateur baisse dans presque tous les pays (et particulièrement en France, autour de 14,8 % en maths et 10,8 % en lecture), tout en restant au-dessus de la moyenne internationale.

    Dans son rapport ([*PISA 2025 Results (Volume I)*, **Annexe A1**](https://www.oecd.org/en/publications/pisa-2025-results-volume-i_73451bc5-en/full-report.html)), l'OCDE constate également cette réduction de l'écart socio-économique (qui se traduit par la
    baisse de variance expliquée) et l'interprète par une baisse plus marquée des scores chez les élèves issus de milieux favorisés (-> *"a group of students from relatively affluent families, but who struggle academically"*)

    **Point de vigilance méthodologique** : cette baisse en 2025 peut être due, en grande partie, à une modification de l'indice ESCS (*Economic, Social and Cultural Status*) par l'OCDE.
    Un article académique sorti en septembre 2026 ([*working paper* :  "Explaining the learning decline in PISA 2025 by socioeconomic quartiles through methodological changes" d'EsadeEcPol et Innovamat, Cobreros et al.](https://www.innovamat.com/wp-content/uploads/2026/09/PISA2025_WP.pdf)) traite les changements dans les questions sur les biens du foyer, qui étaient
    a priori historiquement très corrélées aux résultats scolaires. Je n'ai pas encore lu l'article dans son intégralité, donc sujet à creuser davantage.

    En parallèle, pour expliquer la baisse globale des résultats, le ministère de l'Education nationale évoque ici ([education.gouv.fr](https://www.education.gouv.fr/pisa-2025-une-baisse-des-resultats-commune-l-ocde-un-relevement-poursuivre-505690), publié le 08/09/2026) 
    que la baisse globale des résultats "s’explique notamment par des facteurs extérieurs aux systèmes éducatifs nationaux : l’exposition croissante aux écrans et aux réseaux sociaux, l'utilisation du téléphone portable à des fins de loisirs dans les établissements et 
    le recul du suivi de la scolarité par les parents."

    A voir donc à quel point il faut interpréter l'évolution 2022 → 2025 de la variance expliquée avec prudence plutôt que comme une diminution réelle des inégalités sociales.
    """)
    return


if __name__ == "__main__":
    app.run()
