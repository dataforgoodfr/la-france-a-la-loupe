import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium")


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # [DV1] Qui sont les médecins en France ? (Issue #121)
    ### Exploration de la source DREES

    **Contexte** : la data viz 1 cherche à répondre à « Qui sont les médecins (soignants) en France ? » : d'où viennent-ils, où sont-ils, comment travaillent-ils (data viz souhaitée à ce stade : une carte)

    **Objectif de ce notebook (étape 1)** : sélectionner les sources utiles. On explore la source « La démographie des professionnels de santé depuis 2012 » de la DREES pour vérifier si elle est fiable et à quelles questions elle répond parmi: d'où viennent-ils, où sont-ils, comment travaillent-ils. Après chaque vérification : constat (conclusion) et notes des pbs (corrections dans une étape suivante)

    **Source** :
    - Fichier : `Médecins RPPS 2012-2026.xlsx` de la DREES, publié le 2 juillet 2026, licence Ouverte v2.0 (Etalab)
    - Lien : https://data.drees.solidarites-sante.gouv.fr/explore/dataset/la-demographie-des-professionnels-de-sante-depuis-2012/information/

    **Table étudiée ici (onglet excel)** : `effectifs` (nombre de médecins en activité au 1er janvier, de 2012 à 2026). Les autres tables du fichier seront explorées ensuite

    **Méthode** :
    - Profilage en 7 étapes : structure, contenu et complétude, unicité, cohérence des totaux, fiche d'identité des colonnes, évolution dans le temps, conformité
    - Aperçu de ce que la source dit des médecins à la section 8
    - Conclusion
    """)


@app.cell
def _():
    # Librairies utilisées : marimo pour le notebook, polars pour lire les tableaux
    import marimo as mo
    import polars as pl

    return mo, pl


@app.cell
def _(mo, pl):
    # On charge la table "effectifs" (données DREES récupérées par le projet)
    chemin_lake = mo.notebook_dir() / "../../data/dev/lake/sante"
    effectifs = pl.read_parquet(
        f"{chemin_lake}/medecins_rpps_2012_2026_effectifs/*.parquet"
    )
    # effectifs  # à décommenter pour afficher toute la table
    return (effectifs,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 1. Structure de la table `effectifs`
    """)


@app.cell
def _(effectifs, mo):
    # Dimensions et aperçu des 10 premières lignes
    mo.vstack(
        [
            mo.md(
                f"**Dimensions** : {effectifs.height} lignes × {effectifs.width} colonnes"
            ),
            # Aperçu des 10 premières lignes, avec le type de chaque colonne
            effectifs.head(10),
        ]
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Conclusion** : la table a 301 320 lignes et 23 colonnes. Chaque ligne est une combinaison de 8 critères de découpage (territoire, région, département, spécialités agrégées, spécialités, mode d'exercice, tranche d'âge, sexe), avec le nombre de médecins pour chaque année de 2012 à 2026. Les types sont corrects : texte pour les découpages, nombres entiers pour les effectifs.
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 2. Contenu et complétude des colonnes
    """)


@app.cell
def _(effectifs, pl):
    # Résumé de chaque colonne : nombre de valeurs, valeurs vides, min, max, moyenne
    effectifs.describe().with_columns(pl.col(pl.Float64).round(1))


@app.cell
def _(effectifs, pl):
    # Nombre de valeurs différentes dans chaque colonne
    effectifs.select(pl.all().n_unique())


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Conclusion** :
    - Aucune case vide dans la table.
    - Les effectifs vont de 0 à 242 185 (le total France entière en 2026).
    - 26 % des effectifs valent 0. Ce sont de vrais zéros, présents dans l'Excel d'origine : certaines combinaisons très fines n'ont aucun médecin (par exemple une spécialité rare, dans un petit département, pour une tranche d'âge).
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 3. Unicité
    """)


@app.cell
def _(effectifs, mo):
    # Les 8 colonnes de découpage : chaque combinaison doit être unique (clé de la table)
    cle = [
        "territoire",
        "region",
        "departement",
        "specialites_agregees",
        "specialites",
        "exercice",
        "tranche_age",
        "sexe",
    ]
    mo.md(f"""
    - Lignes entièrement en double : **{effectifs.is_duplicated().sum()}**
    - Combinaisons de découpage en double : **{effectifs.select(cle).is_duplicated().sum()}**
    """)
    return (cle,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Conclusion** : la table ne contient aucun doublon. Chaque combinaison territoire × spécialité × mode d'exercice × tranche d'âge × sexe n'apparaît qu'une fois : ces 8 colonnes forment donc une clé unique, ce qui permet de relier cette table à d'autres sans créer de doublons.

    Attention en revanche aux sommes : la table contient des lignes de total (voir section 4).
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 4. Cohérence des totaux
    """)


@app.cell
def _(effectifs, mo, pl):
    # Sexe : le total « 0-Ensemble » doit être égal à Hommes + Femmes (vérifié sur 2026)
    _totaux = effectifs.filter(pl.col("sexe") == "0-Ensemble")
    _detail = effectifs.filter(pl.col("sexe") != "0-Ensemble")
    # Colonnes qui relient un total à son détail : toutes sauf celle qu'on vérifie
    _cles = [
        "territoire",
        "region",
        "departement",
        "specialites_agregees",
        "specialites",
        "exercice",
        "tranche_age",
    ]
    _valeur = "effectif_2026"

    # Somme du détail, puis comparaison avec la ligne de total
    _sommes = _detail.group_by(_cles).agg(pl.col(_valeur).sum().alias("somme_detail"))
    _comparaison = _totaux.join(_sommes, on=_cles)
    _ecarts = _comparaison.filter(pl.col(_valeur) != pl.col("somme_detail"))
    mo.md(
        f"Sexe : Ensemble = Hommes + Femmes : combinaisons comparées : {_comparaison.height} ; écarts : **{_ecarts.height}**"
    )


@app.cell
def _(effectifs, mo, pl):
    # Âge : le total « 00-Ensemble » doit être égal à la somme des 11 tranches d'âge
    _totaux = effectifs.filter(pl.col("tranche_age") == "00-Ensemble")
    _detail = effectifs.filter(pl.col("tranche_age") != "00-Ensemble")
    # Colonnes qui relient un total à son détail : toutes sauf celle qu'on vérifie
    _cles = [
        "territoire",
        "region",
        "departement",
        "specialites_agregees",
        "specialites",
        "exercice",
        "sexe",
    ]
    _valeur = "effectif_2026"

    # Somme du détail, puis comparaison avec la ligne de total
    _sommes = _detail.group_by(_cles).agg(pl.col(_valeur).sum().alias("somme_detail"))
    _comparaison = _totaux.join(_sommes, on=_cles)
    _ecarts = _comparaison.filter(pl.col(_valeur) != pl.col("somme_detail"))
    mo.md(
        f"Âge : Ensemble = somme des tranches d'âge : combinaisons comparées : {_comparaison.height} ; écarts : **{_ecarts.height}**"
    )


@app.cell
def _(effectifs, mo, pl):
    # Mode d'exercice : le total « 0-Ensemble » doit être égal à la somme des 4 modes
    _totaux = effectifs.filter(pl.col("exercice") == "0-Ensemble")
    _detail = effectifs.filter(pl.col("exercice") != "0-Ensemble")
    # Colonnes qui relient un total à son détail : toutes sauf celle qu'on vérifie
    _cles = [
        "territoire",
        "region",
        "departement",
        "specialites_agregees",
        "specialites",
        "tranche_age",
        "sexe",
    ]
    _valeur = "effectif_2026"

    # Somme du détail, puis comparaison avec la ligne de total
    _sommes = _detail.group_by(_cles).agg(pl.col(_valeur).sum().alias("somme_detail"))
    _comparaison = _totaux.join(_sommes, on=_cles)
    _ecarts = _comparaison.filter(pl.col(_valeur) != pl.col("somme_detail"))
    mo.md(
        f"Mode d'exercice : Ensemble = somme des 4 modes : combinaisons comparées : {_comparaison.height} ; écarts : **{_ecarts.height}**"
    )


@app.cell
def _(effectifs, mo, pl):
    # Spécialités, niveau fin : dans chaque groupe agrégé, total = somme des spécialités
    _totaux = effectifs.filter(pl.col("specialites") == "00-Ensemble")
    _detail = effectifs.filter(pl.col("specialites") != "00-Ensemble")
    # Colonnes qui relient un total à son détail : toutes sauf celle qu'on vérifie
    _cles = [
        "territoire",
        "region",
        "departement",
        "specialites_agregees",
        "exercice",
        "tranche_age",
        "sexe",
    ]
    _valeur = "effectif_2026"

    # Somme du détail, puis comparaison avec la ligne de total
    _sommes = _detail.group_by(_cles).agg(pl.col(_valeur).sum().alias("somme_detail"))
    _comparaison = _totaux.join(_sommes, on=_cles)
    _ecarts = _comparaison.filter(pl.col(_valeur) != pl.col("somme_detail"))
    mo.md(
        f"Niveau fin (spécialités détaillées) : combinaisons comparées : {_comparaison.height} ; écarts : **{_ecarts.height}**"
    )


@app.cell
def _(effectifs, mo, pl):
    # Spécialités, niveau agrégé : total général = Médecine générale + Autres spécialités
    # On ne garde que les lignes de total des spécialités (specialites = 00-Ensemble)
    _lignes = effectifs.filter(pl.col("specialites") == "00-Ensemble")
    _totaux = _lignes.filter(pl.col("specialites_agregees") == "00-Ensemble")
    _detail = _lignes.filter(pl.col("specialites_agregees") != "00-Ensemble")
    # Colonnes qui relient un total à son détail : toutes sauf celle qu'on vérifie
    _cles = [
        "territoire",
        "region",
        "departement",
        "exercice",
        "tranche_age",
        "sexe",
    ]
    _valeur = "effectif_2026"

    # Somme du détail, puis comparaison avec la ligne de total
    _sommes = _detail.group_by(_cles).agg(pl.col(_valeur).sum().alias("somme_detail"))
    _comparaison = _totaux.join(_sommes, on=_cles)
    _ecarts = _comparaison.filter(pl.col(_valeur) != pl.col("somme_detail"))
    mo.md(
        f"Niveau agrégé (Médecine générale + Autres) : combinaisons comparées : {_comparaison.height} ; écarts : **{_ecarts.height}**"
    )


@app.cell
def _(effectifs, mo, pl):
    # Région = somme de ses départements
    _totaux = effectifs.filter(pl.col("departement") == "000-Ensemble")
    _detail = effectifs.filter(pl.col("departement") != "000-Ensemble")
    # Colonnes qui relient un total à son détail : toutes sauf celle qu'on vérifie
    _cles = [
        "territoire",
        "region",
        "specialites_agregees",
        "specialites",
        "exercice",
        "tranche_age",
        "sexe",
    ]
    _valeur = "effectif_2026"

    # Somme du détail, puis comparaison avec la ligne de total
    _sommes = _detail.group_by(_cles).agg(pl.col(_valeur).sum().alias("somme_detail"))
    _comparaison = _totaux.join(_sommes, on=_cles)
    _ecarts = _comparaison.filter(pl.col(_valeur) != pl.col("somme_detail"))
    mo.md(
        f"Région = somme des départements : combinaisons comparées : {_comparaison.height} ; écarts : **{_ecarts.height}**"
    )


@app.cell
def _(effectifs, mo, pl):
    # Territoire = somme de ses régions
    # On ne garde que les lignes de total département
    _lignes = effectifs.filter(pl.col("departement") == "000-Ensemble")
    _totaux = _lignes.filter(pl.col("region") == "00-Ensemble")
    _detail = _lignes.filter(pl.col("region") != "00-Ensemble")
    # Colonnes qui relient un total à son détail : toutes sauf celle qu'on vérifie
    _cles = [
        "territoire",
        "specialites_agregees",
        "specialites",
        "exercice",
        "tranche_age",
        "sexe",
    ]
    _valeur = "effectif_2026"

    # Somme du détail, puis comparaison avec la ligne de total
    _sommes = _detail.group_by(_cles).agg(pl.col(_valeur).sum().alias("somme_detail"))
    _comparaison = _totaux.join(_sommes, on=_cles)
    _ecarts = _comparaison.filter(pl.col(_valeur) != pl.col("somme_detail"))
    mo.md(
        f"Territoire = somme des régions : combinaisons comparées : {_comparaison.height} ; écarts : **{_ecarts.height}**"
    )


@app.cell
def _(effectifs, mo, pl):
    # France entière = métropole + DROM + COM
    # On ne garde que les lignes de total département et région
    _lignes = effectifs.filter(
        pl.col("departement") == "000-Ensemble", pl.col("region") == "00-Ensemble"
    )
    _totaux = _lignes.filter(pl.col("territoire") == "0-France entière")
    _detail = _lignes.filter(pl.col("territoire") != "0-France entière")
    # Colonnes qui relient un total à son détail : toutes sauf celle qu'on vérifie
    _cles = [
        "specialites_agregees",
        "specialites",
        "exercice",
        "tranche_age",
        "sexe",
    ]
    _valeur = "effectif_2026"

    # Somme du détail, puis comparaison avec la ligne de total
    _sommes = _detail.group_by(_cles).agg(pl.col(_valeur).sum().alias("somme_detail"))
    _comparaison = _totaux.join(_sommes, on=_cles)
    _ecarts = _comparaison.filter(pl.col(_valeur) != pl.col("somme_detail"))
    mo.md(
        f"France entière = métropole + DROM + COM : combinaisons comparées : {_comparaison.height} ; écarts : **{_ecarts.height}**"
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Conclusion** : les totaux sont cohérents sur toutes les colonnes de découpage (0 écart) :

    | Colonne | Valeur « total » | Combinaisons comparées | Écarts |
    |---|---|---|---|
    | sexe | 0-Ensemble | 107 983 | 0 |
    | tranche_age | 00-Ensemble | 30 477 | 0 |
    | exercice | 0-Ensemble | 70 455 | 0 |
    | specialites (niveau fin) | 00-Ensemble | 43 442 | 0 |
    | specialites_agregees | 00-Ensemble | 22 131 | 0 |
    | departement → région | 000-Ensemble | 49 031 | 0 |
    | region → territoire | 00-Ensemble | 6 523 | 0 |
    | territoire → France entière | 0-France entière | 3 058 | 0 |

    Les lignes « Ensemble » sont donc de vrais totaux, cohérents avec le détail.

    **Attention pour la suite** : chaque colonne contient des lignes de total, et les territoires s'emboîtent (département, région, territoire, France entière). Pour compter des médecins, il faut choisir un seul niveau par colonne, sinon on compte plusieurs fois les mêmes personnes.

    **Limite** : vérification faite sur l'effectif 2026 seulement, pas sur les années 2012 à 2025.
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 5. Fiche d'identité des colonnes

    Pour chaque colonne : nombre de valeurs, min, max et liste des valeurs (si 20 ou moins)
    """)


@app.cell
def _(effectifs, mo, pl):
    # Tableau avec une ligne par colonne de la table
    _lignes = []
    for _colonne in effectifs.columns:
        _serie = effectifs[_colonne]
        # Liste des valeurs, seulement pour les colonnes texte qui en ont 20 ou moins
        # (sinon la liste serait trop longue à lire)
        _valeurs = ""
        if _serie.dtype == pl.String and _serie.n_unique() <= 20:
            _valeurs = ", ".join(_serie.drop_nulls().unique().sort())
        _lignes.append(
            {
                "colonne": _colonne,
                "nb de valeurs": _serie.n_unique(),
                "min": str(_serie.min()),
                "max": str(_serie.max()),
                "valeurs": _valeurs,
            }
        )
    mo.ui.table(_lignes, page_size=25, selection=None)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Conclusion** :
    - La table a 8 colonnes de découpage (texte) et 15 colonnes d'effectifs (nombres entiers), une par année de 2012 à 2026.
    - Chaque colonne de découpage a une valeur de total, mais son code change selon la colonne : `0-Ensemble`, `00-Ensemble` ou `000-Ensemble` (`0-France entière` pour territoire).
    - Les valeurs sont préfixées par un code numérique (`1-Libéral`, `11-Ile de France`…), utile pour trier, mais qu'il faudra séparer du libellé au nettoyage.
    - Les départements suivent le format `001 -Ain` (code sur 3 chiffres), sauf deux libellés irréguliers (`972 - Martinique`, `999- COM ou Etranger`) : à reprendre en section 7 (conformité).
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 6. Évolution dans le temps
    """)


@app.cell
def _(effectifs, mo, pl):
    # Ligne « tous les médecins de France » (toutes les colonnes au niveau total),
    # puis une ligne par année avec l'écart par rapport à l'année précédente
    ligne_france = effectifs.filter(
        pl.col("territoire") == "0-France entière",
        pl.col("specialites_agregees") == "00-Ensemble",
        pl.col("specialites") == "00-Ensemble",
        pl.col("exercice") == "0-Ensemble",
        pl.col("tranche_age") == "00-Ensemble",
        pl.col("sexe") == "0-Ensemble",
    )
    evolution = (
        ligne_france.select(pl.col("^effectif_.*$"))
        .unpivot(variable_name="annee", value_name="effectif")
        .with_columns(pl.col("annee").str.replace("effectif_", "").cast(pl.Int32))
        .with_columns(variation=pl.col("effectif").diff())
    )
    mo.ui.table(evolution, page_size=10, selection=None)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Conclusion** :

    Évolution du nombre de médecins en activité (France entière) :

    | Période | Variation par an | Lecture |
    |---|---|---|
    | 2012 à 2018 | +1 300 à +2 000 | croissance régulière (moins de 1 % par an) |
    | 2019 à 2023 | irrégulière : +18, +2 234, +648, +912, +1 285 | à-coups |
    | 2024 à 2026 | +3 273, +3 798, +4 971 | accélération (+1,4 %, +1,6 %, +2,1 %) |

    - **Pas de rupture de série déclarée par la DREES** : elle présente l'accélération 2024-2026 comme une vraie hausse, portée par les médecins diplômés à l'étranger (7 % en 2012, 11 % en 2026) et par les générations formées après la hausse du numerus clausus (2000-2020).
    - **À noter, extraction 2024** : le RPPS a été extrait au 30 septembre 2024, et non au 1er janvier. La DREES a reconstruit l'activité au 1er janvier à partir des dates de début et de fin d'activité. Prudence sur la comparaison 2023 → 2024.
    - **Anomalie à étudier, 2019** : +18 médecins seulement, puis +2 234 en 2020. Aucune explication dans la documentation DREES. Piste : regarder par mode d'exercice et par territoire pour voir où se trouve le creux.
    - **À noter, champ de la table** : médecins en activité au 1er janvier (remplaçants compris), hors internes, étudiants, bénévoles et Service de santé des armées. Les médecins diplômés hors UE encore en procédure (faisant fonction d'interne, stagiaires associés) ne sont donc pas comptés.
    - **Piste pour la Dataviz** : la hausse des diplômés à l'étranger répond directement à la question « d'où viennent-ils ? ». À croiser avec la table par lieu de diplôme.

    Sources : Lisez-moi DREES « La démographie des professionnels de santé depuis 2012 » ; communiqués DREES des 28/07/2025 et 02/07/2026.
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 7. Conformité des codes départements
    """)


@app.cell
def _(effectifs, mo):
    # Liste des valeurs de la colonne département, pour vérifier leur format
    mo.ui.table(
        effectifs.select("departement").unique().sort("departement"),
        page_size=10,
        selection=None,
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Constat** :
    - **Format des codes** : les départements sont codés sur 3 chiffres (`001 -Ain`, `02A -Corse-du-Sud`), alors que le code officiel INSEE en a 2 (`01`, `2A`). Les DROM sont déjà sur 3 chiffres (`971`…`976`) comme à l'INSEE. Sans conversion, impossible de relier la table à un fond de carte ou aux autres sources de l'équipe.
    - **Libellés irréguliers** : presque tous suivent le format `001 -Ain`, sauf `972 - Martinique` (espace en trop) et `999- COM ou Etranger` (espace en moins).
    - **Erreur de libellé** : le département `062` s'appelle « Nord-Pas-de-Calais » au lieu de « Pas-de-Calais ».
    - **Apostrophes manquantes** : « Côte-d Or », « Côtes-d Armor », « Val-d Oise ».
    - **Code hors France** : `999- COM ou Etranger` ne correspond à aucun département et ne pourra pas figurer sur une carte.

    **À corriger au nettoyage** : séparer code et libellé, convertir en code INSEE, corriger le libellé du 062. Les apostrophes et espaces n'ont pas d'importance si on relie par le code.
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 8. Ce que la source dit des médecins (2012 et 2026)
    """)


@app.cell
def _(effectifs, pl):
    # Répartition par sexe : France entière, toutes les colonnes au total sauf le sexe
    repartition_sexe = effectifs.filter(
        pl.col("territoire") == "0-France entière",
        pl.col("specialites_agregees") == "00-Ensemble",
        pl.col("specialites") == "00-Ensemble",
        pl.col("exercice") == "0-Ensemble",
        pl.col("tranche_age") == "00-Ensemble",
        pl.col("sexe") != "0-Ensemble",
    ).select("sexe", "effectif_2012", "effectif_2026")

    # Part de chaque ligne dans le total de l'année, en %
    _total_2012 = repartition_sexe["effectif_2012"].sum()
    _total_2026 = repartition_sexe["effectif_2026"].sum()
    repartition_sexe.with_columns(
        part_2012=(pl.col("effectif_2012") / _total_2012 * 100).round(1),
        part_2026=(pl.col("effectif_2026") / _total_2026 * 100).round(1),
    )


@app.cell
def _(effectifs, pl):
    # Répartition par tranche d'âge (même principe)
    repartition_age = effectifs.filter(
        pl.col("territoire") == "0-France entière",
        pl.col("specialites_agregees") == "00-Ensemble",
        pl.col("specialites") == "00-Ensemble",
        pl.col("exercice") == "0-Ensemble",
        pl.col("tranche_age") != "00-Ensemble",
        pl.col("sexe") == "0-Ensemble",
    ).select("tranche_age", "effectif_2012", "effectif_2026")

    # Part de chaque ligne dans le total de l'année, en %
    _total_2012 = repartition_age["effectif_2012"].sum()
    _total_2026 = repartition_age["effectif_2026"].sum()
    repartition_age.with_columns(
        part_2012=(pl.col("effectif_2012") / _total_2012 * 100).round(1),
        part_2026=(pl.col("effectif_2026") / _total_2026 * 100).round(1),
    )


@app.cell
def _(effectifs, pl):
    # Répartition par spécialité détaillée (les deux colonnes de spécialité sans leurs totaux)
    repartition_specialite = effectifs.filter(
        pl.col("territoire") == "0-France entière",
        pl.col("specialites_agregees") != "00-Ensemble",
        pl.col("specialites") != "00-Ensemble",
        pl.col("exercice") == "0-Ensemble",
        pl.col("tranche_age") == "00-Ensemble",
        pl.col("sexe") == "0-Ensemble",
    ).select("specialites", "effectif_2012", "effectif_2026")

    # Part de chaque ligne dans le total de l'année, en %
    _total_2012 = repartition_specialite["effectif_2012"].sum()
    _total_2026 = repartition_specialite["effectif_2026"].sum()
    repartition_specialite.with_columns(
        part_2012=(pl.col("effectif_2012") / _total_2012 * 100).round(1),
        part_2026=(pl.col("effectif_2026") / _total_2026 * 100).round(1),
    )


@app.cell
def _(effectifs, pl):
    # Répartition par mode d'exercice (même principe)
    repartition_exercice = effectifs.filter(
        pl.col("territoire") == "0-France entière",
        pl.col("specialites_agregees") == "00-Ensemble",
        pl.col("specialites") == "00-Ensemble",
        pl.col("exercice") != "0-Ensemble",
        pl.col("tranche_age") == "00-Ensemble",
        pl.col("sexe") == "0-Ensemble",
    ).select("exercice", "effectif_2012", "effectif_2026")

    # Part de chaque ligne dans le total de l'année, en %
    _total_2012 = repartition_exercice["effectif_2012"].sum()
    _total_2026 = repartition_exercice["effectif_2026"].sum()
    repartition_exercice.with_columns(
        part_2012=(pl.col("effectif_2012") / _total_2012 * 100).round(1),
        part_2026=(pl.col("effectif_2026") / _total_2026 * 100).round(1),
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Conclusion** : la source répond bien à la question « qui sont-ils ? ». Entre 2012 et 2026 :
    - **La profession se féminise** : 50,8 % de femmes en 2026, contre 41,3 % en 2012.
    - **Elle rajeunit et vieillit à la fois** : les moins de 40 ans passent de 16,6 % à 31,4 %, les 65 ans et plus de 6,2 % à 17,5 %. Les 50-64 ans, majoritaires en 2012 (54,0 %), ne sont plus que 30,0 %.
    - **La médecine générale recule** : 41,7 % des médecins en 2026, contre 47,0 % en 2012. La catégorie « Autre spécialité » progresse le plus (10,2 % → 14,1 %), mais elle n'est pas détaillée dans cette table.

    La source répond aussi en partie aux autres questions de la Dataviz :

    | Question | Réponse de la source |
    |---|---|
    | Où sont-ils ? | Oui : effectifs par département et région. Pour la densité (médecins pour 100 000 habitants), voir la table `densites`. |
    | Comment exercent-ils ? | En partie : le libéral recule (51,4 % → 41,7 %), l'exercice mixte progresse (8,1 % → 13,2 %). Pas de durée de travail ni de type d'établissement détaillé. |
    | D'où viennent-ils ? | Pas cette table : aucune information sur le diplôme. La table `effectifs_par_lieu_diplome` du même fichier donne la région de diplôme (régions françaises + « Etranger », sans distinguer UE et hors UE). |
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Conclusion exploration de la source : constats sur la table `effectifs`

    **En résumé** : la source DREES (table `effectifs`) est fiable et exploitable après un léger nettoyage. Elle répond bien à « où sont-ils ? » (carte par département), en partie à « comment travaillent-ils ? », et il faudra une autre table ou une autre source pour « d'où viennent-ils ? ».

    **Ce qu'on sait**
    - 301 320 lignes × 23 colonnes : 8 colonnes de découpage (territoire, région, département, spécialités agrégées, spécialités, mode d'exercice, tranche d'âge, sexe) et 15 colonnes d'effectifs, de 2012 à 2026.
    - Aucune case vide. Les zéros sont de vrais zéros.
    - Aucun doublon : les 8 colonnes de découpage forment une clé unique.
    - Les totaux sont cohérents sur toutes les colonnes (0 écart), mais la vérification n'a porté que sur 2026.
    - Champ : médecins en activité au 1er janvier, remplaçants compris, hors internes, étudiants, bénévoles et Service de santé des armées. Lieu = activité la plus récente.
    - Le nombre de médecins accélère depuis 2024 (+1,4 %, +1,6 %, +2,1 % par an). Selon la DREES, c'est une vraie hausse, portée notamment par les diplômés à l'étranger (7 % en 2012, 11 % en 2026).

    **Vérification avec les chiffres officiels** : nos chiffres 2026 sont les mêmes que ceux publiés par la DREES (communiqué du 02/07/2026). On peut donc faire confiance aux données.

    | Indicateur 2026 | Ce notebook | DREES |
    |---|---|---|
    | Médecins en activité | 242 185 | 242 200 |
    | Femmes | 50,8 % | 51 % |
    | Moins de 40 ans | 31,4 % | 31 % |
    | Libéral exclusif | 41,7 % | 42 % |
    | Mixte | 13,2 % | 13 % |

    **Ce que la source dit des médecins (2012 → 2026, voir section 8)**
    - Une profession qui se féminise (50,8 % de femmes), rajeunit (31,4 % de moins de 40 ans) et compte plus de médecins de 65 ans et plus (17,5 %).
    - La médecine générale recule (41,7 %), l'exercice libéral aussi (41,7 %), au profit de l'exercice mixte.

    **Verdict : cette source est-elle utile pour la Dataviz 1 ?**
    - **Où sont-ils ?** Oui : on a le nombre de médecins par département et par région. On pourra faire une carte, après avoir corrigé les codes départements (voir section 7).
    - **Comment travaillent-ils ?** En partie : on sait s'ils sont libéraux, salariés ou les deux. Mais pas leur temps de travail, ni le type d'établissement : il faudra une autre source.
    - **D'où viennent-ils ?** Pas avec cette table. Une autre table du même fichier (`effectifs_par_lieu_diplome`) donne la région où ils ont eu leur diplôme. Mais elle met tous les diplômés à l'étranger ensemble (UE et hors UE) : il faudra compléter avec des données sur les PADHUE.

    **Pistes d'insight pour la Dataviz** : les femmes sont majoritaires depuis 2025 ; la profession rajeunit et vieillit à la fois ; la hausse récente vient en partie des diplômés à l'étranger ; le libéral recule. La géographie (carte) reste à explorer avec la table `densites`.

    **Pièges pour l'utilisation**
    - Chaque colonne contient des lignes de total, avec un code différent selon la colonne (`0-Ensemble`, `00-Ensemble`, `000-Ensemble`, `0-France entière`). Les territoires s'emboîtent. Pour compter des médecins, il faut choisir un seul niveau par colonne, sinon on compte plusieurs fois les mêmes personnes.
    - Le point 2024 a été reconstruit par la DREES à partir d'une extraction au 30 septembre : prudence sur la comparaison 2023 → 2024.

    **À corriger au nettoyage**
    - Séparer le code du libellé dans toutes les colonnes de découpage.
    - Convertir les codes départements au format INSEE (`001` → `01`, `02A` → `2A`).
    - Corriger le libellé du département `062` (« Nord-Pas-de-Calais » → « Pas-de-Calais »).
    - Écarter `999- COM ou Etranger` pour la carte.

    **Questions ouvertes**
    - Anomalie 2019 : +18 médecins seulement, sans explication dans la documentation.
    - Les médecins diplômés hors UE encore en procédure ne sont pas dans cette table : limite à documenter pour « d'où viennent-ils ? ».
    """)


if __name__ == "__main__":
    app.run()
