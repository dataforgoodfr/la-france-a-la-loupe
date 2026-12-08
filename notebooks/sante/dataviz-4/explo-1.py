import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium")


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Etat des lieux de l'Accessibilité Potentielle Localisée (APL)
    """)
    return


@app.cell
def _():
    import marimo as mo
    import fastexcel
    import polars as pl
    import requests
    import polars.selectors as cs
    import altair as alt
    import io
    import zipfile

    return alt, cs, fastexcel, io, mo, pl, requests, zipfile


@app.cell(hide_code=True)
def _(mo):
    mo.md(rf"""
    ### 1. Récupération des données (2022 - 2024)
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    #### Téléchargement des fichiers APL

    > On a un fichier par profession (médecins généralistes, infirmiers, kinésithérapeutes, sages-femmes et chirurgiens dentistes) et un fichier sur les dixièmes de population
    """)
    return


@app.cell
def _(requests):
    # Urls de téléchargement 

    urls = ["https://data.drees.solidarites-sante.gouv.fr/api/explore/v2.1/catalog/datasets/530_l-accessibilite-potentielle-localisee-apl/attachments/indicateur_d_apl_aux_medecins_generalistes_xlsx",
           "https://data.drees.solidarites-sante.gouv.fr/api/explore/v2.1/catalog/datasets/530_l-accessibilite-potentielle-localisee-apl/attachments/indicateur_d_apl_aux_infirmiers_xlsx",
           "https://data.drees.solidarites-sante.gouv.fr/api/explore/v2.1/catalog/datasets/530_l-accessibilite-potentielle-localisee-apl/attachments/indicateur_d_apl_aux_kinesitherapeutes_xlsx",
           "https://data.drees.solidarites-sante.gouv.fr/api/explore/v2.1/catalog/datasets/530_l-accessibilite-potentielle-localisee-apl/attachments/indicateur_d_apl_aux_chirurgiens_dentistes_xlsx",
           "https://data.drees.solidarites-sante.gouv.fr/api/explore/v2.1/catalog/datasets/530_l-accessibilite-potentielle-localisee-apl/attachments/indicateur_d_apl_aux_sages_femmes_xlsx",
           "https://data.drees.solidarites-sante.gouv.fr/api/explore/v2.1/catalog/datasets/530_l-accessibilite-potentielle-localisee-apl/attachments/indicateurs_d_apl_moyens_par_dixiemes_de_population_xlsx"]


    contenus_apl = {}

    for _url in urls :
        _nom = _url.split("/")[-1]
        _resp = requests.get(_url, timeout=60)
        _resp.raise_for_status()
        contenus_apl[_nom] = _resp.content

    list(contenus_apl.keys())
    return (contenus_apl,)


@app.cell
def _(contenus_apl, fastexcel):
    # onglets de chaque fichier

    onglets_apl = {
        _nom: fastexcel.read_excel(_contenu).sheet_names
        for _nom, _contenu in contenus_apl.items()
    }
    onglets_apl
    return (onglets_apl,)


@app.cell
def _(contenus_apl, pl):
    # Aperçu d'un fichier

    apercu_brut = pl.read_excel(
        contenus_apl["indicateur_d_apl_aux_medecins_generalistes_xlsx"],
        sheet_name="APL 2024",
        has_header=False,
        infer_schema_length=0,
        read_options={"n_rows": 15},
    )
    apercu_brut
    return


@app.cell
def _(contenus_apl, onglets_apl, pl):
    # Identification des noms de colonnes de chaque fichier

    _lignes = []

    for _fichier, _onglets in onglets_apl.items():
        for _onglet in _onglets:
            if not _onglet.startswith("APL "):
                continue

            _cols = pl.read_excel(
                contenus_apl[_fichier],
                sheet_name=_onglet,
                read_options={"header_row": 8, "n_rows": 1},
                infer_schema_length=0,
            ).columns

            for _position, _nom in enumerate(_cols):
                _lignes.append({
                    "fichier": _fichier.removeprefix("indicateur_d_apl_aux_").removesuffix("_xlsx"),
                    "annee": _onglet.removeprefix("APL "),
                    "position": _position,
                    "nom_colonne": " ".join(_nom.split()),
                })

    colonnes_apl = (
        pl.DataFrame(_lignes)
        .pivot(on="annee", index=["fichier", "position"], values="nom_colonne")
    )
    colonnes_apl
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    > Structure des fichiers APL par profession

    > - On a 5 fichiers par profession (généralistes, infirmiers, kinésithérapeutes, dentistes, sages-femmes) avec 4 onglets identiques
    > - Dans chaque onglet APL, les lignes 1 à 8 = titre et notes, ligne 9 = noms de colonnes, ligne 10 = unité et les données à partir de la ligne 11
    > - Les unités diffèrent : consultations par habitant pour les généralistes, ETP pour 100 000 habitantes, ETP pour 100 000 habitants pour les autres professions
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    #### Fusion des fichiers APL par profession

    > Conformément au champ retenu par la DREES pour ses indicateurs de référence, l'APL ne prend en compte que les professionnels de santé âgés de 65 ans ou moins. Pour les médecins généralistes, les fichiers proposent plusieurs variantes selon l'âge des médecins (tous âges, 65, 62 ou 60 ans et moins) mais nous retenons celle des 65 ans et moins pour rester cohérents avec les autres professions pour lesquelles l'indicateur suit déjà ce champ.
    """)
    return


@app.cell
def _():
    # Création d'un dictionnaire qui indique pour chaque fichier à lire, la position des colonnes utiles

    COLONNES_APL = {
        "medecins_generalistes": {
            "fichier": "indicateur_d_apl_aux_medecins_generalistes_xlsx",
            "apl": 3, 
            "pop_std": 6, 
            "pop_totale": 7,
            "controle_apl": "65 ans",
            "unite": "consultations par habitant standardisé",
        },

        "infirmiers": {
            "fichier": "indicateur_d_apl_aux_infirmiers_xlsx",
            "apl": 2, 
            "pop_std": 3, 
            "pop_totale": 4,
            "controle_apl": "APL aux",
            "unite": "ETP pour 100 000 habitants standardisés",
        },

        "kinesitherapeutes": {
            "fichier": "indicateur_d_apl_aux_kinesitherapeutes_xlsx",
            "apl": 2, 
            "pop_std": 3, 
            "pop_totale": 4,
            "controle_apl": "APL aux",
            "unite": "ETP pour 100 000 habitants standardisés",
        },

        "chirurgiens_dentistes": {
            "fichier": "indicateur_d_apl_aux_chirurgiens_dentistes_xlsx",
            "apl": 2, 
            "pop_std": 3, 
            "pop_totale": 4,
            "controle_apl": "APL aux",
            "unite": "ETP pour 100 000 habitants standardisés",
        },

        "sages_femmes": {
            "fichier": "indicateur_d_apl_aux_sages_femmes_xlsx",
            "apl": 2, 
            "pop_std": 3, 
            "pop_totale": 5,
            "controle_apl": "APL aux",
            "unite": "ETP pour 100 000 habitantes standardisées",
        },
    }
    return (COLONNES_APL,)


@app.cell
def _(COLONNES_APL, contenus_apl, pl):
    # Fonction de lecture de chacun des onglets

    def lire_onglet_apl(profession, annee):

        config = COLONNES_APL[profession]

        df = pl.read_excel(
            contenus_apl[config["fichier"]],
            sheet_name=f"APL {annee}",
            read_options={"header_row": 8},
            schema_overrides={"Code commune INSEE": pl.String},
        ).slice(1)

        cols = df.columns
        col_apl = cols[config["apl"]]
        col_pop_std = cols[config["pop_std"]]
        col_pop_totale = cols[config["pop_totale"]]

        # Contrôles de sécurité
        assert config["controle_apl"] in  col_apl, f"{profession} {annee} : colonne APL inattendue ({col_apl})"
        assert "standardis" in  col_pop_std, f"{profession} {annee} : colonne pop_std inattendue ({col_pop_std})"
        assert "Population" in  col_pop_totale, f"{profession} {annee} : colonne pop inattendue ({col_pop_totale})"

        return (
            df.select(
                pl.col(cols[0]).alias("code_commune"),
                pl.col(cols[1]).alias("commune"),
                pl.col(col_apl).cast(pl.Float64, strict=False).alias("apl"),
                pl.col(col_pop_std).cast(pl.Float64, strict=False).alias("pop_std"),
                pl.col(col_pop_totale).cast(pl.Float64, strict=False).alias("pop_totale"),
            )
            .filter(pl.col("code_commune").is_not_null())
            .with_columns(
                pl.lit(profession).alias("profession"),
                pl.lit(annee).alias("annee"),
                pl.lit(config["unite"]).alias("unite"),
            )
        )

    return (lire_onglet_apl,)


@app.cell
def _(COLONNES_APL, lire_onglet_apl, pl):
    # Fusion

    df_apl = pl.concat(
        [
            lire_onglet_apl(_profession, _annee)
            for _profession in COLONNES_APL
            for _annee in [2022, 2023, 2024]
        ]
    )

    df_apl.group_by("profession", "annee").len().sort("profession", "annee")
    return (df_apl,)


@app.cell
def _(df_apl):
    df_apl.head(5)
    return


@app.cell
def _(df_apl, pl):
    # Identification de valeurs manquantes
    (
        df_apl
        .group_by("profession", "annee")
        .agg(pl.all().null_count())
        .sort("profession", "annee")
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    > 0 valeur manquante. Good !!!!
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    #### Fichier des dixièmes

    > Ce fichier présente l'APL moyen des populations les moins dotés aux mieux dotés. il permettra de montrer, s'ils existent, les écarts entre les dixièmes de population.
    """)
    return


@app.cell
def _(contenus_apl, pl):
    # Aperçu du fichier

    apercu_dixiemes = pl.read_excel(
        contenus_apl["indicateurs_d_apl_moyens_par_dixiemes_de_population_xlsx"],
        sheet_name="Médecins généralistes",
        has_header=False,
        infer_schema_length=0,
        read_options={"n_rows": 15},
    )
    apercu_dixiemes
    return


@app.cell
def _():
    # Correspondance entre les onglets du fichier et les professions

    FICHIER_DIXIEMES = "indicateurs_d_apl_moyens_par_dixiemes_de_population_xlsx"

    ONGLETS_DIXIEMES = {
        "medecins_generalistes": "Médecins généralistes",
        "infirmiers": "Infirmières",
        "kinesitherapeutes": "Kinésithérapeutes",
        "chirurgiens_dentistes": "Chirurgiens-dentistes",
        "sages_femmes": "Sages-femmes",
    }
    return FICHIER_DIXIEMES, ONGLETS_DIXIEMES


@app.cell
def _(COLONNES_APL, FICHIER_DIXIEMES, ONGLETS_DIXIEMES, contenus_apl, pl):
    # Fonction de lecture d'un onglet

    def lire_onglet_dixiemes(profession):

        onglet = ONGLETS_DIXIEMES[profession]

        brut = pl.read_excel(
            contenus_apl[FICHIER_DIXIEMES],
            sheet_name=onglet,
            has_header=False,
            infer_schema_length=0,
        )

        # Recherche de la ligne d'en-tête "Année"
        lignes_annee = (
            brut
            .with_row_index("ligne")
            .filter(pl.col("column_0").str.strip_chars() == "Année")
            ["ligne"]
        )
        assert len(lignes_annee) == 1, f"{onglet} : ligne 'Année' introuvable ou présente plusieurs fois"
        ligne_en_tete = lignes_annee[0]

        noms = ["niveau"] + list(brut.row(ligne_en_tete)[1:])

        return (
            brut
            .slice(ligne_en_tete + 1)
            .rename(dict(zip(brut.columns, noms)))
            .filter(pl.col("niveau").is_not_null())
            .with_columns(pl.col("niveau").str.strip_chars().str.strip_chars("_"))
            .unpivot(index="niveau", variable_name="annee", value_name="apl_moyen")
            .with_columns(
                pl.col("annee").cast(pl.Int32),
                pl.col("apl_moyen").cast(pl.Float64),
            )
            .with_columns(
                pl.when(pl.col("niveau").str.starts_with("Rapport"))
                .then(pl.lit("Rapport D10/D1"))
                .otherwise(pl.col("niveau"))
                .alias("niveau"),
                pl.col("niveau").str.extract(r"^(\d+)").cast(pl.Int32).alias("dixieme"),
                pl.lit(profession).alias("profession"),
                pl.lit(COLONNES_APL[profession]["unite"]).alias("unite"),
            )
        )

    return (lire_onglet_dixiemes,)


@app.cell
def _(ONGLETS_DIXIEMES, lire_onglet_dixiemes, pl):
    # Lecture des 5 onglets

    df_dixiemes_brut = pl.concat(
        [lire_onglet_dixiemes(_profession) for _profession in ONGLETS_DIXIEMES]
    )

    df_dixiemes = (
        df_dixiemes_brut
        .filter(pl.col("dixieme").is_not_null())
        .select("profession", "annee", "dixieme", "apl_moyen", "unite")
        .sort("profession", "annee", "dixieme")
    )
    df_dixiemes
    return (df_dixiemes,)


@app.cell
def _(df_dixiemes):
    # Contrôle : valeurs manquantes

    {
        "nb_lignes": df_dixiemes.height,
        "lignes_par_profession_annee": df_dixiemes.group_by("profession", "annee").len()["len"].unique().to_list(),
        "valeurs_manquantes": df_dixiemes.null_count().sum_horizontal().item(),
    }
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    > 0 donnée manquante
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    #### Téléchargement des données des bassins de vie

    > Ce contient une ligne par commune, avec son bassin de vie (code et nom), son rôle dans ce bassin (pôle, non pôle, pôle partiel), son département et sa région. Il va permettre de comparer l'APL entre les villes-centres (communes pôles) et les communes voisines (non pôles).
    """)
    return


@app.cell
def _(io, requests, zipfile):
    # Chargement du fichier zip sur le site de l'INSEE

    URL_BASSINS_VIE = "https://www.insee.fr/fr/statistiques/fichier/6676988/BV2022_au_01-01-2026.zip"

    _resp = requests.get(URL_BASSINS_VIE, timeout=60)
    _resp.raise_for_status()

    zip_bassins_vie = zipfile.ZipFile(io.BytesIO(_resp.content))
    zip_bassins_vie.namelist()
    return (zip_bassins_vie,)


@app.cell
def _(fastexcel, zip_bassins_vie):
    # Extraction du fichier et liste des onglets

    contenu_bassins_vie = zip_bassins_vie.read("BV2022_au_01-01-2026.xlsx")

    fastexcel.read_excel(contenu_bassins_vie).sheet_names
    return (contenu_bassins_vie,)


@app.cell
def _(contenu_bassins_vie, pl):
    # Aperçu onglet

    _apercu_bassins_vie = pl.read_excel(
        contenu_bassins_vie,
        sheet_name="Composition_communale",
        has_header=False,
        infer_schema_length=0,
        read_options={"n_rows": 15},
    )
    _apercu_bassins_vie
    return


@app.cell
def _(contenu_bassins_vie, pl):
    # Dataset propre sans les lignes d'informations

    _brut = pl.read_excel(
        contenu_bassins_vie,
        sheet_name="Composition_communale",
        has_header=False,
        infer_schema_length=0,
    )

    _lignes_en_tete = (
        _brut
        .with_row_index("ligne")
        .filter(pl.col("column_0") == "CODGEO")
        ["ligne"]
    )
    assert len(_lignes_en_tete) == 1, "Ligne d'en-tête 'CODGEO' introuvable ou en double"
    _ligne_en_tete = _lignes_en_tete[0]

    df_bassins_vie = (
        _brut
        .slice(_ligne_en_tete + 1)
        .rename(dict(zip(_brut.columns, _brut.row(_ligne_en_tete))))
        .filter(pl.col("CODGEO").is_not_null())
    )
    df_bassins_vie
    return (df_bassins_vie,)


@app.cell
def _(df_bassins_vie):
    # Contrôle

    {
        "nb_communes": df_bassins_vie.height,
        "nb_communes_distinctes": df_bassins_vie["CODGEO"].n_unique(),
        "nb_bassins_de_vie": df_bassins_vie["BV2022"].n_unique(),
    }
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    #### Dataset final

    > Dans un fichier unique nous allons regrouper les données APL par profession et les données des bassins de vie
    """)
    return


@app.cell
def _(df_apl, df_bassins_vie, pl):
    # Identification du nombre de communes du fichier APL par profession trouvant leur bassin de vie

    correspondance = (
        df_apl
        .filter(pl.col("profession") == "medecins_generalistes")
        .select("annee", "code_commune", "commune", "pop_totale")
        .join(
            df_bassins_vie.select("CODGEO", "BV2022"),
            left_on="code_commune",
            right_on="CODGEO",
            how="left",
        )
    )

    (
        correspondance
        .group_by("annee")
        .agg(
            pl.len().alias("nb_communes"),
            pl.col("BV2022").is_null().sum().alias("nb_sans_bassin"),
            pl.col("pop_totale").filter(pl.col("BV2022").is_null()).sum().alias("pop_sans_bassin"),
            pl.col("pop_totale").sum().alias("pop_totale"),
        )
        .with_columns(
            (pl.col("pop_sans_bassin") / pl.col("pop_totale") * 100).round(2).alias("pct_pop_sans_bassin")
        )
        .sort("annee")
    )
    return (correspondance,)


@app.cell
def _(correspondance, pl):
    # Communes sans correspondance

    (
        correspondance
        .filter(pl.col("annee") == 2024, pl.col("BV2022").is_null())
        .sort("pop_totale", descending=True)

    )
    return


@app.cell
def _(df_bassins_vie, pl):
    # Identification codage des villes Paris, Lyon et Marseille dans le fichier bassins de vie

    df_bassins_vie.filter(pl.col("LIBGEO").is_in(["Paris", "Lyon", "Marseille"]))
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    > Commentaire

    > La jointure entre l'APL et les bassins de vie laisse environ 3,5 millions d'habitants par an.
    L'écart vient principalement des trois grandes villes (Paris, Lyon et Marseille), qui ne sont pas codées de la même façon dans les deux sources.
    Les codes d'arrondissement n'existent pas dans la base des bassins de vie, d'où l'absence de correspondance.

    > Avant la jointure, on va créer une nouvelle colonne `code_commune_bv` qui remplacera chaque code d'arrondissement par le code de sa commune (75056, 13055 ou 69123). La jointure des deux datasets se fera ensuite sur cette colonne.
    """)
    return


@app.cell
def _(df_apl, df_bassins_vie, pl):
    # Jointure apl par profession et bassins de vie avec l'ajout d'une nouvelle colonne (qui remplace les codes des arrondissements des grandes villes par le code de leur commune) au dataset apl par profession 

    data_apl = (
        df_apl
        .with_columns(
            pl.when(pl.col("code_commune").str.starts_with("751")).then(pl.lit("75056"))
            .when(pl.col("code_commune").str.starts_with("132")).then(pl.lit("13055"))
            .when(pl.col("code_commune").str.starts_with("6938")).then(pl.lit("69123"))
            .otherwise(pl.col("code_commune"))
            .alias("code_commune_bv")
        )
        .join(
            df_bassins_vie.select(
                pl.col("CODGEO"),
                pl.col("BV2022").alias("code_bassin_vie"),
                pl.col("LIBBV2022").alias("bassin_vie"),
                pl.col("TYPE_COMMUNE_BV2022").alias("type_commune_bv"),
                pl.col("DEP").alias("departement"),
                pl.col("REG").alias("region"),
            ),
            left_on="code_commune_bv",
            right_on="CODGEO",
            how="left",
        )
    )
    data_apl.head(10)
    return (data_apl,)


@app.cell
def _(data_apl, pl):
    # Contrôle

    (
        data_apl
        .filter(pl.col("profession") == "medecins_generalistes")
        .group_by("annee")
        .agg(
            pl.len().alias("nb_communes"),
            pl.col("code_bassin_vie").is_null().sum().alias("nb_sans_bassin"),
            pl.col("pop_totale").filter(pl.col("code_bassin_vie").is_null()).sum().alias("pop_sans_bassin"),
            (pl.col("pop_totale").filter(pl.col("code_bassin_vie").is_null()).sum() / pl.col("pop_totale").sum() * 100)
            .round(2)
            .alias("pct_pop_sans_bassin"),
        )
        .sort("annee")
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    > Commentaire :

    > En 2024, toutes les communes de l'APL sont rattachées à un bassin de vie.
    En 2022 et 2023, respectivement 81 et 68 communes (0,14 % et 0,12 % de la population) n'ont pas de correspondance. Il s'agit de communes qui ont fusionné depuis : leur ancien code n'existe plus dans la géographie communale au 1er janvier 2026, utilisée par la base des bassins de vie de l'Insee.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 2. Statistiques
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    > On a deux datasets pour la suite de nos analyses : *data_apl* qui contient les données APL par commune, bassin de vie, département et par profession sur 3 années (2022, 2023 et 2024), et df_dixiems qui contient l'APL moyen par dixièmes de population, par profession et par année.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    #### Vue nationale de l'APL par profession et par année
    """)
    return


@app.cell
def _(cs, data_apl, pl):
    # Statistiques descriptives par commune

    stats_nationales_communes = (
        data_apl
        .group_by("profession", "annee")
        .agg(
            pl.col("apl").min().alias("min"),
            pl.col("apl").quantile(0.25).alias("q1"),
            pl.col("apl").median().alias("mediane"),
            pl.col("apl").mean().alias("moyenne_simple"),
            pl.col("apl").quantile(0.75).alias("q3"),
            pl.col("apl").max().alias("max"),
        )
        .with_columns(cs.numeric() - cs.by_name("annee"))
        .sort("profession", "annee")
    )
    stats_nationales_communes.with_columns((cs.float()).round(2))
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    > Commentaire : Evolution APL entre 2022 et 2024

    > - Chirurgiens-dentistes : le seuil des 25 % des communes les mieux dotées progresse (Q3 : +3 %), tandis que celui des 25 % les moins bien dotées stagne (Q1 stable). L'écart se creuse par le haut
    > - Infirmiers : une baisse ici également mais plus légère (Q1 : −3 % et Q3 : −1 %)
    > - Kinésithérapeutes : l'APL progresse de façon homogène sur l'ensemble de la distribution (environ +6 %)
    > - Généralistes : l'APL recule sur l'ensemble de la distribution, mais plus fortement chez les moins bien dotées. Le seuil des 25 % des communes les moins bien dotées baisse de 7 % (Q1), contre 3 % pour celui des 25 % les mieux dotées (Q3)
    > - Sages-femmes : l'APL progresse sur l'ensemble de la distribution et plus fortement chez les moins bien dotées (Q1 : +11 %, Q3 : +7 %).
    """)
    return


@app.cell
def _(pl):
    # Valeur de l'APL en dessous de laquelle vit une part q de la population

    def quantile_pondere(q):
        part_cumulee = pl.col("pop_totale").sort_by("apl").cum_sum() / pl.col("pop_totale").sum()
        return pl.col("apl").sort_by("apl").filter(part_cumulee >= q).first()

    return (quantile_pondere,)


@app.cell
def _(cs, data_apl, pl, quantile_pondere):
    # Statistiques descriptives par habitant

    stats_nationales_habitants = (
        data_apl
        .filter(pl.col("apl").is_not_null())
        .group_by("profession", "annee")
        .agg(
            ((pl.col("apl") * pl.col("pop_std")).sum() / pl.col("pop_std").sum()).alias("moyenne_ponderee"),
            quantile_pondere(0.25).alias("q1_hab"),
            quantile_pondere(0.50).alias("mediane_hab"),
            quantile_pondere(0.75).alias("q3_hab"),
        )
        .sort("profession", "annee")
    )
    stats_nationales_habitants.with_columns(cs.float().round(2))
    return (stats_nationales_habitants,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    > **Commentaire : Evolution entre 2022 et 2024 par habitant (quartiles pondérés par la population)**

    > - Infirmiers : légère baisse mais un peu plus marquée en haut de la distribution (Q1 : −0,2 %, Q3 : −1 %).
    > - Chirurgiens-dentistes : on a une progression homogène (Q1 : +4 %, médiane : +5 %, Q3 : +4 %).
    > - Kinésithérapeutes : on note une progression pour tous mais elle est plus forte pour les mieux dotés (Q1 : +6 %, Q3 : +9 %).
    > - Généralistes : l'accès recule, et d'autant plus que les habitants sont mal dotés (Q1 : −5 %, Q3 : −0,5 %)
    > - Sages-femmes : on note une progression pour tous et plus forte pour les moins bien dotés (Q1 : +7 %, Q3 : +6 %).
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    > **Ecart entre la moyenne et la médiane de 2022 à 2024 (par habitant)**

    > - Chaque année et pour les 5 professions, la médiane est inférieure à la moyenne ==> plus de la moitié des habitants vivent sous la moyenne nationale
    > - Pour les généralistes, les sages-femmes et les dentistes, l'écart reste faible (1 à 4 %) ==> la moyenne est représentative de la situation typique
    > - Pour les infirmiers (−16 %) et les kinésithérapeutes (−10 %), l'écart reste marqué => la médiane décrit mieux la situation typique
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    #### Classes d'APL par rapport à la moyenne nationale

    > Les valeurs d'APL n'ont pas la même unité selon les professions (consultations par habitant pour les généralistes, ETP pour 100 000 habitantes, ETP pour 100 000 habitants pour les autres). Pour comparer les territoires, on va donc exprimer l'APL de chaque commune par rapport à la moyenne nationale de sa profession, la même année

    > Indice = (APL de la commune / moyenne nationale pondérée) × 100

    > Chaque commune est ensuite rangée dans l'une des quatre classes suivantes :
    >
    > - < 50 : très en dessous de la moyenne
    >
    > - 50 à 80 : en dessous de la moyenne
    >
    > - 80 à 120 : dans la moyenne
    >
    > - ≥ 120 : au-dessus de la moyenne
    """)
    return


@app.cell
def _(data_apl, pl, stats_nationales_habitants):
    # Indice APL et classe de chaque commun

    CLASSES_APL = ["< 50", "50 à 80", "80 à 120", "≥ 120"]

    data_apl_classes = (
        data_apl
        .filter(pl.col("apl").is_not_null())
        .join(
            stats_nationales_habitants.select("profession", "annee", "moyenne_ponderee"),
            on=["profession", "annee"],
            how="left",
        )
        .with_columns(
            (pl.col("apl") / pl.col("moyenne_ponderee") * 100).alias("indice_apl")
        )
        .with_columns(
            pl.when(pl.col("indice_apl") < 50).then(pl.lit("< 50"))
            .when(pl.col("indice_apl") < 80).then(pl.lit("50 à 80"))
            .when(pl.col("indice_apl") < 120).then(pl.lit("80 à 120"))
            .otherwise(pl.lit("≥ 120"))
            .cast(pl.Enum(CLASSES_APL))
            .alias("classe_apl")
        )
    )
    data_apl_classes.head()
    return (data_apl_classes,)


@app.cell
def _(data_apl_classes, pl):
    # Proportion de communes et de population par classe

    repartition_classes = (
        data_apl_classes
        .group_by("profession", "annee", "classe_apl")
        .agg(
            pl.len().alias("nb_communes"),
            pl.col("pop_totale").sum().round(0).alias("pop_totale"),
        )
        .with_columns(
            (pl.col("nb_communes") / pl.col("nb_communes").sum().over("profession", "annee") * 100)
            .round(1)
            .alias("pct_communes"),
            (pl.col("pop_totale") / pl.col("pop_totale").sum().over("profession", "annee") * 100)
            .round(1)
            .alias("pct_population"),
        )
        .sort("profession", "annee", "classe_apl")
    )
    repartition_classes.filter(pl.col("annee") == 2024)
    return


@app.cell
def _():
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    > **Commentaire : classes d'APL par rapport à la moyenne nationale (2024)**

    > - La classe « au-dessus » (120 et plus) regroupe peu de communes (7 à 13 %), mais près d'un tiers de la population
    > - Pour les dentistes et les kinés, près de la moitié des communes sont sous la moitié de la moyenne, mais elles ne regroupent que 16 % de la population
    > - Les généralistes et les sages-femmes sont les professions les mieux réparties avec moins de 10 % des habitants vivent sous la moitié de la moyenne, contre 14 à 16 % pour les infirmiers, les dentistes et les kinés
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    #### Part de la population en sous-accès

    > Pour les généralistes, c'est la part de la population vivant dans une commune où l'APL est inférieure à 2,5 consultations par an et par habitant (seuil utilisé par la DREES pour caractériser les zones sous-dotées)

    > Pour les autres professions, en l'absence de seuil de référence, c'est la part de la population vivant dans une commune dont l'APL est inférieure à la moitié de la moyenne nationale (indice < 50)
    """)
    return


@app.cell
def _(data_apl, pl):
    # Part de la population sous le seuil de 2.5 pour les médecins généralistes

    kpi3_generalistes = (
        data_apl
        .filter(
            pl.col("profession") == "medecins_generalistes",
            pl.col("apl").is_not_null(),
        )
        .group_by("annee")
        .agg(
            (pl.col("pop_totale").filter(pl.col("apl") < 2.5).sum() / pl.col("pop_totale").sum() * 100)
            .round(1)
            .alias("pct_pop_sous_2_5"),
            pl.col("pop_totale").filter(pl.col("apl") < 2.5).sum()
            .round(0)
            .alias("nb_habitants_sous_2_5"),
        )
        .sort("annee")
    )
    kpi3_generalistes
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    > Commentaire :

    > La part de la population vivant sous 2,5 consultations par an et par habitant progresse chaque année. De 25,0 % en 2022 à 27,4 % en 2023 et 29,0 % en 2024

    > En deux ans, près de 2,8 millions d'habitants supplémentaires sont passés sous ce seuil (16,8 millions en 2022, 19,6 millions en 2024). En 2024, près d'un Français sur trois vit dans une commune sous-dotée en médecins généralistes.
    """)
    return


@app.cell
def _(data_apl_classes, pl):
    # Part de la population sous la moitié de la moyenne (autres professions)

    kpi3_autres_professions = (
        data_apl_classes
        .filter(pl.col("profession") != "medecins_generalistes")
        .group_by("profession", "annee")
        .agg(
            (pl.col("pop_totale").filter(pl.col("indice_apl") < 50).sum() / pl.col("pop_totale").sum() * 100)
            .round(1)
            .alias("pct_pop_sous_50"),
            pl.col("pop_totale").filter(pl.col("indice_apl") < 50).sum()
            .round(0)
            .alias("nb_habitants_sous_50"),
        )
        .sort("profession", "annee")
    )
    kpi3_autres_professions
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    > Commentaire :

    > En 2024, entre 9 % et 16 % de la population vit dans une commune dont l'APL est inférieur à la moitié de la moyenne nationale :

    > - kinésithérapeutes : 16,0 % (10,9 millions d'habitants)
    >
    > - chirurgiens-dentistes : 15,5 % (10,5 millions)
    >
    > - infirmiers : 14,4 % (9,7 millions)
    >
    > - sages-femmes : 9,2 % (3,2 millions de femmes)

    > Entre 2022 et 2024, cette part augmente légèrement pour les kinés, les dentistes et les infirmiers, et baisse pour les sages-femmes.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    #### Vue départementale

    > APL moyen par département et classement des départements du mieux doté (APL moyen élevé) au moins doté (APL moyen bas)
    """)
    return


@app.cell
def _(data_apl, pl):
    # APL moyen et rang par département (2024)

    apl_departements = (
        data_apl
        .filter(
            pl.col("departement").is_not_null(),
            pl.col("apl").is_not_null(),
        )
        .group_by("profession", "annee", "departement")
        .agg(
            ((pl.col("apl") * pl.col("pop_std")).sum() / pl.col("pop_std").sum()).alias("apl_moyen"),
            pl.col("pop_totale").sum().alias("pop_totale"),
        )
        .with_columns(
            pl.col("apl_moyen")
            .rank(method="min", descending=True)
            .over("profession", "annee")
            .cast(pl.Int32)
            .alias("rang")
        )
        .sort("profession", "annee", "rang")
    )
    (
        apl_departements
        .filter(pl.col("annee") == 2024)
        .filter(
            (pl.col("rang") <= 2)
            | (pl.col("rang") > pl.col("rang").max().over("profession") - 2)
        )
        .with_columns(pl.col("apl_moyen").round(1))
        .sort("profession", "rang")
    )
    return (apl_departements,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    > Commentaire : (Année 2024)

    > - La Réunion est dans les deux premiers pour 4 professions (sauf les dentistes) sur 5

    > - La Guyane est dans les deux derniers pour 3 professions (généralistes, kinés, dentistes)

    > - La Creuse est en bas pour les dentistes et les sages-femmes

    > - Pour les infirmiers, les départements les moins bien dotés sont des départements d'Île-de-France (Hauts-de-Seine, Yvelines)

    > - L'écart entre le premier et le dernier département va de 3 à 7 selon la profession
    """)
    return


@app.cell
def _(apl_departements, cs, pl):
    # Ecart entre le 1er et le dernier département (année 2024)

    (
        apl_departements
        .filter(pl.col("annee") == 2024)
        .group_by("profession")
        .agg(
            pl.col("departement").sort_by("rang").first().alias("dep_premier"),
            pl.col("apl_moyen").max().alias("apl_premier"),
            pl.col("departement").sort_by("rang").last().alias("dep_dernier"),
            pl.col("apl_moyen").min().alias("apl_dernier"),
        )
        .with_columns(
            (pl.col("apl_premier") / pl.col("apl_dernier")).round(1).alias("rapport_premier_dernier"),
            cs.float().round(1),
        )
        .sort("profession")
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    > Commentaire : (Année 2024)

    > Un habitant de La Réunion a près de 7 fois plus accès à un infirmier qu'un habitant des Yvelines
    """)
    return


@app.cell
def _(apl_departements, pl):
    # Les départements en bas du classement pour plusieurs professions (2024)

    (
        apl_departements
        .filter(pl.col("annee") == 2024)
        .with_columns(pl.col("rang").max().over("profession").alias("nb_departements"))
        .filter(pl.col("rang") > pl.col("nb_departements") - 10)
        .group_by("departement")
        .agg(
            pl.len().alias("nb_professions_en_bas"),
            pl.col("profession").sort().alias("professions"),
        )
        .filter(pl.col("nb_professions_en_bas") >= 2)
        .sort("nb_professions_en_bas", descending=True)
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    > Commentaire (Année 2024)

    > - Eure-et-Loir (28) est en bas du classement pour 4 professions sur 5 (infirmiers, kinés, généralistes, sages-femmes)

    > - Pour 3 professions on a : Orne (61), Guyane (973), Eure (27), Yonne (89), Mayenne (53)

    > - Pour 2 professions on a : Loir-et-Cher (41), Creuse (23), Val-d'Oise (95), Indre (36), Nièvre (58), Yvelines (78), Cher (18), Sarthe (72), Deux-Sèvres (79)
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    #### APL communes pôles et non pôles (bassins de vie)
    """)
    return


@app.cell
def _(data_apl, pl):
    # Communes pôles et non pôles

    (
        data_apl
        .filter(pl.col("profession") == "medecins_generalistes", pl.col("annee") == 2024)
        .group_by("type_commune_bv")
        .agg(pl.len().alias("nb_communes"), pl.col("pop_totale").sum().alias("pop_totale"))
        .sort("type_commune_bv")
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    > Commentaire

    > Dans les communes pôles (20) et non pôles(00), environ 65% et 35% de la population sont respectivement représenté

    > Les codes 11 (pôle partiel) et 12 (commune associée à un pôle partiel), ne concernent que 0.1% de la population
    >
    > On va se focaliser sur les codes 00 et 20
    """)
    return


@app.cell
def _(data_apl, pl, stats_nationales_habitants):
    # APL des pôles et des non pôles en % de la moyenne nationale

    apl_poles = (
        data_apl
        .filter(
            pl.col("type_commune_bv").is_in(["00", "20"]),
            pl.col("apl").is_not_null(),
        )
        .with_columns(
            pl.when(pl.col("type_commune_bv") == "20")
            .then(pl.lit("pole"))
            .otherwise(pl.lit("non_pole"))
            .alias("type_commune")
        )
        .group_by("profession", "annee", "type_commune")
        .agg(
            ((pl.col("apl") * pl.col("pop_std")).sum() / pl.col("pop_std").sum()).alias("apl_moyen")
        )
        .join(
            stats_nationales_habitants.select("profession", "annee", "moyenne_ponderee"),
            on=["profession", "annee"],
        )
        .with_columns(
            (pl.col("apl_moyen") / pl.col("moyenne_ponderee") * 100).round(0).alias("indice")
        )
    )

    (
        apl_poles
        .pivot(on="type_commune", index=["profession", "annee"], values="indice")
        .with_columns((pl.col("pole") - pl.col("non_pole")).alias("ecart_points"))
        .sort("profession", "annee")
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    > **Commentaire : Communes non-pôles vs communes pôles**

    > - Chirurgiens-dentistes : les habitants des communes non-pôles ont un accès à 68 % de la moyenne nationale contre 118 % dans les communes pôles (50 points d'écart)

    > - Kinésithérapeutes : 75 contre 114

    > - Généralistes, infirmiers et sages-femmes : l'écart est autour de 20 points (environ 86 contre 107)

    > - L'écart est stable entre 2022 et 2024 pour toutes les professions.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    #### Écart d'accès entre les 10 % les mieux et les moins bien dotés (rapport D10/D1)
    """)
    return


@app.cell
def _(df_dixiemes, pl):
    # Rapport D10/D1 par profession et par année

    df_rapport_d10_d1 = (
        df_dixiemes
        .group_by("profession", "annee")
        .agg(
            (
                pl.col("apl_moyen").filter(pl.col("dixieme") == 10).first()
                / pl.col("apl_moyen").filter(pl.col("dixieme") == 1).first()
            ).round(2).alias("rapport_d10_d1")
        )
        .sort("profession", "annee")
    )
    df_rapport_d10_d1.pivot(on="annee", index="profession", values="rapport_d10_d1")
    return


@app.cell
def _():
    return


@app.cell
def _(df_dixiemes, pl):
    # Evolution du 1er au 10ème entre 2022 et 2024

    evolution_extremes = (
        df_dixiemes
        .group_by("profession")
        .agg(
            pl.col("apl_moyen").filter(pl.col("dixieme") == 1, pl.col("annee") == 2022).first().alias("d1_2022"),
            pl.col("apl_moyen").filter(pl.col("dixieme") == 1, pl.col("annee") == 2024).first().alias("d1_2024"),
            pl.col("apl_moyen").filter(pl.col("dixieme") == 10, pl.col("annee") == 2022).first().alias("d10_2022"),
            pl.col("apl_moyen").filter(pl.col("dixieme") == 10, pl.col("annee") == 2024).first().alias("d10_2024"),
        )
        .with_columns(
            ((pl.col("d1_2024") - pl.col("d1_2022")) / pl.col("d1_2022") * 100).round(1).alias("evol_d1_pct"),
            ((pl.col("d10_2024") - pl.col("d10_2022")) / pl.col("d10_2022") * 100).round(1).alias("evol_d10_pct"),
        )
        .sort("profession")
    )
    evolution_extremes
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    > **Commentaire : Evolution APL entre 10èmes de population (2022-2024)**

    > - Les généralistes sont la seule profession où la dégradation touche surtout les habitants déjà les moins bien dotés. l'accès des 10 % les moins bien dotés qui a reculé de 10 % pendant que celui des mieux dotés est stable

    > - Chirurgiens-dentistes : l'écart se creuse légèrement par les deux bouts. Les moins bien dotés ont un peu reculé alors les mieux dotés ont progressé

    > - Kinésithérapeutes : une progression des deux côtés mais un peu plus rapide pour les mieux dotés

    > - Infirmiers : une légère baisse des deux côtés

    > - Sages-femmes : l'écart se réduit par le bas avec les moins bien dotés qui progressé deux fois plus vite (+9 %) que les mieux dotés (+4 %)
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 3. Datavisualisations proposées
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    #### Villes-centre et communes voisines
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    > Villes-centre : communes qui concentrent les commerces et services du quotidien de son bassin de vie (Insee)

    > Communes voisines : les autres communes de ce bassin
    """)
    return


@app.cell
def _(data_apl, mo):
    # Création du filtre département

    filtre_departement_g2 = mo.ui.dropdown(
        options=["France entière"] + sorted(data_apl["departement"].drop_nulls().unique().to_list()),
        value="France entière",
        label="Département",
    )
    filtre_departement_g2
    return (filtre_departement_g2,)


@app.cell
def _(data_apl, filtre_departement_g2, pl, stats_nationales_habitants):
    # Création de la table du graphique

    _donnees = data_apl.filter(
        pl.col("annee") == 2024,
        pl.col("type_commune_bv").is_in(["00", "20"]),
        pl.col("apl").is_not_null(),
    )

    if filtre_departement_g2.value != "France entière":
        _donnees = _donnees.filter(pl.col("departement") == filtre_departement_g2.value)

    graph2_data = (
        _donnees
        .with_columns(
            pl.when(pl.col("type_commune_bv") == "20")
            .then(pl.lit("Villes-centre"))
            .otherwise(pl.lit("Communes voisines"))
            .alias("groupe")
        )
        .group_by("profession", "groupe")
        .agg(
            ((pl.col("apl") * pl.col("pop_std")).sum() / pl.col("pop_std").sum()).alias("apl_moyen"),
            pl.col("pop_totale").sum().round(0).alias("population"),
        )
        .join(
            stats_nationales_habitants
            .filter(pl.col("annee") == 2024)
            .select("profession", "moyenne_ponderee"),
            on="profession",
        )
        .with_columns(
            (pl.col("apl_moyen") / pl.col("moyenne_ponderee") * 100).round(0).cast(pl.Int32).alias("indice")
        )
        .select("profession", "groupe", "indice", "population")
        .sort("profession", "groupe")
    )
    graph2_data
    return (graph2_data,)


@app.cell
def _(alt, filtre_departement_g2, graph2_data, mo, pl):
    # Création du graphique

    LIBELLES_PROFESSIONS = {
        "chirurgiens_dentistes": "Chirurgiens-dentistes",
        "kinesitherapeutes": "Kinésithérapeutes",
        "medecins_generalistes": "Médecins généralistes",
        "infirmiers": "Infirmiers",
        "sages_femmes": "Sages-femmes",
    }

    COULEURS_GROUPES = {
        "Communes voisines": "#D1495B",
        "Villes-centre": "#B8B8B8",   
    }

    # Ordre des professions suivant l'écart

    _ordre = (
        graph2_data
        .pivot(on="groupe", index="profession", values="indice")
        .with_columns((pl.col("Villes-centre") - pl.col("Communes voisines")).alias("ecart"))
        .sort("ecart", descending=True)
        ["profession"]
        .to_list()
    )

    _reference = pl.DataFrame({"x": [100], "libelle": ["moyenne nationale de chaque profession"]})

    _graphiques = []
    for _i, _profession in enumerate(_ordre):
        _df = graph2_data.filter(pl.col("profession") == _profession)
        _dernier = _i == len(_ordre) - 1

        _base = alt.Chart(_df).encode(
            y=alt.Y("groupe:N", title=None, sort=["Communes voisines", "Villes-centre"]),
            x=alt.X(
                "indice:Q",
                scale=alt.Scale(domain=[0, 140]),
                title="Indice (100 = moyenne nationale de la profession)" if _dernier else None,
                axis=alt.Axis(labels=_dernier, ticks=_dernier),
            ),
        )

        _barres = _base.mark_bar().encode(
            color=alt.Color(
                "groupe:N",
                scale=alt.Scale(domain=list(COULEURS_GROUPES), range=list(COULEURS_GROUPES.values())),
                legend=None,
            ),
            tooltip=[
                alt.Tooltip("groupe:N", title="Groupe"),
                alt.Tooltip("indice:Q", title="Indice"),
                alt.Tooltip("population:Q", title="Population", format=",.0f"),
            ],
        )

        _valeurs = _base.mark_text(align="left", dx=4, fontWeight="bold").encode(text="indice:Q")

        _ligne = alt.Chart(_reference).mark_rule(color="black", strokeDash=[4, 4]).encode(x="x:Q")

        _couches = [_barres, _valeurs, _ligne]

        if _i == 0:
            _libelle_ligne = (
                alt.Chart(_reference)
                .mark_text(align="left", dx=4, dy=-8, fontSize=11, fontStyle="italic")
                .encode(x="x:Q", y=alt.value(0), text="libelle:N")
            )
            _couches.append(_libelle_ligne)

        _graphiques.append(
            alt.layer(*_couches).properties(
                title=LIBELLES_PROFESSIONS[_profession],
                width=300,
                height=40,
            )
        )

    _territoire = filtre_departement_g2.value

    _source = (
        alt.Chart(pl.DataFrame({
            "texte": ["Source : DREES, APL 2024 ; Insee, bassins de vie 2022. Indice 100 = moyenne nationale de la profession."]
        }))
        .mark_text(align="left", fontSize=10, color="gray")
        .encode(text="texte:N", x=alt.value(0))
        .properties(width=500, height=15)
    )

    graphique_villes_centres = alt.vconcat(*_graphiques, _source, spacing=15).properties(
        title=f"APL villes-centre et communes voisines ({_territoire}, 2024)"
    )

    _dentistes = graph2_data.filter(pl.col("profession") == "chirurgiens_dentistes")
    _indice_voisines = _dentistes.filter(pl.col("groupe") == "Communes voisines")["indice"][0]
    _indice_villes = _dentistes.filter(pl.col("groupe") == "Villes-centre")["indice"][0]


    def _ecart_moyenne(indice):
        """Traduit un indice en écart à la moyenne nationale, en mots."""
        if indice < 100:
            return f"inférieur de {100 - indice} %"
        if indice > 100:
            return f"supérieur de {indice - 100} %"
        return "égal"


    _lecture = mo.md(
        f"**Lecture** : En 2024, les habitants des communes voisines des villes-centres ont un accès aux dentistes "
        f"{_ecart_moyenne(_indice_voisines)} à la moyenne nationale (indice {_indice_voisines}), "
        f"contre un accès {_ecart_moyenne(_indice_villes)} pour les habitants des villes-centres (indice {_indice_villes})."
    )

    _definitions = mo.md(
        "*Villes-centre : communes qui concentrent les commerces et services du quotidien de son bassin de vie (Insee). "
        "Communes voisines : les autres communes de ce bassin.*"
    )

    mo.vstack([filtre_departement_g2, graphique_villes_centres, _lecture, _definitions])
    return (LIBELLES_PROFESSIONS,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    > Commentaire :

    > En 2024, les habitants des villes-centres ont plus d'accès aux soins que ceux des communes voisines, pour les 5 professions.

    > Chez les chirurgiens-dentistes, l'écart est le plus fort. Avec 118 contre 68, les habitants des villes-centres ont environ 1,7 fois plus accès à un dentiste. Pour les kinésithérapeutes, 114 contre 75, soit environ 1,5 fois plus.

    > En ce qui concerne les infirmiers, les médecins généralistes et les sages-femmes, on note environ 107 contre 86, soit un écart d'environ 20 points. Ces professions sont mieux réparties hors des villes.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    #### Inégalités d'accès entre les 10 % les mieux et les moins bien dotés
    """)
    return


@app.cell
def _(mo):
    # Création du filtre Année

    filtre_annee_g3 = mo.ui.radio(
        options=["2022", "2023", "2024"],
        value="2024",
        label="Année",
        inline=True,
    )
    return (filtre_annee_g3,)


@app.cell
def _(LIBELLES_PROFESSIONS, df_dixiemes, filtre_annee_g3, pl):
    # La table du graphique

    _rapports = (
        df_dixiemes
        .group_by("profession", "annee")
        .agg(
            (
                pl.col("apl_moyen").filter(pl.col("dixieme") == 10).first()
                / pl.col("apl_moyen").filter(pl.col("dixieme") == 1).first()
            ).alias("rapport").round(2)
        )
        .with_columns(
            pl.col("profession").replace_strict(LIBELLES_PROFESSIONS).alias("libelle"),
            pl.col("rapport").round(1).cast(pl.String).str.replace(r"\.", ",").alias("rapport_txt"),
        )
        .with_columns((pl.col("rapport_txt") + " fois plus").alias("etiquette"))
    )

    # Ordre fixe des professions
    ORDRE_PROFESSIONS_G3 = (
        _rapports
        .filter(pl.col("annee") == 2024)
        .sort("rapport", descending=True)
        ["libelle"]
        .to_list()
    )

    # Échelle fixe pour toutes les années
    RAPPORT_MAX_G3 = _rapports["rapport"].max()

    # Données de l'année choisie
    annee_g3 = int(filtre_annee_g3.value)
    graph3_annee = _rapports.filter(pl.col("annee") == annee_g3)
    graph3_annee
    return ORDRE_PROFESSIONS_G3, RAPPORT_MAX_G3, annee_g3, graph3_annee


@app.cell
def _(
    ORDRE_PROFESSIONS_G3,
    RAPPORT_MAX_G3,
    alt,
    annee_g3,
    filtre_annee_g3,
    graph3_annee,
    mo,
    pl,
):
    # Graphique

    COULEUR_ACCENT = "#D1495B" 
    COULEUR_GRIS = "#B8B8B8"

    _barres = (
        alt.Chart(graph3_annee)
        .mark_bar(height=20)
        .encode(
            x=alt.X("rapport:Q", axis=None, scale=alt.Scale(domain=[0, RAPPORT_MAX_G3 * 1.45])),
            y=alt.Y(
                "libelle:N",
                sort=ORDRE_PROFESSIONS_G3,
                title=None,
                axis=alt.Axis(ticks=False, domain=False, labelLimit=200),
            ),
            color=alt.condition(
                alt.datum.profession == "chirurgiens_dentistes",
                alt.value(COULEUR_ACCENT),
                alt.value(COULEUR_GRIS),
            ),
            tooltip=[
                alt.Tooltip("libelle:N", title="Profession"),
                alt.Tooltip("etiquette:N", title="Rapport"),
            ],
        )
    )

    _etiquettes = _barres.mark_text(align="left", dx=4, color="black").encode(
        text="etiquette:N",
    )

    graphique_inegalites = (
        (_barres + _etiquettes)
        .properties(
            width=350,
            height=180,
            title=alt.TitleParams(
                text=f"Accès des 10 % les mieux dotés rapporté à celui des 10 % les moins bien dotés en {annee_g3}",
                anchor="start",
            ),
        )
        .configure_view(stroke=None)
    )

    _valeur_dentistes = graph3_annee.filter(
        pl.col("profession") == "chirurgiens_dentistes"
    )["rapport_txt"][0]

    _lecture = mo.md(
        f"**Lecture** : En {annee_g3}, les 10 % de la population les mieux dotés en chirurgiens-dentistes "
        f"ont {_valeur_dentistes} fois plus accès à un dentiste que les 10 % les moins bien dotés."
    )

    _source = mo.md(
        "*Source : DREES, Indicateurs d'APL moyens par dixièmes de population, 2022-2024.*"
    )

    mo.vstack([filtre_annee_g3, graphique_inegalites, _lecture, _source])
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    > **Commentaire : inégalités d'accès entre les 10 % les mieux et les moins bien dotés**

    > - Les dentistes sont la profession la plus inégalement répartie avec les 10 % les mieux dotés qui ont 8 fois plus accès que les 10 % les moins bien dotés. Viennent ensuite les kinés (6,8) et les infirmiers (6,1)
    > - Les généralistes sont la profession la mieux répartie (4,3) mais c'est la seule où l'écart augmente nettement depuis 2022 (+11 %, de 3,9 à 4,3). Il augmente parce que les moins bien dotés perdent de l'accès
    > - Les sages-femmes sont la seule profession où l'écart se réduit (de 5,1 à 4,9)
    > - Pour les autres professions, l'écart est presque stable, très légèrement en hausse pour les dentistes (+3 %)
    """)
    return


@app.cell
def _():
    return


@app.cell
def _():
    return


@app.cell
def _():
    return


@app.cell
def _():
    return


@app.cell
def _():
    return


@app.cell
def _():
    return


@app.cell
def _():
    return


@app.cell
def _():
    return


if __name__ == "__main__":
    app.run()
