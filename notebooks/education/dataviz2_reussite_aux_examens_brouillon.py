import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium")


@app.cell
def _():
    from pprint import pprint

    import altair as alt
    import marimo as mo
    import polars as pl
    import requests

    return alt, mo, pl, pprint, requests


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Structuration du notebook

    ## Objet du notebook
    Analyse des jeux de données proposés pour la dataviz 2 : "Privé VS Public - Les différences de résultats aux examens".

    ## Sources

    Toutes sur [data.education.gouv.fr](https://data.education.gouv.fr) :

    - [Réussite au baccalauréat selon l’origine sociale](https://data.education.gouv.fr/explore/assets/fr-en-reussite-au-baccalaureat-origine-sociale/)
    - Indices de position sociale des collèges : [2016-2021](https://data.education.gouv.fr/explore/assets/fr-en-ips_colleges/), [2022](https://data.education.gouv.fr/explore/assets/fr-en-ips-colleges-ap2022/), [2023+](https://data.education.gouv.fr/explore/assets/fr-en-ips-colleges-ap2023/)
    - [Indicateurs de valeur ajoutée des collèges](https://data.education.gouv.fr/explore/assets/fr-en-indicateurs-valeur-ajoutee-colleges/)
    - [Établissements de l'éducation prioritaire](https://data.education.gouv.fr/explore/assets/fr-en-etablissements-ep/)
    - [Résultats consolidés aux évaluations nationales de début de sixième par établissement](https://data.education.gouv.fr/explore/assets/fr-en-evaluations_nationales_6eme_par_etablissement/)
    - [Les personnels dans les établissements du second degré](https://data.education.gouv.fr/explore/assets/fr-en-indicateurs_personnels_etablissements2d/)

    ## Plan

    Recherche de données pertinentes découpée en deux phases. Voir la table des matières latérale (outline) pour le découpage précis.

    1. Phase 1 : Recherche d'indicateurs strictement dans le périmètre de l'intitulé
    2. Phase 2 : Extension de la recherche à d'autres indicateurs suite à la phase 1
    3. Phase 3 : Recherche d'indicateurs alternatifs dans le domaine de l'éducation (moyens humains et matériels par exemple)
    """)


@app.cell
def _(requests):
    # Utilitaire pour récupérer les données
    def fetch_file(url):
        response = requests.get(url)
        response.raise_for_status()

        return response.content

    return (fetch_file,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # 1. Phase 1 : Recherche d'indicateurs strictement dans le périmètre de l'intitulé

    ## 1.1. Jeux de données retenus

    On se concentre sur les résultats aux examens ou les indicateurs de valeurs ajoutée au niveau collège. On utilise additionnellement les indices de position sociale moyens des établissements pour filtrer les établissements comparés.

    On utilise donc les jeux de données :

    - Indices de position sociale des collèges : [2016-2021](https://data.education.gouv.fr/explore/assets/fr-en-ips_colleges/), [2022](https://data.education.gouv.fr/explore/assets/fr-en-ips-colleges-ap2022/), [2023+](https://data.education.gouv.fr/explore/assets/fr-en-ips-colleges-ap2023/)
    - [Indicateurs de valeur ajoutée des collèges](https://data.education.gouv.fr/explore/assets/fr-en-indicateurs-valeur-ajoutee-colleges/)

    ## 1.2. Présentation rapide des deux jeux de données

    ### 1.2.1. Données sur les indices de position sociale des collèges
    """)


@app.cell
def _(fetch_file, pl):
    # URLs des fichiers Parquet
    url_parquet_2016_2021 = "https://data.education.gouv.fr/api/explore/v2.1/catalog/datasets/fr-en-ips_colleges/exports/parquet/?lang=fr&timezone=Europe%2FParis"
    url_parquet_2022 = "https://data.education.gouv.fr/api/explore/v2.1/catalog/datasets/fr-en-ips-colleges-ap2022/exports/parquet/?lang=fr&timezone=Europe%2FParis"
    url_parquet_2023_ = "https://data.education.gouv.fr/api/explore/v2.1/catalog/datasets/fr-en-ips-colleges-ap2023/exports/parquet/?lang=fr&timezone=Europe%2FParis"

    # Récupération des données et intégration dans un dataset
    df_ips_2016_2021 = pl.read_parquet(fetch_file(url_parquet_2016_2021))
    df_ips_2022 = pl.read_parquet(fetch_file(url_parquet_2022))
    df_ips_2023_ = pl.read_parquet(fetch_file(url_parquet_2023_))

    # Regroupement des données des trois dataset et description du dataset global
    cols_rename_df_ips_2016_2021 = {"nom_de_l_etablissment": "nom_de_l_etablissement"}
    cols_rename_df_ips_2022 = {"nom_de_l_etablissment": "nom_de_l_etablissement"}

    df_ips = pl.concat(
        [
            df_ips_2016_2021.rename(cols_rename_df_ips_2016_2021),
            df_ips_2022.rename(cols_rename_df_ips_2022),
            df_ips_2023_,
        ],
        how="diagonal_relaxed",
    )
    return df_ips, df_ips_2016_2021, df_ips_2022, df_ips_2023_


@app.cell
def _(df_ips_2016_2021, df_ips_2022, df_ips_2023_, pprint):
    # Liste des colonnes des différents datasets, et des colonnes communes
    cols_ips_2016_2021 = df_ips_2016_2021.columns
    cols_ips_2022 = df_ips_2022.columns
    cols_ips_2023_ = df_ips_2023_.columns

    common_cols_ips = list(
        set(cols_ips_2016_2021) & set(cols_ips_2022) & set(cols_ips_2023_)
    )

    cols = [cols_ips_2016_2021, cols_ips_2022, cols_ips_2023_, common_cols_ips]

    pprint(cols)


@app.cell
def _(df_ips):
    # Description du dataset global
    df_ips.describe()


@app.cell
def _(df_ips, mo):
    # Affichage dans l'explorateur de table Marimo
    mo.ui.table(df_ips)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    On remarque que la liste des données disponibles est différente selon le jeu et donc selon les périodes couvertes :

    - seul le jeu de l'année 2022 donne les effectifs des établissements ;
    - à partir de l'année 2023, on dispose des IPS moyens par secteur (public ou privé) au niveau d'un département, d'une région académique, du pays... On peut les reconstruire pour l'année 2022 grâce aux données sur les effectifs mais par pour les années antérieures.

    On a dans tous les cas, pour chaque établissement, par année : son IPS et l'écart-type de son IPS.
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 1.2.2 Données sur les indicateurs de valeur ajoutée des collèges
    """)


@app.cell
def _(fetch_file, pl):
    # URL du fichier parquet
    url_iva = "https://data.education.gouv.fr/api/explore/v2.1/catalog/datasets/fr-en-indicateurs-valeur-ajoutee-colleges/exports/parquet/?lang=fr&timezone=Europe%2FParis"

    # Récupération des données et constitution d'un dataset
    df_iva = pl.read_parquet(fetch_file(url_iva))
    return (df_iva,)


@app.cell
def _(df_iva):
    # Description du dataset
    df_iva.describe()


@app.cell
def _(df_iva, mo):
    # Affichage dans l'explorateur de table Marimo
    mo.ui.table(df_iva)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Contrairement à ce que laisse penser le titre du dataset, on retrouve d'autres informations que des indicateurs de valeur ajoutée.

    Pour chaque session du brevet, on retrouve, pour chaque établissement, en ce qui concerne la série générale :

    - le nombre de candidats ;
    - le taux de réussite, la note moyenne à l'écrit et le nombre de mentions de chaque type, **uniquement si l'établissement compte plus de 20 candidats** ;
    - les *indicateurs de valeur ajoutée* pour le taux de réussite et la note moyenne à l'écrit, **uniquement si l'établissement compte plus de 40 candidats** ;
    - le taux d'accès de la sixième à la troisième (taux d'élèves restés dans l'établissement tout leur parcours).

    Pour la série professionnelle (SEGPA), on dispose de moins d'informations (pas d'indicateur de valeur ajoutée notamment).

    La documentation méthodologique sur l'élaboration des indicateurs de valeur ajoutée par le ministère est disponible ici : https://data.education.gouv.fr/explore/assets/fr-en-indicateurs-valeur-ajoutee-colleges/ (voir le résumé et les guides méthodologiques téléchargeables).
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 1.3. Réflexions sur les exploitations et croisements possibles

    ### 1.3.1. Difficultés et enjeux

    #### Différence de sociologie entre public et privé

    La comparaison des résultats au brevet entre public et privé est très probablement biaisée par le fait que les deux groupes d'établissements n'accueillent pas globalement la même sociologie d'élèves.

    #### Utilisation de l'*indice de position sociale* pour comparer les établissements comparables

    Le filtrage des établissements par tranche d'*indice de position sociale* pourrait corriger ce biais. Mais il y a plusieurs éléments qui font que cela ne suffit probablement pas à établir une comparaison *objective* :

    - Deux établissements ayant le même IPS moyen peuvent avoir des écarts-types sur l'IPS très différents, donc un niveau de mixité sociale très différent.
    - L'indice de position sociale est basé sur la catégorie socioprofessionnelle des tuteurs et ne permet pas à lui seul de juger des facteurs familiaux de réussite d'un élève. *Par exemple, dans un milieu socioculturel très défavorisé, probablement considéré comme moins favorable à la réussite des élèves, on peut penser qu'une très grande majorité des parents qui font le choix de mettre leur enfant dans l'enseignement privé (ce qui est une démarche active) sont des parents qui accompagnent activement la scolarité de leur enfant, donc que cet échantillon ne reflète pas l'implication moyenne des parents dans l'ensemble de ce milieu socioculturel. Cela signifierait qu'à IPS faible et équivalent, le facteur familial de réussite d'un élève serait plus élevé dans le privé que dans le public, indépendamment de la qualité de l'enseignement et de l'accompagnement dispensé dans l'établissement.*

    #### Utilisation des *indicateurs de valeur ajoutée*

    Les *indicateurs de valeurs* ajoutée fournis dans les données sont censés corriger les biais des résultats bruts aux examens en comparant la réussite effective de chaque élève à la réussite moyenne des élèves présentant des conditions d'apprentissage similaires (facteurs personnels, et facteurs liés au profil sociologique des élèves qui fréquentent l'établissement). Ils sont donc censés indiquer si l'établissement tire l'élève vers le haut ou vers le bas par rapport à ce qui pourrait être attendu dans ces conditions.

    Cependant, on ne maîtrise pas la construction de ces indicateurs et la méthodologie de construction reste peu détaillée.
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 1.3.2 Propositions de visualisations à tester

    #### Visualisation A. Comparaison des résultats aux examens pour une tranche d'IPS donnée

    **Principe**

    Par tranche d’IPS, comparer, sur une zone géographique donnée (département, région académique, France entière), les résultats au brevet en série générale entre le groupe d’établissements privés et le groupe d’établissements publics dont l’IPS moyen est dans cette tranche (taux de réussite, note à l'écrit, nombre de mentions de chaque type).

    **Intérêt**

    Voir si, à IPS équivalent, les établissements privés ont un taux de réussite aux examens supérieur aux établissements publics.

    **Difficultés**

    - On ne travaille pas par rapport à l'IPS de chaque élève, mais par rapport aux valeurs moyennes de l'IPS sur l'établissement. Regarder les biais que cela peut produire sur l'affichage et la compréhension des résultats.
    - Comme dit plus haut, l'IPS moyen seul peut cacher des écarts plus ou moins importants au sein de l'établissement.

    #### Visualisation B. Comparaison des indicateurs de valeur ajoutée

    **Principe**

    Comparer, sur une zone géographique donnée (commune, département, région académique, France entière), les indicateurs de valeur ajoutée des établissements entre les groupes des établissements publics et privés de la zone.

    **Intérêt**

    Voir si, dans une zone géographique donnée, les établissements privés ont davantage de valeur ajoutée que les établissements publics, selon les indicateurs définis par le gouvernement.

    **Difficultés**

    - Comme dit plus haut, on ne maîtrise pas les critères de définition des indicateurs de valeur ajoutée.
    - Selon la zone géographique sélectionnée, on pourrait se retrouver à comparer ces indicateurs de valeur ajoutée sur deux groupes d'établissements touchant des élèves avec des IPS très différents voire disjoints (exemple : zone géographique où l'enseignement privé ne s'adresse qu'à une tranche extrêmement favorisée de la population, tandis que l'enseibnement public ne capte aucun élève issu de ces tranches d'IPS). **Il pourrait d'ailleurs être intéressant de voir les zones où les IPS++ font sécession en termes d'éducation!**
    - Si on tavaille, comme pour la piste précdente, en ne comparant que les établissements dont l'IPS moyen se trouve dans une tranche donnée d'IPS, on peut retrouver le même problème d'origine disjointe des élèves, mais en terme géographique *Par exemple : un filtrage par IPS faible dans une zone comportant une banlieue pauvre désertée par les services publics, où les établissements publics dysfonctionnent donc IVA fortement négatif ; les établissements publics correspondant à cet IPS se trouveront principalement dans cette zone dysfonctionnelle, tandis que les établissements privés avec cet IPS (s'ils existent) peuvent se trouver hors de cette zone sinistrée donc ne pas toucher les mêmes populations (exemple : établissement privé touchant pour une raison ou une autre principalement des IPS faibles, mais recrutant dans les parties rurales de la zone sélectionnée).*

    **Proposition : tester avec et sans filtrage par IPS**

    On fait deux cas :
    - la visualisation B1 se fait tous IPS confondus
    - dans la visualisation B2 on rajoute le filtrage par IPS
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 1.4 Essais sur les visualisations

    Attention : l'action sur les filtres a des effets sur l'ensemble des visualisations de cette partie...
    """)


@app.cell
def _(df_ips, df_iva, pl):
    # Nettoyage de la dataframe IVA pour supprimer les colonnes inutiles
    df_iva_cleaned = df_iva  # On conserve toutes les colonnes pour le moment

    # Ajout pour chaque établissement de l'IPS moyen pour l'année de la session (même si cet IPS moyen concerne également les autres années)
    df_iva_with_ips = df_iva_cleaned.join(
        df_ips.select(["rentree_scolaire", "uai", "ips"]),
        left_on=["uai", pl.col("session").dt.year()],
        right_on=["uai", pl.col("rentree_scolaire").str.slice(-4).cast(pl.Int32)],
        how="left",
    )

    df_iva_with_ips.describe()
    return (df_iva_with_ips,)


@app.cell
def _(alt, pl):
    # Utilitaire pour construire des diagrammes à moustaches comparatifs
    def box_plots(
        dataframe,  # A polar dataframe pl.DataFrame
        title: str,
        data_col: str,
        data_title: str,
        key: str,
        key_type: str,
        key_title: str,
    ):  # Returns a alt.Chars
        """Génère une série de diagrammes à moustaches pour chaque groupe basé sur la clef (key) fournie.

        Args:
            dataframe: Le dataframe Polars contenant les données sources
            title: Le titre de la visualisation
            data_col: La colonne contenant les données numériques à partir desquelles construire le diagramme à moustaches
            data_title: Le titre de l'axe Y de la visualisation
            key: La clef de groupement pour constituer les différents diagrammes à moustaches
            key_type: Le type de données pour Altair (N: Nominal, sans ordre; Q: quantitatif, ...)
            key_title: Le titre de l'axe X de la visualisation

        """
        df_stats = dataframe.group_by(key).agg(
            pl.col(data_col).min().alias("min"),
            pl.col(data_col).quantile(0.10).alias("d1"),
            pl.col(data_col).quantile(0.25).alias("q1"),
            pl.col(data_col).median().alias("median"),
            pl.col(data_col).quantile(0.75).alias("q3"),
            pl.col(data_col).quantile(0.90).alias("d9"),
            pl.col(data_col).max().alias("max"),
            pl.col(data_col).mean().alias("mean"),
        )

        base = alt.Chart(df_stats).encode(
            x=alt.X(key + ":" + key_type, title=key_title)
        )
        whiskers = base.mark_rule().encode(y=alt.Y("d1:Q", title=data_title), y2="d9:Q")
        d1 = base.mark_tick(color="black", size=15).encode(y="d1:Q")
        d9 = base.mark_tick(color="black", size=15).encode(y="d9:Q")
        box = base.mark_bar(size=40).encode(
            y="q1:Q", y2="q3:Q", color=alt.Color(key + ":" + key_type, legend=None)
        )
        median = base.mark_tick(color="white", size=40, thickness=2).encode(
            y="median:Q"
        )
        min = base.mark_point(color="black", size=40, filled=True).encode(y="min:Q")
        max = base.mark_point(color="black", size=40, filled=True).encode(y="max:Q")
        mean = base.mark_point(
            shape="diamond", color="white", filled=True, size=60
        ).encode(y="mean:Q")

        chart = (whiskers + d1 + d9 + box + median + mean + min + max).properties(
            width=350,
            height=250,
            title=title,
        )

        return chart

    return (box_plots,)


@app.cell
def _(df_iva, mo, pl):
    # Widget de filtrage par département
    department_options = dict(
        df_iva.select(
            [
                pl.format(
                    "{} ({})", pl.col("departement"), pl.col("code_departement")
                ).alias("label"),
                "code_departement",
            ]
        )
        .unique()
        .sort("code_departement")
        .iter_rows()
    )
    department_filter = mo.ui.multiselect(
        options=department_options,
        value=list(department_options.keys()),
        label="Département",
    )

    # Widget de filtrage par thème (taux de réussite, note) pour l'indicateur de valeur ajoutée
    TAUX_DE_REUSSITE = "Taux de réussite"
    NOTE = "Note"

    theme_filter = mo.ui.multiselect(
        options=[TAUX_DE_REUSSITE, NOTE],
        value=[TAUX_DE_REUSSITE],
        label="Thème",
        max_selections=1,
    )

    # Widget de filtrage par session
    sessions_options = {
        str(s.year): s for s in df_iva["session"].unique().sort().to_list()
    }
    session_filter = mo.ui.multiselect(
        options=sessions_options, value=["2025"], label="Session"
    )

    # Widget de filtrage par tranche d'IPS
    ips_options = {f"{i}-{i + 10}": (i, i + 10) for i in range(40, 170, 10)}
    ips_filter = mo.ui.multiselect(
        options=ips_options,
        value=list(ips_options.keys()),
        label="Indice de position sociale moyen de l'établissement",
    )
    return (
        TAUX_DE_REUSSITE,
        department_filter,
        ips_filter,
        session_filter,
        theme_filter,
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 1.4.1. Visualisation A. Comparaison des résultats aux examens pour une tranche d'IPS donnée
    """)


@app.cell
def _(
    alt,
    department_filter,
    df_iva_with_ips,
    ips_filter,
    mo,
    pl,
    session_filter,
):
    COLUMNS_TO_COMPARE = [
        "taux_de_reussite_g",
        "note_a_l_ecrit_g",
        "taux_mentions_ab_g",
        "taux_mentions_b_g",
        "taux_mentions_tb_g",
    ]

    df_iva_with_ips_filtered_for_vizA = (
        df_iva_with_ips.filter(
            pl.col("code_departement").is_in(department_filter.value)
        )
        .filter(pl.col("session").is_in(session_filter.value))
        .filter(
            pl.any_horizontal(
                [
                    pl.col("ips").is_between(low, high, closed="left")
                    for low, high in ips_filter.value
                ]
            )
            if ips_filter.value
            else pl.col("ips").eq(0.0)
        )
    )

    df_for_vizA = (
        df_iva_with_ips_filtered_for_vizA.with_columns(
            [
                (pl.col("nb_mentions_ab_g") / pl.col("nb_candidats_g") * 100).alias(
                    "taux_mentions_ab_g"
                ),
                (pl.col("nb_mentions_b_g") / pl.col("nb_candidats_g") * 100).alias(
                    "taux_mentions_b_g"
                ),
                (pl.col("nb_mentions_tb_g") / pl.col("nb_candidats_g") * 100).alias(
                    "taux_mentions_tb_g"
                ),
            ]
        )
        .group_by("secteur")
        .agg(
            [
                (
                    (pl.col(c) * pl.col("nb_candidats_g")).sum()
                    / pl.col("nb_candidats_g").filter(pl.col(c).is_not_null()).sum()
                ).alias(c)
                for c in COLUMNS_TO_COMPARE
            ]
        )
        .unpivot(
            index="secteur",
            on=COLUMNS_TO_COMPARE,
            variable_name="indicator",
            value_name="value",
        )
    )

    # On calcule le nombre d'établissements de chaque type une fois les filtres appliqués
    number_of_public_colleges_A = df_iva_with_ips_filtered_for_vizA.filter(
        pl.col("secteur").eq("PU")
    ).height
    number_of_private_colleges_A = df_iva_with_ips_filtered_for_vizA.filter(
        pl.col("secteur").eq("PR")
    ).height

    chart_A = (
        alt.Chart(df_for_vizA)
        .mark_bar()
        .encode(
            x=alt.X("secteur:N", title=None, axis=alt.Axis(labelAngle=0)),
            y=alt.Y("value:Q", title="Moyenne pondérée"),
            color=alt.Color("secteur:N", title="Secteur (public ou privé)"),
            column=alt.Column(
                "indicator:N",
                title=None,
                header=alt.Header(labelFontSize=13, labelFontWeight="bold"),
            ),
            tooltip=[
                "secteur",
                "indicator",
                alt.Tooltip("value:Q", title="Moyenne pondérée", format=".2f"),
            ],
        )
        .properties(width=180, height=250)
        .resolve_scale(y="independent")
    )

    mo.vstack(
        [
            department_filter,
            session_filter,
            ips_filter,
            f"Nombre d'établissements privés : {number_of_private_colleges_A}",
            f"Nombre d'établissements publics : {number_of_public_colleges_A}",
            chart_A,
        ]
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 1.4.2. Visualisation B1. Comparaison des indicateurs de valeur ajoutée sans filtrage par IPS

    On compare les **indicateurs de valeur ajoutée** des établissements pour le taux de réussite en filière générale, filtrage par département (pour cette visualisation de test), sans tenir compte des indices de position sociale.
    """)


@app.cell
def _(
    TAUX_DE_REUSSITE,
    box_plots,
    department_filter,
    df_iva,
    mo,
    pl,
    session_filter,
    theme_filter,
):
    INDICE_VALEUR_AJOUTEE = (
        "va_du_taux_de_reussite_g"
        if TAUX_DE_REUSSITE in theme_filter.value
        else "va_de_la_note_g"
    )
    NB_CANDIDATS = "nb_candidats_g"

    # On filtre en fonction des départements et des années sélectionnées
    df_iva_filtered = df_iva.filter(
        pl.col("code_departement").is_in(department_filter.value)
    ).filter(pl.col("session").is_in(session_filter.value))

    # Pour pondérer l'IVA de chaque établissement par le nombre de candidats, on duplique les lignes et on calcule les indicateurs dans polars
    df_eleves = (
        df_iva_filtered.select(["secteur", INDICE_VALEUR_AJOUTEE, NB_CANDIDATS])
        .with_columns(pl.col(INDICE_VALEUR_AJOUTEE).repeat_by(pl.col(NB_CANDIDATS)))
        .explode(INDICE_VALEUR_AJOUTEE)
    )

    # On calcule le nombre d'établissements de chaque type une fois les filtres appliqués
    number_of_public_colleges_B1 = df_iva_filtered.filter(
        pl.col("secteur").eq("PU")
    ).height
    number_of_private_colleges_B1 = df_iva_filtered.filter(
        pl.col("secteur").eq("PR")
    ).height

    chart = box_plots(
        df_eleves,
        title="Valeur ajoutée apportée aux élèves selon le secteur de scolarisation (public ou privé)",
        data_col=INDICE_VALEUR_AJOUTEE,
        data_title="Valeur ajoutée apportée à l'élève",
        key="secteur",
        key_type="N",
        key_title="Secteur de scolarisation",
    )

    mo.vstack(
        [
            department_filter,
            theme_filter,
            session_filter,
            f"Nombre d'établissements privés : {number_of_private_colleges_B1}",
            f"Nombre d'établissements publics : {number_of_public_colleges_B1}",
            chart,
        ]
    )
    return INDICE_VALEUR_AJOUTEE, NB_CANDIDATS


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 1.4.3. Visualisation B2. Comparaison des indicateurs de valeur ajoutée pour une tranche d'IPS donnée

    On ajoute en fait uniquement le fitre d'IPS à la visualisation V1.
    """)


@app.cell
def _(
    INDICE_VALEUR_AJOUTEE,
    NB_CANDIDATS,
    box_plots,
    department_filter,
    df_iva_with_ips,
    ips_filter,
    mo,
    pl,
    session_filter,
    theme_filter,
):
    # On filtre en fonction des départements et des années sélectionnées
    df_iva_with_ips_filtered = (
        df_iva_with_ips.filter(
            pl.col("code_departement").is_in(department_filter.value)
        )
        .filter(pl.col("session").is_in(session_filter.value))
        .filter(
            pl.any_horizontal(
                [
                    pl.col("ips").is_between(low, high, closed="left")
                    for low, high in ips_filter.value
                ]
            )
            if ips_filter.value
            else pl.col("ips").eq(0.0)
        )
    )

    # Pour pondérer l'IVA de chaque établissement par le nombre de candidats, on duplique les lignes et on calcule les indicateurs dans polars
    df_eleves_B2 = (
        df_iva_with_ips_filtered.select(
            ["secteur", INDICE_VALEUR_AJOUTEE, NB_CANDIDATS]
        )
        .with_columns(pl.col(INDICE_VALEUR_AJOUTEE).repeat_by(pl.col(NB_CANDIDATS)))
        .explode(INDICE_VALEUR_AJOUTEE)
    )

    # On calcule le nombre d'établissements de chaque type une fois les filtres appliqués
    number_of_public_colleges_B2 = df_iva_with_ips_filtered.filter(
        pl.col("secteur").eq("PU")
    ).height
    number_of_private_colleges_B2 = df_iva_with_ips_filtered.filter(
        pl.col("secteur").eq("PR")
    ).height

    chart_B2 = box_plots(
        df_eleves_B2,
        title="Valeur ajoutée apportée aux élèves selon le secteur de scolarisation (public ou privé)",
        data_col=INDICE_VALEUR_AJOUTEE,
        data_title="Valeur ajoutée apportée à l'élève",
        key="secteur",
        key_type="N",
        key_title="Secteur de scolarisation",
    )

    mo.vstack(
        [
            department_filter,
            theme_filter,
            session_filter,
            ips_filter,
            f"Nombre d'établissements privés : {number_of_private_colleges_B2}",
            f"Nombre d'établissements publics : {number_of_public_colleges_B2}",
            chart_B2,
        ]
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 1.5 Conclusion

    Dans la plupart des cas, la comparaison entre établissements publics et privés, même filtrée par IPS, est à l'avantage du privé.

    Ceci, que l'on regarde les résultats bruts (note, taux de réussite, taux de mentions) ou les indicateurs de valeur ajoutée.

    Seule la comparaison sur des IPS très élevés peut montrer, selon les critères de filtrage, un léger avantage du public sur le privé au niveau des résultats, mais avec des comparaisons entre deux groupes ayant un nombre très différent d'établissements.

    Le filtrage par IPS permet probablement de comparer des établissements qui sont davantage comparables, mais rappelons :

    - qu'il ne s'agit que de l'IPS moyen de l'établissement (on ne lie pas chaque résultat à l'IPS de l'élève, mais à celui de son établissement) ;
    - que cet IPS est calculé sur l'ensemble des élèves de l'établissement et non uniquement ceux qui passent le brevet ;
    - que partir du principe que seul l'IPS détermine la qualité du contexte personnel de l'élève par rapport à ses études est probablement très réducteur.
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # 2. Phase 2 : Extension de la recherche à d'autres indicateurs suite à la phase 1

    ## 2.1 Motivation

    En raison des biais et inconvénients des visualisations précédentes, et suite à la réunion du 2 décembre avec Marine (PO) et Axel (Tech lead) il a été décidé de tester d'autres visualisations.

    Idée : utiliser des nuages de points pour mettre en évidence l'écart de réussite entre élèves entre public et privé, en fonction de l'IPS moyen des établissements. Pour montrer le creusement des écarts, on peut utiliser les résultats aux évaluations d'entrée en sixième d'une part, et les notes écrites au brevet en série générale d'autre part, pour une même cohorte d'élèves.

    Autre idée : Regarder en parallèle le taux d'accès de la 6è à la 3è de chaque établissement

    ## 2.2 Jeux de données retenus

    On se base sur les jeux de données suivants :

    - indicateurs de valeur ajoutée des collèges, qui comportent la note moyenne à l'écrit au brevet et le taux d'accès de la 6è à la 3è, couplé aux indices de position sociale des collèges ;
    - résultats consolidés aux évaluations nationales de début de sixième par établissement, couplé aux indices de position sociale des collèges ;
    - établissements de l'éducation prioritaire.
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 2.3 Préparation des jeux de données
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 2.3.1 Récupération des données sur les établissements de l'éducation prioritaire
    """)


@app.cell
def _(fetch_file, pl):
    url_eep = "https://data.education.gouv.fr/api/explore/v2.1/catalog/datasets/fr-en-etablissements-ep/exports/parquet/?lang=fr&timezone=Europe%2FParis"

    df_eep = pl.read_parquet(fetch_file(url_eep))

    df_eep = df_eep.with_columns(
        pl.col("ep_2022_2023").replace(
            {
                "HORS EP": None,
            }
        )
    )

    df_eep
    return (df_eep,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 2.3.1 Résultats consolidés aux évaluations nationales de début de sixième en 2021 avec ajout de l'IPS et du statut REP
    """)


@app.cell
def _(fetch_file, pl):
    url_en = "https://data.education.gouv.fr/api/explore/v2.1/catalog/datasets/fr-en-evaluations_nationales_6eme_par_etablissement/exports/parquet/?lang=fr&timezone=Europe%2FParis"

    df_en = pl.read_parquet(fetch_file(url_en))

    # Conversion de la colonne score_moyen (str) en int
    df_en = df_en.with_columns(pl.col("score_moyen").cast(pl.Int64))

    df_en
    return (df_en,)


@app.cell
def _(df_eep, df_en, df_ips, pl):
    # Ajout pour chaque établissement de l'IPS moyen pour l'année de la session (même si cet IPS moyen concerne également les autres années)
    df_en_with_ips = df_en.join(
        df_ips.select(["rentree_scolaire", "uai", "ips"]),
        left_on=["uai", pl.col("annee").dt.year()],
        right_on=["uai", pl.col("rentree_scolaire").str.slice(0, 4).cast(pl.Int32)],
        how="left",
    )

    # Ajout pour chaque établissement du statut REP
    df_en_with_ips_and_rep = df_en_with_ips.join(
        df_eep.select(["uai", "ep_2022_2023"]),
        left_on=["uai"],
        right_on=["uai"],
        how="left",
    )

    # On fait la moyenne des scores en français et mathématiques pour cette visualisation de test
    df_en_with_ips_and_rep_2021 = (
        df_en_with_ips_and_rep.filter(pl.col("caracteristique").eq("Ensemble"))
        # .filter(pl.col("discipline").eq("Mathématiques"))
        .filter(pl.col("annee").dt.year().eq(2021))
        .group_by(
            [
                "uai",
                "libelle_secteur",
                "ips",
                "code_departement",
                "libelle_departement",
                "ep_2022_2023",
            ],
            maintain_order=True,
        )
        .agg(
            pl.col("score_moyen").mean(),
        )
    )

    df_en_with_ips_and_rep_2021.describe()
    return (df_en_with_ips_and_rep_2021,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 2.3.2 Note moyenne à l'écrit au brevet et taux d'accès de la 6è à la 3è pour la session 2025 avec IPS
    """)


@app.cell
def _(df_eep, df_iva_with_ips, pl):
    # Jeu de données pour la note moyenne à l'écrit au brevet couplée à l'IPS de l'établissement pour l'année 2025
    df_iva_with_ips_2025 = df_iva_with_ips.filter(pl.col("session").dt.year().eq(2025))

    # Ajout pour chaque établissement du statut REP
    df_iva_with_ips_and_rep_2025 = df_iva_with_ips_2025.join(
        df_eep.select(["uai", "ep_2022_2023"]),
        left_on=["uai"],
        right_on=["uai"],
        how="left",
    )

    df_iva_with_ips_and_rep_2025.describe()
    return (df_iva_with_ips_and_rep_2025,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 2.4 Visualisations
    """)


@app.cell
def _(
    alt,
    department_filter,
    df_en_with_ips_and_rep_2021,
    df_iva_with_ips_and_rep_2025,
    mo,
    pl,
):
    df_en_with_ips_and_rep_2021_filtered = df_en_with_ips_and_rep_2021.filter(
        pl.col("code_departement").is_in(department_filter.value)
    )
    df_iva_with_ips_and_rep_2025_filtered = df_iva_with_ips_and_rep_2025.filter(
        pl.col("code_departement").is_in(department_filter.value)
    )

    cloud_chart_1 = df_en_with_ips_and_rep_2021_filtered.plot.point(
        x="ips",
        y=alt.Y("score_moyen", scale=alt.Scale(domain=[0, 400])),
        fill="libelle_secteur",
        stroke=alt.Stroke(
            "ep_2022_2023",
            scale=alt.Scale(
                domain=["REP", "REP+", None], range=["#00ff00", "#ff0000", "#ffffff"]
            ),
        ),
    ).properties(
        title="IPS et score moyen aux évaluations nationales d'entrée en sixième rentrée 2021",
        width=350,
        height=350,
    )

    cloud_chart_2 = df_iva_with_ips_and_rep_2025_filtered.plot.point(
        x="ips",
        y=alt.Y("note_a_l_ecrit_g", scale=alt.Scale(domain=[0, 20])),
        fill="secteur",
        stroke=alt.Stroke(
            "ep_2022_2023",
            scale=alt.Scale(
                domain=["REP", "REP+", None], range=["#00ff00", "#ff0000", "#ffffff"]
            ),
        ),
    ).properties(
        title="IPS et note moyenne à l'écrit au brevet session 2025",
        width=350,
        height=350,
    )

    cloud_chart_3 = df_iva_with_ips_and_rep_2025_filtered.plot.point(
        x="ips",
        y="taux_d_acces_6eme_3eme",
        fill="secteur",
        stroke=alt.Stroke(
            "ep_2022_2023",
            scale=alt.Scale(
                domain=["REP", "REP+", None], range=["#00ff00", "#ff0000", "#ffffff"]
            ),
        ),
    ).properties(
        title="IPS et taux d'accès de la sixième à la troisième", width=350, height=350
    )

    mo.vstack(
        [
            department_filter,
            mo.hstack(
                [mo.ui.altair_chart(cloud_chart_1), mo.ui.altair_chart(cloud_chart_2)]
            ),
            mo.ui.altair_chart(cloud_chart_3),
        ]
    )
    return (
        df_en_with_ips_and_rep_2021_filtered,
        df_iva_with_ips_and_rep_2025_filtered,
    )


@app.cell
def _(
    df_en_with_ips_and_rep_2021_filtered,
    df_iva_with_ips_and_rep_2025_filtered,
    pl,
):
    # Explorations supplémentaires : Mise en relation du taux de réussite, de la progression entre entrée et sortie du collège et du statut REP/REP+ avec le taux d'accès de la sixième à la troisième

    df_mixed_filtered_by_department = (
        df_en_with_ips_and_rep_2021_filtered.join(
            df_iva_with_ips_and_rep_2025_filtered,
            left_on=["uai"],
            right_on=["uai"],
            how="left",
        )
        .with_columns(
            (pl.col("score_moyen") * 100 / 400).alias("eval_entree_normalisee"),
            (pl.col("note_a_l_ecrit_g") * 100 / 20).alias("eval_sortie_normalisee"),
        )
        .with_columns(
            (pl.col("eval_sortie_normalisee") - pl.col("eval_entree_normalisee")).alias(
                "progression_normalisee"
            )
        )
    )

    df_mixed_filtered_by_department
    return (df_mixed_filtered_by_department,)


@app.cell
def _(
    alt,
    department_filter,
    df_mixed_filtered_by_department,
    ips_filter,
    mo,
    pl,
):
    df_mixed_filtered = df_mixed_filtered_by_department.filter(
        pl.any_horizontal(
            [
                pl.col("ips").is_between(low, high, closed="left")
                for low, high in ips_filter.value
            ]
        )
        if ips_filter.value
        else pl.col("ips").eq(0.0)
    )

    df_mixed_filtered_by_department

    cloud_chart_4 = df_mixed_filtered.plot.point(
        x="taux_d_acces_6eme_3eme",
        y="progression_normalisee",
        fill="secteur",
        stroke=alt.Stroke(
            "ep_2022_2023",
            scale=alt.Scale(
                domain=["REP", "REP+", None], range=["#00ff00", "#ff0000", "#ffffff"]
            ),
        ),
    ).properties(
        title="Taux d'accès de la sixième à la troisième et progression au collège",
        width=350,
        height=350,
    )

    cloud_chart_4b = df_mixed_filtered_by_department.plot.point(
        x="ips",
        y="progression_normalisee",
        fill="secteur",
        stroke=alt.Stroke(
            "ep_2022_2023",
            scale=alt.Scale(
                domain=["REP", "REP+", None], range=["#00ff00", "#ff0000", "#ffffff"]
            ),
        ),
    ).properties(
        title="Indice de position sociale moyen et progression au collège",
        width=350,
        height=350,
    )

    mo.vstack(
        [
            department_filter,
            ips_filter,
            mo.hstack(
                [mo.ui.altair_chart(cloud_chart_4), mo.ui.altair_chart(cloud_chart_4b)]
            ),
        ]
    )


@app.cell
def _(
    alt,
    department_filter,
    df_en_with_ips_and_rep_2021,
    df_iva_with_ips_and_rep_2025,
    mo,
    pl,
):
    # Rang de chaque collège à l'entrée en 6e 2021 et au brevet 2025
    df_ranks = (
        df_en_with_ips_and_rep_2021.select(
            "uai", "libelle_secteur", "code_departement", "ips", "score_moyen"
        )
        .filter(pl.col("code_departement").is_in(department_filter.value))
        .join(
            df_iva_with_ips_and_rep_2025.select(
                "uai", "note_a_l_ecrit_g", "nb_candidats_g"
            ),
            on="uai",
            how="inner",
        )
        .drop_nulls(["score_moyen", "note_a_l_ecrit_g", "ips", "nb_candidats_g"])
        .with_columns(
            (pl.col("score_moyen").rank("average") / pl.len() * 100).alias(
                "centile_entree"
            ),
            (pl.col("note_a_l_ecrit_g").rank("average") / pl.len() * 100).alias(
                "centile_sortie"
            ),
        )
    )

    # Rang médian par tranche d'IPS et par secteur
    df_ranks_pour_viz = (
        df_ranks.with_columns(
            (pl.col("ips") // 10 * 10).cast(pl.Int32).alias("debut_tranche_ips")
        )
        .with_columns(
            pl.format(
                "{}–{}", pl.col("debut_tranche_ips"), pl.col("debut_tranche_ips") + 10
            ).alias("tranche_ips")
        )
        .group_by("debut_tranche_ips", "tranche_ips", "libelle_secteur")
        .agg(
            pl.len().alias("nb_colleges"),
            pl.col("nb_candidats_g").sum().alias("nb_eleves"),
            (
                (pl.col("centile_entree") * pl.col("nb_candidats_g")).sum()
                / pl.col("nb_candidats_g").sum()
            ).alias("entree"),
            (
                (pl.col("centile_sortie") * pl.col("nb_candidats_g")).sum()
                / pl.col("nb_candidats_g").sum()
            ).alias("sortie"),
        )
        .sort("debut_tranche_ips")
    )

    color_chart_4c = alt.Color(
        "libelle_secteur:N",
        scale=alt.Scale(
            domain=["Privé sous contrat", "Public"], range=["#257de0", "#f47230"]
        ),
        title=None,
        legend=alt.Legend(orient="top"),
    )

    cloud_chart_4c = (
        alt.layer(
            # Segment entre le rang d'entrée et le rang au brevet
            alt.Chart()
            .mark_rule(strokeWidth=2)
            .encode(
                x=alt.X(
                    "entree:Q",
                    scale=alt.Scale(domain=[0, 100]),
                    title="Rang moyen des collèges",
                ),
                x2="sortie:Q",
                y=alt.Y("libelle_secteur:N", axis=None),
                color=color_chart_4c,
            ),
            # Cercle vide pour rang à l'entrée en 6e
            alt.Chart()
            .mark_point(size=60, filled=False, strokeWidth=2)
            .encode(
                x="entree:Q",
                y=alt.Y("libelle_secteur:N", axis=None),
                color=color_chart_4c,
            ),
            # Cercle plein pour rang au brevet
            alt.Chart()
            .mark_point(size=80, filled=True, opacity=1)
            .encode(
                x="sortie:Q",
                y=alt.Y("libelle_secteur:N", axis=None),
                color=color_chart_4c,
            ),
            data=df_ranks_pour_viz,
        )
        .properties(width=420, height=30)
        .facet(
            row=alt.Row(
                "tranche_ips:N",
                sort=df_ranks_pour_viz["tranche_ips"]
                .unique(maintain_order=True)
                .to_list(),
                title="IPS moyen du collège",
                header=alt.Header(labelAngle=0, labelAlign="left"),
            )
        )
        .properties(
            title="Rang moyen des établissements (pondération par nombre d'élèves) à l'entrée en 6e (o) et au brevet, par tranche d'IPS"
        )
        .configure_facet(spacing=2)
    )

    mo.vstack(
        [
            department_filter,
            mo.ui.altair_chart(cloud_chart_4c),
        ]
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 2.5 Conclusions

    - Les établissements privés enregistrent un plus fort taux de progression entre entrée et sortie, mais...
    - Dans les catégories d'IPS de niveau moyen, le taux d'accès de la sixième à la troisième dans le privé est nettement inférieur à celui du public.
    - Cependant, on remarque qu'à taux d'accès équivalent, la progression enregistrée est tout de même plus forte dans les établissements privés.
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # 3. Phase 3 : Recherche d'indicateurs alternatifs dans le domaine de l'éducation
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 3.1 Motivation

    On recherche les causes de ces disparités.

    - Le taux d'encadrement est globalement inférieur dans le privé que dans le public, mais qu'en est-il si on compare les établissements ayant des indices de position sociale moyens identiques ?
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 3.2 Jeux de données retenus

    On se base sur :

    - le jeu des indices de position sociale des collèges ;
    - les jeux des indicateurs d'encadrement H/E et E/S dans le secteur public et le secteur privé sous contrat.
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 3.3 Préparation des jeux de données
    """)


@app.cell
def _(fetch_file, pl):
    url_te_public = "https://data.education.gouv.fr/api/explore/v2.1/catalog/datasets/fr-en-moyens_enseignants_2d_public/exports/parquet/?lang=fr&timezone=Europe%2FParis"
    url_te_prive = "https://data.education.gouv.fr/api/explore/v2.1/catalog/datasets/fr-en-moyens_enseignants_2d_prive/exports/parquet/?lang=fr&timezone=Europe%2FParis"

    df_te_public = pl.read_parquet(fetch_file(url_te_public))
    df_te_prive = pl.read_parquet(fetch_file(url_te_prive))

    df_te = (
        pl.concat(
            [
                df_te_public.with_columns(pl.lit("Public").alias("secteur")),
                df_te_prive.with_columns(pl.lit("Privé sous contrat").alias("secteur")),
            ],
            how="diagonal_relaxed",
        )
        .filter(pl.col("niveau").eq("Collège"))
        .with_columns(
            pl.col("h_e").cast(pl.Float64, strict=False),
            pl.col("e_s").cast(pl.Float64, strict=False),
            pl.when(pl.col("code_departement").str.starts_with("0"))
            .then(pl.col("code_departement").str.slice(1))
            .otherwise(pl.col("code_departement"))
            .alias("code_departement"),
        )
    )

    df_te
    return (df_te,)


@app.cell
def _(df_ips, df_te, pl):
    # On ajoute les données sur l'ips
    df_te_with_ips = df_te.join(
        df_ips.select(["rentree_scolaire", "uai", "ips"]),
        left_on=["uai", pl.col("annee").dt.year()],
        right_on=["uai", pl.col("rentree_scolaire").str.slice(0, 4).cast(pl.Int32)],
        how="left",
    ).filter(pl.col("ips").is_not_null())

    df_te_with_ips
    return (df_te_with_ips,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 3.4 Visualisations
    """)


@app.cell
def _(df_te_with_ips, mo):
    # Widget de filtrage par rentrée scolaire
    year_options = {
        str(s.year): s for s in df_te_with_ips["annee"].unique().sort().to_list()
    }
    year_filter = mo.ui.multiselect(
        options=year_options, value=["2025"], label="Session"
    )
    return (year_filter,)


@app.cell
def _(department_filter, df_te_with_ips, mo, pl, year_filter):
    df_te_with_ips_filtered = df_te_with_ips.filter(
        pl.col("code_departement").is_in(department_filter.value)
    ).filter(pl.col("annee").is_in(year_filter.value))

    cloud_chart_5 = df_te_with_ips_filtered.plot.point(
        x="ips",
        y="h_e",
        color="secteur",
    ).properties(
        title="Nombre d'heures par élève en fonction de l'IPS", width=350, height=350
    )

    cloud_chart_6 = df_te_with_ips_filtered.plot.point(
        x="ips",
        y="e_s",
        color="secteur",
    ).properties(
        title="Nombre d'élèves par structure en fonction de l'IPS",
        width=350,
        height=350,
    )

    mo.vstack(
        [
            department_filter,
            year_filter,
            mo.hstack(
                [mo.ui.altair_chart(cloud_chart_5), mo.ui.altair_chart(cloud_chart_6)]
            ),
        ]
    )


if __name__ == "__main__":
    app.run()
