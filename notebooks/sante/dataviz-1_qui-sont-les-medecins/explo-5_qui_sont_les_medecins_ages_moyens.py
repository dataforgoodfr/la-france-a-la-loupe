import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium")


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # [DV1] Exploration de la table ages_moyens (Issue #121)

    ## 1. Présentation

    - **Source** : `Médecins RPPS 2012-2026.xlsx`, DREES, « La démographie des professionnels de santé depuis 2012 », publié le 2 juillet 2026, Licence Ouverte v2.0
    - **Lien** : https://data.drees.solidarites-sante.gouv.fr/explore/dataset/la-demographie-des-professionnels-de-sante-depuis-2012/information/
    - **Table** : `medecins_rpps_2012_2026_ages_moyens` (onglet « Âges moyens »)
    - **Champ** : médecins inscrits à l'Ordre, actifs au 1er janvier, exerçant en France métropolitaine ou dans les DROM (Lisez-moi DREES). Âge moyen des médecins au 1er janvier de l'année. Dans l'Excel, ND = moins de 10 professionnels dans la case, « . » = aucun professionnel.
    """)


@app.cell
def _():
    # marimo pour le notebook, polars pour lire et manipuler les tableaux
    import marimo as mo
    import polars as pl

    return mo, pl


@app.cell
def _(mo, pl):
    # Dossier de la table dans le lake (data/dev/lake/sante)
    dossier_table = "medecins_rpps_2012_2026_ages_moyens"

    # Chemin vers le lake, à partir du dossier du notebook
    chemin_lake = mo.notebook_dir() / "../../../data/dev/lake/sante"

    # Lecture de tous les fichiers parquet du dossier dans un seul tableau
    table = pl.read_parquet(f"{chemin_lake}/{dossier_table}/*.parquet")
    return chemin_lake, table


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 2. Profilage

    ### 2.1 Structure
    """)


@app.cell
def _(mo, pl, table):
    # mo.vstack affiche plusieurs éléments les uns sous les autres
    mo.vstack(
        [
            # Nombre de lignes et de colonnes
            mo.md(f"**Dimensions** : {table.height} lignes × {table.width} colonnes"),
            # Aperçu des 10 premières lignes, avec le type de chaque colonne
            table.head(10).with_columns(pl.col(pl.Float64).round(2)),
        ]
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Constat** : 30477 lignes × 22 colonnes. Format large : 7 colonnes de découpage (territoire, region, departement, specialites_agregees, specialites, exercice, sexe) et une colonne d'âge moyen par année (am_2012 à am_2026), arrondie à 1 chiffre après la virgule. Mêmes découpages que `effectifs`, sans la tranche d'âge : chaque ligne a sa ligne « 00-Ensemble » dans `effectifs`. Preuve en 2.2 : les comptages totalisent 457155, soit 30477 lignes × 15 années, aucune ligne perdue au rapprochement.


    ### 2.2 Complétude
    """)


@app.cell
def _(pl, table):
    # Résumé de chaque colonne : nombre de valeurs, valeurs vides (null_count), min, max, moyenne
    table.describe().with_columns(pl.col(pl.Float64).round(1))


@app.cell
def _(mo, pl, table):
    # Zéros dans chaque colonne de nombres : nombre, puis part (en %)
    valeurs = table.select(pl.col(pl.Int64, pl.Float64))
    mo.vstack(
        [
            valeurs.select((pl.all() == 0).sum()),
            valeurs.select(((pl.all() == 0).mean() * 100).round(1)),
        ]
    )


@app.cell
def _(chemin_lake, pl, table):
    # Les cases vides d'âge correspondent-elles aux petits effectifs (règle du Lisez-moi) ?
    # On met chaque âge moyen à côté de l'effectif de la même ligne dans la table effectifs
    _cle = table.select(pl.col(pl.String)).columns

    # Effectifs toutes tranches d'âge confondues, une ligne par année
    _effectifs = (
        pl.read_parquet(f"{chemin_lake}/medecins_rpps_2012_2026_effectifs/*.parquet")
        .filter(pl.col("tranche_age") == "00-Ensemble")
        .drop("tranche_age")
        .unpivot(index=_cle, variable_name="annee", value_name="effectif")
        .with_columns(pl.col("annee").str.tail(4))
    )

    # Âges moyens, une ligne par année
    _ages = table.unpivot(
        index=_cle, variable_name="annee", value_name="age_moyen"
    ).with_columns(pl.col("annee").str.tail(4))

    # Âge et effectif côte à côte, une ligne par groupe et par année (sert aussi en 2.5)
    ages_effectifs = _ages.join(_effectifs, on=_cle + ["annee"])

    # Nombre de cases selon que l'âge est vide ou non, et selon l'effectif
    # pl.when(...).then(...).otherwise(...) : « si ... alors ... sinon ... »
    _cases = ages_effectifs.with_columns(
        age_vide=pl.col("age_moyen").is_null(),
        classe_effectif=pl.when(pl.col("effectif") == 0)
        .then(pl.lit("0"))
        .when(pl.col("effectif") < 10)
        .then(pl.lit("1 à 9"))
        .otherwise(pl.lit("10 et plus")),
    )
    _cases.group_by("age_vide", "classe_effectif").len().sort(
        "age_vide", "classe_effectif"
    )
    return (ages_effectifs,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Constat** : aucune valeur à 0. Beaucoup de cases vides (`null_count`) : 12612 sur 30477 en 2012 (41,4 %), 11359 en 2026 (37,3 %). Elles suivent exactement la règle du Lisez-moi : en les croisant avec la table effectifs, les 145481 cases vides avec 1 à 9 médecins sont les ND (secret statistique) et les 33640 avec 0 médecin sont les « . ». Le lake a fusionné ND et « . » en cases vides, mais la table effectifs permet de les distinguer. Conséquence : l'âge moyen n'est pas disponible pour les petits groupes (petits départements × spécialité × exercice × sexe), ce qui limitera le niveau de détail d'une carte.


    ### 2.3 Valeurs possibles de chaque colonne
    """)


@app.cell
def _(mo, pl, table):
    # Tableau avec une ligne par colonne de la table
    _lignes = []
    for _colonne in table.columns:
        _serie = table[_colonne]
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
    **Constat** : une valeur « Ensemble » dans chaque colonne de découpage (lignes de total mélangées au détail). Le territoire « 3-COM ou Etranger » est présent alors que le `Lisez-moi` annonce un champ limité à la métropole et aux DROM, comme dans `effectifs` et `lieu_diplome`. Âges de 33,1 à 71,2 ans en 2026.


    ### 2.4 Unicité
    """)


@app.cell
def _(mo, pl, table):
    # La clé : les colonnes texte, qui décrivent une ligne (les découpages)
    cle = table.select(pl.col(pl.String)).columns

    # Ligne en double : la même ligne deux fois
    # Clé en double : le même groupe deux fois, même si les chiffres diffèrent
    mo.md(f"""
    - Clé : {cle}
    - Lignes en double : **{table.is_duplicated().sum()}**
    - Clés en double : **{table.select(cle).is_duplicated().sum()}**
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Constat** : clé = les 7 colonnes de découpage ; 0 ligne en double, 0 clé en double. Chaque groupe n'apparaît qu'une fois, comme dans la table effectifs.

    ### 2.5 Cohérence
    """)


@app.cell
def _(pl, table):
    # Nombre de valeurs négatives dans chaque colonne de nombres
    table.select((pl.col(pl.Int64, pl.Float64) < 0).sum())


@app.cell
def _(ages_effectifs, mo, pl):
    # Un âge moyen ne s'additionne pas : on vérifie que l'âge d'une ligne de total
    # est égal à la moyenne des âges de son détail, pondérée par les effectifs
    # (pour un autre total, la cellule est copiée : seules les 3 premières lignes changent)
    # Sexe : Ensemble = Hommes et Femmes
    _totaux = ages_effectifs.filter(pl.col("sexe") == "0-Ensemble").drop_nulls(
        "age_moyen"
    )
    _detail = ages_effectifs.filter(pl.col("sexe") != "0-Ensemble")
    _cles = [
        "territoire",
        "region",
        "departement",
        "specialites_agregees",
        "specialites",
        "exercice",
        "annee",
    ]

    # Étape 1 : sur chaque ligne de détail, âge x effectif, et âge inconnu ou non
    # (inconnu = âge vide alors qu'il y a des médecins)
    _detail = _detail.with_columns(
        age_x_effectif=pl.col("age_moyen") * pl.col("effectif"),
        age_inconnu=pl.col("age_moyen").is_null() & (pl.col("effectif") > 0),
    )

    # Étape 2 : pour chaque groupe, on additionne
    _sommes = _detail.group_by(_cles).agg(
        somme_age_x_effectif=pl.col("age_x_effectif").sum(),
        somme_effectif=pl.col("effectif").sum(),
        nb_inconnus=pl.col("age_inconnu").sum(),
    )

    # Étape 3 : moyenne pondérée = somme des (âge x effectif) / nombre de médecins,
    # seulement pour les groupes dont tous les âges sont connus
    _moyennes = _sommes.filter(pl.col("nb_inconnus") == 0).with_columns(
        moyenne_detail=pl.col("somme_age_x_effectif") / pl.col("somme_effectif")
    )

    # Comparaison avec le total ; les âges étant arrondis à 1 chiffre,
    # un écart jusqu'à 0,1 vient de l'arrondi
    _comparaison = _totaux.join(_moyennes, on=_cles)
    _ecarts = _comparaison.filter(
        (pl.col("age_moyen") - pl.col("moyenne_detail")).abs() > 0.101
    )
    mo.md(
        f"Sexe : Ensemble = Hommes et Femmes : combinaisons comparées : {_comparaison.height} ; écarts au-delà de l'arrondi : **{_ecarts.height}**"
    )


@app.cell
def _(ages_effectifs, mo, pl):
    # Exercice : Ensemble = les 4 modes d'exercice
    _totaux = ages_effectifs.filter(pl.col("exercice") == "0-Ensemble").drop_nulls(
        "age_moyen"
    )
    _detail = ages_effectifs.filter(pl.col("exercice") != "0-Ensemble")
    _cles = [
        "territoire",
        "region",
        "departement",
        "specialites_agregees",
        "specialites",
        "sexe",
        "annee",
    ]

    # Étape 1 : sur chaque ligne de détail, âge x effectif, et âge inconnu ou non
    # (inconnu = âge vide alors qu'il y a des médecins)
    _detail = _detail.with_columns(
        age_x_effectif=pl.col("age_moyen") * pl.col("effectif"),
        age_inconnu=pl.col("age_moyen").is_null() & (pl.col("effectif") > 0),
    )

    # Étape 2 : pour chaque groupe, on additionne
    _sommes = _detail.group_by(_cles).agg(
        somme_age_x_effectif=pl.col("age_x_effectif").sum(),
        somme_effectif=pl.col("effectif").sum(),
        nb_inconnus=pl.col("age_inconnu").sum(),
    )

    # Étape 3 : moyenne pondérée = somme des (âge x effectif) / nombre de médecins,
    # seulement pour les groupes dont tous les âges sont connus
    _moyennes = _sommes.filter(pl.col("nb_inconnus") == 0).with_columns(
        moyenne_detail=pl.col("somme_age_x_effectif") / pl.col("somme_effectif")
    )

    # Comparaison avec le total ; les âges étant arrondis à 1 chiffre,
    # un écart jusqu'à 0,1 vient de l'arrondi
    _comparaison = _totaux.join(_moyennes, on=_cles)
    _ecarts = _comparaison.filter(
        (pl.col("age_moyen") - pl.col("moyenne_detail")).abs() > 0.101
    )
    mo.md(
        f"Exercice : Ensemble = les 4 modes d'exercice : combinaisons comparées : {_comparaison.height} ; écarts au-delà de l'arrondi : **{_ecarts.height}**"
    )


@app.cell
def _(ages_effectifs, mo, pl):
    # Spécialités agrégées : Ensemble = Médecine générale et Autres spécialités
    _totaux = ages_effectifs.filter(
        pl.col("specialites_agregees") == "00-Ensemble"
    ).drop_nulls("age_moyen")
    _detail = ages_effectifs.filter(pl.col("specialites_agregees") != "00-Ensemble")
    _cles = [
        "territoire",
        "region",
        "departement",
        "specialites",
        "exercice",
        "sexe",
        "annee",
    ]

    # Étape 1 : sur chaque ligne de détail, âge x effectif, et âge inconnu ou non
    # (inconnu = âge vide alors qu'il y a des médecins)
    _detail = _detail.with_columns(
        age_x_effectif=pl.col("age_moyen") * pl.col("effectif"),
        age_inconnu=pl.col("age_moyen").is_null() & (pl.col("effectif") > 0),
    )

    # Étape 2 : pour chaque groupe, on additionne
    _sommes = _detail.group_by(_cles).agg(
        somme_age_x_effectif=pl.col("age_x_effectif").sum(),
        somme_effectif=pl.col("effectif").sum(),
        nb_inconnus=pl.col("age_inconnu").sum(),
    )

    # Étape 3 : moyenne pondérée = somme des (âge x effectif) / nombre de médecins,
    # seulement pour les groupes dont tous les âges sont connus
    _moyennes = _sommes.filter(pl.col("nb_inconnus") == 0).with_columns(
        moyenne_detail=pl.col("somme_age_x_effectif") / pl.col("somme_effectif")
    )

    # Comparaison avec le total ; les âges étant arrondis à 1 chiffre,
    # un écart jusqu'à 0,1 vient de l'arrondi
    _comparaison = _totaux.join(_moyennes, on=_cles)
    _ecarts = _comparaison.filter(
        (pl.col("age_moyen") - pl.col("moyenne_detail")).abs() > 0.101
    )
    mo.md(
        f"Spécialités agrégées : Ensemble = Médecine générale et Autres spécialités : combinaisons comparées : {_comparaison.height} ; écarts au-delà de l'arrondi : **{_ecarts.height}**"
    )


@app.cell
def _(ages_effectifs, mo, pl):
    # Spécialités : total de chaque groupe = ses spécialités
    _totaux = ages_effectifs.filter(pl.col("specialites") == "00-Ensemble").drop_nulls(
        "age_moyen"
    )
    _detail = ages_effectifs.filter(pl.col("specialites") != "00-Ensemble")
    _cles = [
        "territoire",
        "region",
        "departement",
        "specialites_agregees",
        "exercice",
        "sexe",
        "annee",
    ]

    # Étape 1 : sur chaque ligne de détail, âge x effectif, et âge inconnu ou non
    # (inconnu = âge vide alors qu'il y a des médecins)
    _detail = _detail.with_columns(
        age_x_effectif=pl.col("age_moyen") * pl.col("effectif"),
        age_inconnu=pl.col("age_moyen").is_null() & (pl.col("effectif") > 0),
    )

    # Étape 2 : pour chaque groupe, on additionne
    _sommes = _detail.group_by(_cles).agg(
        somme_age_x_effectif=pl.col("age_x_effectif").sum(),
        somme_effectif=pl.col("effectif").sum(),
        nb_inconnus=pl.col("age_inconnu").sum(),
    )

    # Étape 3 : moyenne pondérée = somme des (âge x effectif) / nombre de médecins,
    # seulement pour les groupes dont tous les âges sont connus
    _moyennes = _sommes.filter(pl.col("nb_inconnus") == 0).with_columns(
        moyenne_detail=pl.col("somme_age_x_effectif") / pl.col("somme_effectif")
    )

    # Comparaison avec le total ; les âges étant arrondis à 1 chiffre,
    # un écart jusqu'à 0,1 vient de l'arrondi
    _comparaison = _totaux.join(_moyennes, on=_cles)
    _ecarts = _comparaison.filter(
        (pl.col("age_moyen") - pl.col("moyenne_detail")).abs() > 0.101
    )
    mo.md(
        f"Spécialités : total de chaque groupe = ses spécialités : combinaisons comparées : {_comparaison.height} ; écarts au-delà de l'arrondi : **{_ecarts.height}**"
    )


@app.cell
def _(ages_effectifs, mo, pl):
    # Région = ses départements
    _totaux = ages_effectifs.filter(pl.col("departement") == "000-Ensemble").drop_nulls(
        "age_moyen"
    )
    _detail = ages_effectifs.filter(pl.col("departement") != "000-Ensemble")
    _cles = [
        "territoire",
        "region",
        "specialites_agregees",
        "specialites",
        "exercice",
        "sexe",
        "annee",
    ]

    # Étape 1 : sur chaque ligne de détail, âge x effectif, et âge inconnu ou non
    # (inconnu = âge vide alors qu'il y a des médecins)
    _detail = _detail.with_columns(
        age_x_effectif=pl.col("age_moyen") * pl.col("effectif"),
        age_inconnu=pl.col("age_moyen").is_null() & (pl.col("effectif") > 0),
    )

    # Étape 2 : pour chaque groupe, on additionne
    _sommes = _detail.group_by(_cles).agg(
        somme_age_x_effectif=pl.col("age_x_effectif").sum(),
        somme_effectif=pl.col("effectif").sum(),
        nb_inconnus=pl.col("age_inconnu").sum(),
    )

    # Étape 3 : moyenne pondérée = somme des (âge x effectif) / nombre de médecins,
    # seulement pour les groupes dont tous les âges sont connus
    _moyennes = _sommes.filter(pl.col("nb_inconnus") == 0).with_columns(
        moyenne_detail=pl.col("somme_age_x_effectif") / pl.col("somme_effectif")
    )

    # Comparaison avec le total ; les âges étant arrondis à 1 chiffre,
    # un écart jusqu'à 0,1 vient de l'arrondi
    _comparaison = _totaux.join(_moyennes, on=_cles)
    _ecarts = _comparaison.filter(
        (pl.col("age_moyen") - pl.col("moyenne_detail")).abs() > 0.101
    )
    mo.md(
        f"Région = ses départements : combinaisons comparées : {_comparaison.height} ; écarts au-delà de l'arrondi : **{_ecarts.height}**"
    )


@app.cell
def _(ages_effectifs, mo, pl):
    # Territoire = ses régions
    _totaux = ages_effectifs.filter(pl.col("region") == "00-Ensemble").drop_nulls(
        "age_moyen"
    )
    _detail = ages_effectifs.filter(pl.col("region") != "00-Ensemble")
    _cles = [
        "territoire",
        "departement",
        "specialites_agregees",
        "specialites",
        "exercice",
        "sexe",
        "annee",
    ]

    # Étape 1 : sur chaque ligne de détail, âge x effectif, et âge inconnu ou non
    # (inconnu = âge vide alors qu'il y a des médecins)
    _detail = _detail.with_columns(
        age_x_effectif=pl.col("age_moyen") * pl.col("effectif"),
        age_inconnu=pl.col("age_moyen").is_null() & (pl.col("effectif") > 0),
    )

    # Étape 2 : pour chaque groupe, on additionne
    _sommes = _detail.group_by(_cles).agg(
        somme_age_x_effectif=pl.col("age_x_effectif").sum(),
        somme_effectif=pl.col("effectif").sum(),
        nb_inconnus=pl.col("age_inconnu").sum(),
    )

    # Étape 3 : moyenne pondérée = somme des (âge x effectif) / nombre de médecins,
    # seulement pour les groupes dont tous les âges sont connus
    _moyennes = _sommes.filter(pl.col("nb_inconnus") == 0).with_columns(
        moyenne_detail=pl.col("somme_age_x_effectif") / pl.col("somme_effectif")
    )

    # Comparaison avec le total ; les âges étant arrondis à 1 chiffre,
    # un écart jusqu'à 0,1 vient de l'arrondi
    _comparaison = _totaux.join(_moyennes, on=_cles)
    _ecarts = _comparaison.filter(
        (pl.col("age_moyen") - pl.col("moyenne_detail")).abs() > 0.101
    )
    mo.md(
        f"Territoire = ses régions : combinaisons comparées : {_comparaison.height} ; écarts au-delà de l'arrondi : **{_ecarts.height}**"
    )


@app.cell
def _(ages_effectifs, mo, pl):
    # France entière = métropole, DROM et COM
    _totaux = ages_effectifs.filter(
        pl.col("territoire") == "0-France entière"
    ).drop_nulls("age_moyen")
    _detail = ages_effectifs.filter(pl.col("territoire") != "0-France entière")
    _cles = [
        "region",
        "departement",
        "specialites_agregees",
        "specialites",
        "exercice",
        "sexe",
        "annee",
    ]

    # Étape 1 : sur chaque ligne de détail, âge x effectif, et âge inconnu ou non
    # (inconnu = âge vide alors qu'il y a des médecins)
    _detail = _detail.with_columns(
        age_x_effectif=pl.col("age_moyen") * pl.col("effectif"),
        age_inconnu=pl.col("age_moyen").is_null() & (pl.col("effectif") > 0),
    )

    # Étape 2 : pour chaque groupe, on additionne
    _sommes = _detail.group_by(_cles).agg(
        somme_age_x_effectif=pl.col("age_x_effectif").sum(),
        somme_effectif=pl.col("effectif").sum(),
        nb_inconnus=pl.col("age_inconnu").sum(),
    )

    # Étape 3 : moyenne pondérée = somme des (âge x effectif) / nombre de médecins,
    # seulement pour les groupes dont tous les âges sont connus
    _moyennes = _sommes.filter(pl.col("nb_inconnus") == 0).with_columns(
        moyenne_detail=pl.col("somme_age_x_effectif") / pl.col("somme_effectif")
    )

    # Comparaison avec le total ; les âges étant arrondis à 1 chiffre,
    # un écart jusqu'à 0,1 vient de l'arrondi
    _comparaison = _totaux.join(_moyennes, on=_cles)
    _ecarts = _comparaison.filter(
        (pl.col("age_moyen") - pl.col("moyenne_detail")).abs() > 0.101
    )
    mo.md(
        f"France entière = métropole, DROM et COM : combinaisons comparées : {_comparaison.height} ; écarts au-delà de l'arrondi : **{_ecarts.height}**"
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Constat** : aucune valeur négative. Un âge moyen ne s'additionne pas : on a vérifié que l'âge de chaque ligne de total est égal à la moyenne des âges de son détail, pondérée par les effectifs de la table effectifs. Sur les 15 années et les 7 colonnes de découpage (sexe, exercice, deux niveaux de spécialités, département, région, territoire) : 0 écart au-delà de 0,1 an, qui s'explique par l'arrondi des âges. Seuls les groupes dont tout le détail est connu ont pu être comparés (les cases de moins de 10 médecins sont vides). La table est cohérente avec elle-même et avec la table effectifs.

    ### 2.6 Évolution
    """)


@app.cell
def _(mo, pl, table):
    # Évolution de l'âge moyen France entière (toutes spécialités, exercices et sexes)
    _annee = "annee"  # colonne des années
    _valeur = "age_moyen"  # colonne de valeurs

    evolution = (
        table.filter(
            pl.col("territoire") == "0-France entière",
            pl.col("region") == "00-Ensemble",
            pl.col("departement") == "000-Ensemble",
            pl.col("specialites_agregees") == "00-Ensemble",
            pl.col("specialites") == "00-Ensemble",
            pl.col("exercice") == "0-Ensemble",
            pl.col("sexe") == "0-Ensemble",
        )
        # Années en colonnes -> une ligne par année
        .unpivot(on=pl.col(pl.Float64), variable_name=_annee, value_name=_valeur)
        .with_columns(pl.col(_annee).str.tail(4))
        .sort(_annee)
        .select(_annee, _valeur, variation=pl.col(_valeur).diff().round(1))
    )
    mo.ui.table(evolution, page_size=20, selection=None)
    return (evolution,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Constat** : l'âge moyen des médecins (France entière) monte légèrement de 51,1 ans en 2012 à 51,5 en 2014-2016, puis baisse régulièrement jusqu'à 49,7 en 2026 (de 0 à -0,3 an par an). Évolution lisse : pas de saut visible en 2019 ni en 2024, années atypiques dans `effectifs` et `lieu_diplome`.


    ### 2.7 Conformité
    """)


@app.cell
def _(mo, table):
    # Liste des codes d'une colonne géographique, pour vérifier leur format
    _colonne_geo = "departement"

    mo.ui.table(
        table.select(_colonne_geo).unique().sort(_colonne_geo),
        page_size=10,
        selection=None,
    )


@app.cell
def _(mo, table):
    # Liste des codes d'une colonne géographique, pour vérifier leur format
    _colonne_geo = "region"

    mo.ui.table(
        table.select(_colonne_geo).unique().sort(_colonne_geo),
        page_size=10,
        selection=None,
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Constat** : code et nom collés dans une même colonne (« 001 -Ain »), avec des irrégularités de format : « 972 - Martinique », « 999- COM ou Etranger », « 75-Nouvelle Aquitaine » avec une espace finale. Codes départements sur 3 caractères (« 001 », « 02A ») : pour une carte, il faudra extraire le code et le convertir au format INSEE (« 01 », « 2A », « 971 »).


    ## 3. Validation
    """)


@app.cell
def _(evolution):
    # Le total de la dernière année (dernière ligne de 2.6), à comparer au chiffre publié
    evolution.tail(1)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    | Indicateur | Ce notebook | Chiffre publié | Source |
    |---|---|---|---|
    | Âge moyen des médecins, France entière, 1er janvier 2026 | 49,7 | 49,7 | [DREES, communiqué du 2 juillet 2026](https://drees.solidarites-sante.gouv.fr/communique-de-presse-jeux-de-donnees/jeux-de-donnees/260702-medecins-supplementaires-en-activite-en-France-au-1er-janvier-2026) |
    | Âge moyen des médecins, France entière, 1er janvier 2012 | 51,1 | 51,1 | [DREES, communiqué du 2 juillet 2026](https://drees.solidarites-sante.gouv.fr/communique-de-presse-jeux-de-donnees/jeux-de-donnees/260702-medecins-supplementaires-en-activite-en-France-au-1er-janvier-2026) |

    Pour information : l'Ordre des médecins (Atlas 2026) donne 49,9 ans, sur un autre périmètre (médecins inscrits au tableau de l'Ordre, pas le RPPS).

    ## 4. Utilité pour la DV1
    """)


@app.cell
def _(pl, table):
    # Âge moyen 2026 par département, pour tous les médecins et pour les généralistes
    # (tous modes d'exercice et sexes confondus ; COM et étranger exclus)
    table.filter(
        ~pl.col("departement").is_in(["000-Ensemble", "999- COM ou Etranger"]),
        # Tous les médecins, ou les généralistes
        (pl.col("specialites_agregees") == "00-Ensemble")
        | (pl.col("specialites") == "01-Médecine générale"),
        pl.col("exercice") == "0-Ensemble",
        pl.col("sexe") == "0-Ensemble",
    ).pivot(on="specialites", index="departement", values="am_2026").sort("00-Ensemble")


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    | Question | Oui / En partie / Non | Pourquoi |
    |---|---|---|
    | Qui sont-ils ? (profil, titre de la DV1) | Oui | Âge moyen par territoire, spécialité, mode d'exercice et sexe, de 2012 à 2026 ; c'est l'apport principal de la table |
    | Où sont-ils ? | En partie | La table ne dit pas où sont les médecins, mais quel âge ils ont là où ils sont. L'âge moyen par département est complet en 2026, pour tous les médecins comme pour les généralistes, et va de 45,9 ans (Finistère) à 55,8 ans (Lozère). Pour repérer les départs à la retraite à venir, la part des 60 ans et plus (tranches d'âge de `effectifs`) est plus directe : une moyenne cache la répartition des âges. Plus fin (spécialité × département, sexe, exercice), des cases sont vides (2.2) |
    | Comment travaillent-ils ? | Non | Pas de durée de travail ; l'âge par mode d'exercice dit qui exerce en libéral ou à l'hôpital, pas comment ils travaillent, et le mode d'exercice est déjà dans `effectifs` |
    | D'où viennent-ils ? | Non | Pas de lieu de diplôme ni de nationalité |

    ## 5. Conclusion

    - **Verdict** : table fiable (2.2, 2.5 ; 49,7 ans en 2026 comme la DREES, 3). Elle apporte l'âge moyen exact par territoire, spécialité, exercice et sexe, que `effectifs` ne donne qu'en tranches.
    - **Pièges** : un âge moyen ne s'additionne pas, il faut pondérer par les effectifs (2.5) ; pas d'âge pour les groupes de moins de 10 médecins, 37 à 41 % des cases selon l'année (2.2) ; dans le lake, ND (secret) et « . » (aucun médecin) sont devenus des cases vides identiques (2.2) ; territoire « COM ou Etranger » présent alors que le Lisez-moi annonce la métropole et les DROM (2.3) ; chaque médecin est compté à son activité la plus récente, un médecin qui exerce dans deux départements n'apparaît que dans un seul (Lisez-moi).
    - **Nettoyages** : séparer code et libellé ; codes département sur 3 caractères à ramener au code INSEE ; corriger les espaces (« 972 - Martinique », « 999- COM ou Etranger », « 75-Nouvelle Aquitaine ») ; écarter « COM ou Etranger » (hors du périmètre de la DV1) ; passer les années en lignes ; si besoin, distinguer secret et absence de médecin avec `effectifs`.
    - **Questions ouvertes** : en 2024, plus de groupes que les autres années ont un âge moyen qui varie de plus de 3 ans (à regarder avec les anomalies 2019 et 2024).
    - **Pistes** : carte de l'âge moyen des médecins, ou des généralistes, par département ; évolution du rajeunissement depuis 2016 (2.6) ; pour la synthèse, choisir entre l'âge moyen (cette table) et la part des 60 ans et plus (`effectifs`).
    """)


if __name__ == "__main__":
    app.run()
