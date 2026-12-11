import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium")


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # [DV1] Exploration de la table nombre_d_activites (Issue #121)

    ## 1. Présentation

    - **Source** : `Médecins RPPS 2012-2026.xlsx`, DREES, « La démographie des professionnels de santé depuis 2012 », publié le 2 juillet 2026, Licence Ouverte v2.0
    - **Lien** : https://data.drees.solidarites-sante.gouv.fr/explore/dataset/la-demographie-des-professionnels-de-sante-depuis-2012/information/
    - **Table** : `medecins_rpps_2012_2026_nombre_d_activites` (onglet « Nombre d'activités »)
    - **Champ** : activités en cours au 1er janvier, exercées en France métropolitaine ou dans les DROM (Lisez-moi DREES). Une activité est une structure d'exercice (cabinet, hôpital...) ; un médecin peut en avoir plusieurs (1,6 en moyenne en 2026), sans activité principale, et seules ses 5 activités en cours les plus récentes sont gardées. On compte donc des activités, pas des médecins.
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
    dossier_table = "medecins_rpps_2012_2026_nombre_d_activites"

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
    **Constat** : 49094 lignes × 22 colonnes. 7 colonnes de découpage en texte (`territoire`, `region`, `departement`, `mode_exercice`, `secteur_activite`, `specialites`, `specialites_agregees`) et 15 colonnes de valeurs en entiers (`activit_s_2012` à `activit_s_2026`), une par année. Pas de sexe ni d'âge, contrairement à `effectifs`.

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
def _(pl, table):
    # Petites valeurs (1 à 9) dans chaque colonne de nombres : si la DREES masquait
    # les petits nombres (secret statistique), il n'y en aurait aucune
    table.select(pl.col(pl.Int64, pl.Float64).is_between(1, 9).sum())


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Constat** : aucune case vide (`null_count` à 0 dans toutes les colonnes). Zéros : 9390 lignes (19,1 %) en 2012, 4862 (9,9 %) en 2026, en baisse chaque année. Les petites valeurs (1 à 9) sont présentes chaque année : pas de secret statistique, un 0 veut dire « aucune activité comptée cette année-là ».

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
    **Constat** : chaque colonne de découpage a une valeur de total : « Ensemble », sauf `territoire` (« 0-France entière »). Nombre de valeurs : `territoire` 3, `region` 19, `departement` 102 (101 départements + Ensemble), `mode_exercice` 3, `secteur_activite` 11, `specialites` 15, `specialites_agregees` 3. Le maximum de chaque année est la ligne France entière tout « Ensemble » : 268335 activités en 2012, 385556 en 2026.

    ### 2.4 Unicité
    """)


@app.cell
def _(mo, pl, table):
    # La clé : les colonnes texte, qui décrivent une ligne (les découpages)
    cle = table.select(pl.col(pl.String)).columns

    # Une ligne en double = deux lignes identiques ; une clé en double = deux lignes
    # qui décrivent la même chose (mêmes valeurs dans toutes les colonnes de la clé)
    mo.md(f"""
    - Clé : {cle}
    - Lignes en double : **{table.is_duplicated().sum()}**
    - Clés en double : **{table.select(cle).is_duplicated().sum()}**
    """)
    return (cle,)


@app.cell
def _(cle, mo, table):
    # Chaque colonne de la clé est-elle nécessaire ? On la retire et on compte
    # les clés en double (on attend plus de 0 pour chaque colonne)
    _resultats = []
    for _colonne in cle:
        # La clé sans cette colonne
        _cle_reduite = cle.copy()
        _cle_reduite.remove(_colonne)
        _doublons = table.select(_cle_reduite).is_duplicated().sum()
        _resultats.append({"colonne retirée": _colonne, "clés en double": _doublons})
    mo.ui.table(_resultats, selection=None)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Constat** : 0 ligne en double, 0 clé en double : une ligne = une combinaison unique des 7 colonnes de découpage. Aucune colonne n'est en trop : en retirer une crée des doublons, y compris `territoire`, `region` et `specialites_agregees`, nécessaires pour distinguer les lignes de total.

    ### 2.5 Cohérence
    """)


@app.cell
def _(pl, table):
    # Nombre de valeurs négatives dans chaque colonne de nombres
    table.select((pl.col(pl.Int64, pl.Float64) < 0).sum())


@app.cell
def _(cle, table):
    # Les années sont en colonnes : on les passe en lignes (une ligne par année)
    # pour contrôler les totaux sur les 15 années d'un coup
    table_longue = table.unpivot(
        index=cle,
        variable_name="annee",
        value_name="activites",
    )
    return (table_longue,)


@app.cell
def _(mo, pl, table_longue):
    # Vérifier qu'une ligne de total est égale à la somme de son détail :
    # lignes de total, lignes de détail, colonnes qui relient un total à son détail
    # Mode d'exercice : Ensemble = Libéral + Salarié
    _totaux = table_longue.filter(pl.col("mode_exercice") == "0-Ensemble")
    _detail = table_longue.filter(pl.col("mode_exercice") != "0-Ensemble")
    _cles = [
        "territoire",
        "region",
        "departement",
        "secteur_activite",
        "specialites",
        "specialites_agregees",
        "annee",
    ]
    _valeur = "activites"

    # Somme du détail, puis comparaison avec la ligne de total
    _sommes = _detail.group_by(_cles).agg(pl.col(_valeur).sum().alias("somme_detail"))
    _comparaison = _totaux.join(_sommes, on=_cles)
    _ecarts = _comparaison.filter(pl.col(_valeur) != pl.col("somme_detail"))
    # Si les 3 nombres affichés sont égaux, chaque total a un détail
    # et chaque groupe de détail a un total
    mo.md(
        f"Mode d'exercice : Ensemble = Libéral + Salarié : lignes de total {_totaux.height} ; groupes de détail : {_sommes.height} ; combinaisons comparées : {_comparaison.height} ; écarts : **{_ecarts.height}**"
    )


@app.cell
def _(mo, pl, table_longue):
    # Vérifier qu'une ligne de total est égale à la somme de son détail :
    # lignes de total, lignes de détail, colonnes qui relient un total à son détail
    # Secteur d'activité : Ensemble = somme des 10 secteurs
    _totaux = table_longue.filter(pl.col("secteur_activite") == "00-Ensemble")
    _detail = table_longue.filter(pl.col("secteur_activite") != "00-Ensemble")
    _cles = [
        "territoire",
        "region",
        "departement",
        "mode_exercice",
        "specialites",
        "specialites_agregees",
        "annee",
    ]
    _valeur = "activites"

    # Somme du détail, puis comparaison avec la ligne de total
    _sommes = _detail.group_by(_cles).agg(pl.col(_valeur).sum().alias("somme_detail"))
    _comparaison = _totaux.join(_sommes, on=_cles)
    _ecarts = _comparaison.filter(pl.col(_valeur) != pl.col("somme_detail"))
    # Si les 3 nombres affichés sont égaux, chaque total a un détail
    # et chaque groupe de détail a un total
    mo.md(
        f"Secteur d'activité : Ensemble = somme des 10 secteurs : lignes de total {_totaux.height} ; groupes de détail : {_sommes.height} ; combinaisons comparées : {_comparaison.height} ; écarts : **{_ecarts.height}**"
    )


@app.cell
def _(mo, pl, table_longue):
    # Vérifier qu'une ligne de total est égale à la somme de son détail :
    # lignes de total, lignes de détail, colonnes qui relient un total à son détail
    # Spécialités agrégées : Ensemble = Médecine générale + Autres spécialités
    _totaux = table_longue.filter(
        (pl.col("specialites") == "00-Ensemble")
        & (pl.col("specialites_agregees") == "00-Ensemble")
    )
    _detail = table_longue.filter(
        (pl.col("specialites") == "00-Ensemble")
        & (pl.col("specialites_agregees") != "00-Ensemble")
    )
    _cles = [
        "territoire",
        "region",
        "departement",
        "mode_exercice",
        "secteur_activite",
        "annee",
    ]
    _valeur = "activites"

    # Somme du détail, puis comparaison avec la ligne de total
    _sommes = _detail.group_by(_cles).agg(pl.col(_valeur).sum().alias("somme_detail"))
    _comparaison = _totaux.join(_sommes, on=_cles)
    _ecarts = _comparaison.filter(pl.col(_valeur) != pl.col("somme_detail"))
    # Si les 3 nombres affichés sont égaux, chaque total a un détail
    # et chaque groupe de détail a un total
    mo.md(
        f"Spécialités agrégées : Ensemble = Médecine générale + Autres spécialités : lignes de total {_totaux.height} ; groupes de détail : {_sommes.height} ; combinaisons comparées : {_comparaison.height} ; écarts : **{_ecarts.height}**"
    )


@app.cell
def _(mo, pl, table_longue):
    # Vérifier qu'une ligne de total est égale à la somme de son détail :
    # lignes de total, lignes de détail, colonnes qui relient un total à son détail
    # Spécialités : total de chaque groupe agrégé = somme de ses spécialités
    _totaux = table_longue.filter(
        (pl.col("specialites") == "00-Ensemble")
        & (pl.col("specialites_agregees") != "00-Ensemble")
    )
    _detail = table_longue.filter(pl.col("specialites") != "00-Ensemble")
    _cles = [
        "territoire",
        "region",
        "departement",
        "mode_exercice",
        "secteur_activite",
        "specialites_agregees",
        "annee",
    ]
    _valeur = "activites"

    # Somme du détail, puis comparaison avec la ligne de total
    _sommes = _detail.group_by(_cles).agg(pl.col(_valeur).sum().alias("somme_detail"))
    _comparaison = _totaux.join(_sommes, on=_cles)
    _ecarts = _comparaison.filter(pl.col(_valeur) != pl.col("somme_detail"))
    # Si les 3 nombres affichés sont égaux, chaque total a un détail
    # et chaque groupe de détail a un total
    mo.md(
        f"Spécialités : total de chaque groupe agrégé = somme de ses spécialités : lignes de total {_totaux.height} ; groupes de détail : {_sommes.height} ; combinaisons comparées : {_comparaison.height} ; écarts : **{_ecarts.height}**"
    )


@app.cell
def _(mo, pl, table_longue):
    # Vérifier qu'une ligne de total est égale à la somme de son détail :
    # lignes de total, lignes de détail, colonnes qui relient un total à son détail
    # Région = somme de ses départements
    _totaux = table_longue.filter(
        (pl.col("departement") == "000-Ensemble") & (pl.col("region") != "00-Ensemble")
    )
    _detail = table_longue.filter(pl.col("departement") != "000-Ensemble")
    _cles = [
        "territoire",
        "region",
        "mode_exercice",
        "secteur_activite",
        "specialites",
        "specialites_agregees",
        "annee",
    ]
    _valeur = "activites"

    # Somme du détail, puis comparaison avec la ligne de total
    _sommes = _detail.group_by(_cles).agg(pl.col(_valeur).sum().alias("somme_detail"))
    _comparaison = _totaux.join(_sommes, on=_cles)
    _ecarts = _comparaison.filter(pl.col(_valeur) != pl.col("somme_detail"))
    # Si les 3 nombres affichés sont égaux, chaque total a un détail
    # et chaque groupe de détail a un total
    mo.md(
        f"Région = somme de ses départements : lignes de total {_totaux.height} ; groupes de détail : {_sommes.height} ; combinaisons comparées : {_comparaison.height} ; écarts : **{_ecarts.height}**"
    )


@app.cell
def _(mo, pl, table_longue):
    # Vérifier qu'une ligne de total est égale à la somme de son détail :
    # lignes de total, lignes de détail, colonnes qui relient un total à son détail
    # Territoire (métropole, DROM) = somme de ses régions
    _totaux = table_longue.filter(
        (pl.col("region") == "00-Ensemble")
        & (pl.col("territoire") != "0-France entière")
    )
    _detail = table_longue.filter(
        (pl.col("region") != "00-Ensemble") & (pl.col("departement") == "000-Ensemble")
    )
    _cles = [
        "territoire",
        "mode_exercice",
        "secteur_activite",
        "specialites",
        "specialites_agregees",
        "annee",
    ]
    _valeur = "activites"

    # Somme du détail, puis comparaison avec la ligne de total
    _sommes = _detail.group_by(_cles).agg(pl.col(_valeur).sum().alias("somme_detail"))
    _comparaison = _totaux.join(_sommes, on=_cles)
    _ecarts = _comparaison.filter(pl.col(_valeur) != pl.col("somme_detail"))
    # Si les 3 nombres affichés sont égaux, chaque total a un détail
    # et chaque groupe de détail a un total
    mo.md(
        f"Territoire (métropole, DROM) = somme de ses régions : lignes de total {_totaux.height} ; groupes de détail : {_sommes.height} ; combinaisons comparées : {_comparaison.height} ; écarts : **{_ecarts.height}**"
    )


@app.cell
def _(mo, pl, table_longue):
    # Vérifier qu'une ligne de total est égale à la somme de son détail :
    # lignes de total, lignes de détail, colonnes qui relient un total à son détail
    # France entière = métropole + DROM
    _totaux = table_longue.filter(pl.col("territoire") == "0-France entière")
    _detail = table_longue.filter(
        (pl.col("territoire") != "0-France entière")
        & (pl.col("region") == "00-Ensemble")
    )
    _cles = [
        "mode_exercice",
        "secteur_activite",
        "specialites",
        "specialites_agregees",
        "annee",
    ]
    _valeur = "activites"

    # Somme du détail, puis comparaison avec la ligne de total
    _sommes = _detail.group_by(_cles).agg(pl.col(_valeur).sum().alias("somme_detail"))
    _comparaison = _totaux.join(_sommes, on=_cles)
    _ecarts = _comparaison.filter(pl.col(_valeur) != pl.col("somme_detail"))
    # Si les 3 nombres affichés sont égaux, chaque total a un détail
    # et chaque groupe de détail a un total
    mo.md(
        f"France entière = métropole + DROM : lignes de total {_totaux.height} ; groupes de détail : {_sommes.height} ; combinaisons comparées : {_comparaison.height} ; écarts : **{_ecarts.height}**"
    )


@app.cell
def _(pl, table):
    # Propre à cette table : le croisement mode d'exercice × secteur est-il plausible ?
    # (France entière, toutes spécialités, 2026 ; par exemple, la prévention devrait être salariée)
    table.filter(
        pl.col("territoire") == "0-France entière",
        pl.col("specialites") == "00-Ensemble",
        pl.col("specialites_agregees") == "00-Ensemble",
        pl.col("mode_exercice") != "0-Ensemble",
        pl.col("secteur_activite") != "00-Ensemble",
    ).pivot(on="mode_exercice", index="secteur_activite", values="activit_s_2026").sort(
        "secteur_activite"
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Constat** : aucune valeur négative. Les 7 niveaux de total sont égaux à la somme de leur détail sur les 15 années : 0 écart, aucun total sans détail, aucun détail sans total. Une combinaison absente de la table vaut donc 0, sauf si la DREES avait retiré des lignes puis recalculé ses totaux (le Lisez-moi n'en dit rien). Chaque activité est comptée dans un seul secteur. Croisement mode × secteur en 2026 plausible (hôpital public surtout salarié, cabinets surtout libéraux, prévention 100 % salariée), sauf 9918 activités de remplaçants salariées et seulement 273 activités libérales en centre ou maison de santé.

    ### 2.6 Évolution
    """)


@app.cell
def _(mo, pl, table_longue):
    # Évolution du total d'une année à l'autre : la ligne France entière tout « Ensemble »
    _annee = "annee"
    _valeur = "activites"

    evolution = (
        table_longue.filter(
            pl.col("territoire") == "0-France entière",
            pl.col("region") == "00-Ensemble",
            pl.col("departement") == "000-Ensemble",
            pl.col("mode_exercice") == "0-Ensemble",
            pl.col("secteur_activite") == "00-Ensemble",
            pl.col("specialites") == "00-Ensemble",
            pl.col("specialites_agregees") == "00-Ensemble",
        )
        .sort(_annee)
        .select(
            _annee,
            _valeur,
            variation=pl.col(_valeur).diff(),
            variation_pct=(pl.col(_valeur).pct_change() * 100).round(1),
        )
    )
    mo.ui.table(evolution, page_size=20, selection=None)
    return (evolution,)


@app.cell
def _(mo, pl, table_longue):
    # Propre à cette table : variation d'une année à l'autre par secteur d'activité
    # et par mode d'exercice (France entière, toutes spécialités), pour voir d'où viennent les sauts
    _france = table_longue.filter(
        pl.col("territoire") == "0-France entière",
        pl.col("specialites") == "00-Ensemble",
        pl.col("specialites_agregees") == "00-Ensemble",
    )
    # Une ligne par année, une colonne par secteur (ou par mode d'exercice)
    _par_secteur = (
        _france.filter(pl.col("mode_exercice") == "0-Ensemble")
        .pivot(on="secteur_activite", index="annee", values="activites")
        .sort("annee")
    )
    _par_mode = (
        _france.filter(pl.col("secteur_activite") == "00-Ensemble")
        .pivot(on="mode_exercice", index="annee", values="activites")
        .sort("annee")
    )
    # diff() : différence avec la ligne du dessus, donc avec l'année précédente
    # (pl.exclude("annee") : toutes les colonnes sauf l'année)
    mo.vstack(
        [
            _par_secteur.with_columns(pl.exclude("annee").diff()),
            _par_mode.with_columns(pl.exclude("annee").diff()),
        ]
    )


@app.cell
def _(chemin_lake, mo, pl, table):
    # Propre à cette table : nombre d'activités par médecin chaque année
    # (activités de cette table / médecins de la table effectifs, France entière, tout « Ensemble »)
    effectifs = pl.read_parquet(
        f"{chemin_lake}/medecins_rpps_2012_2026_effectifs/*.parquet"
    )
    # Pour chaque table : la ligne de total, années passées en lignes,
    # puis l'année (str.tail(4) : les 4 derniers caractères du nom de colonne)
    # pour relier les deux tables
    _medecins = (
        effectifs.filter(
            pl.col("territoire") == "0-France entière",
            pl.col("region") == "00-Ensemble",
            pl.col("departement") == "000-Ensemble",
            pl.col("specialites_agregees") == "00-Ensemble",
            pl.col("specialites") == "00-Ensemble",
            pl.col("exercice") == "0-Ensemble",
            pl.col("tranche_age") == "00-Ensemble",
            pl.col("sexe") == "0-Ensemble",
        )
        .select(pl.col(pl.Int64))
        .unpivot(value_name="medecins")
        .with_columns(annee=pl.col("variable").str.tail(4))
        .select("annee", "medecins")
    )
    _activites = (
        table.filter(
            pl.col("territoire") == "0-France entière",
            pl.col("region") == "00-Ensemble",
            pl.col("departement") == "000-Ensemble",
            pl.col("mode_exercice") == "0-Ensemble",
            pl.col("secteur_activite") == "00-Ensemble",
            pl.col("specialites") == "00-Ensemble",
            pl.col("specialites_agregees") == "00-Ensemble",
        )
        .select(pl.col(pl.Int64))
        .unpivot(value_name="activites")
        .with_columns(annee=pl.col("variable").str.tail(4))
        .select("annee", "activites")
    )
    _ratio = _activites.join(_medecins, on="annee").sort("annee")
    mo.ui.table(
        _ratio.with_columns(
            activites_par_medecin=(pl.col("activites") / pl.col("medecins")).round(2),
            variation_medecins=pl.col("medecins").diff(),
        ),
        page_size=20,
        selection=None,
    )
    return (effectifs,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Constat** :

    - **Total France** : 268335 activités en 2012, 385556 en 2026 ; +1,5 % à +3,8 % par an, sauf **+4,7 % en 2024** et **+5,1 % en 2026**.
    - **Où sont les sauts** : plus fortes hausses de la série pour le libéral, le salarié, les cabinets de groupe et les remplaçants ; hôpital public +4011 en 2024, « Autre secteur » +3831 en 2026.
    - **Activités par médecin** (avec `effectifs`) : de 1,24 en 2012 à 1,59 en 2026. Les sauts mélangent plus de médecins et plus d'activités par médecin.
    - **Tendances** : cabinet individuel en baisse de 2013 à 2025, prévention en baisse de 2018 à 2025, cabinets de groupe en hausse chaque année.
    - **Non expliqué** : le saut de 2024 coïncide avec l'extraction faite au 30 septembre (Lisez-moi) ; celui de 2026 n'a pas d'explication.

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


@app.cell
def _(cle, mo, pl, table):
    # Propre à cette table : libellés au format irrégulier, dans toutes les colonnes texte
    # (espace au début ou à la fin, ou tiret entouré d'espaces « - »)
    # unpivot met tous les libellés dans une seule colonne, avec le nom de leur colonne
    _libelles = table.select(cle).unpivot(variable_name="colonne", value_name="libelle")
    mo.ui.table(
        _libelles.unique().filter(
            (pl.col("libelle") != pl.col("libelle").str.strip_chars())
            | pl.col("libelle").str.contains(" - ", literal=True)
        ),
        selection=None,
    )


@app.cell
def _(effectifs, mo, table):
    # Propre à cette table : mêmes libellés de région et de département que la table effectifs ?
    # set() : les libellés sans doublon ; a - b : ce qui est dans a et pas dans b
    # sorted() : le résultat sous forme de liste triée ([] si rien)
    _regions_ici = set(table["region"])
    _regions_effectifs = set(effectifs["region"])
    _deps_ici = set(table["departement"])
    _deps_effectifs = set(effectifs["departement"])
    mo.md(f"""
    - Régions seulement dans cette table : {sorted(_regions_ici - _regions_effectifs)}
    - Régions seulement dans effectifs : {sorted(_regions_effectifs - _regions_ici)}
    - Départements seulement dans cette table : {sorted(_deps_ici - _deps_effectifs)}
    - Départements seulement dans effectifs : {sorted(_deps_effectifs - _deps_ici)}
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Constat** :

    - Code et nom dans la même colonne (« 001 -Ain », « 11-Ile de France »). Codes départements sur 3 caractères : pour une carte, les convertir au format INSEE (« 001 » -> « 01 », « 02A » -> « 2A », « 971 » inchangé).
    - Format irrégulier : « 75-Nouvelle Aquitaine » (espace finale) et « 972 - Martinique » (espace avant le nom).
    - Apostrophes manquantes : « 021 -Côte-d Or », « 022 -Côtes-d Armor », « 095 -Val-d Oise », « 93-Provence Alpes-Côte d Azur ». Accents manquants : « 04-La Reunion » (mais « 974 -La Réunion »), « 11-Ile de France ».
    - Mêmes libellés de région et de département que `effectifs`, sauf « COM ou étranger », absent ici : cohérent avec le champ (métropole et DROM).
    - Écart avec le Lisez-moi : la table a « 2-Salarié », le Lisez-moi annonce « 3-Salarié hospitalier (exclusivement) ». Comme Libéral + Salarié = Ensemble (2.5), « 2-Salarié » regroupe tous les salariés.

    ## 3. Validation
    """)


@app.cell
def _(evolution):
    # Le total de la dernière année (dernière ligne de 2.6), à comparer au chiffre publié
    evolution.tail(1)


@app.cell
def _(pl, table):
    # Propre à cette table : activités du secteur « 10-Remplaçants » en 2024, France entière,
    # à comparer au chiffre donné dans le Lisez-moi
    table.filter(
        pl.col("territoire") == "0-France entière",
        pl.col("mode_exercice") == "0-Ensemble",
        pl.col("secteur_activite") == "10-Remplaçants, activité non renseignée",
        pl.col("specialites") == "00-Ensemble",
        pl.col("specialites_agregees") == "00-Ensemble",
    ).select("secteur_activite", "activit_s_2024")


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    | Indicateur | Ce notebook | Chiffre publié | Source |
    |---|---|---|---|
    | Activités par médecin, France entière, 2026 | 1,59 (2.6) | 1,6 | [Lisez-moi de l'Excel DREES](https://data.drees.solidarites-sante.gouv.fr/explore/dataset/la-demographie-des-professionnels-de-sante-depuis-2012/information/) |
    | Activités du secteur « 10-Remplaçants », France entière, 2024 | 31722 | 31722 (dont 73 non renseignées) | [Lisez-moi de l'Excel DREES](https://data.drees.solidarites-sante.gouv.fr/explore/dataset/la-demographie-des-professionnels-de-sante-depuis-2012/information/) |

    Le Lisez-moi ne donne pas le nombre total d'activités ; il n'a pas été cherché dans d'autres publications.

    ## 4. Utilité pour la DV1
    """)


@app.cell
def _(mo, pl, table):
    # Répartition des activités par secteur en 2012 et en 2026 (en %), France entière,
    # tous modes d'exercice : d'abord tous les médecins, puis les généralistes
    _secteurs = table.filter(
        pl.col("territoire") == "0-France entière",
        pl.col("mode_exercice") == "0-Ensemble",
        pl.col("secteur_activite") != "00-Ensemble",
    )
    _tous = _secteurs.filter(pl.col("specialites_agregees") == "00-Ensemble")
    _generalistes = _secteurs.filter(pl.col("specialites") == "01-Médecine générale")

    # Part = activités du secteur / total des activités * 100
    _parts = [
        pl.col("secteur_activite"),
        (pl.col("activit_s_2012") / pl.col("activit_s_2012").sum() * 100)
        .round(1)
        .alias("part_2012"),
        (pl.col("activit_s_2026") / pl.col("activit_s_2026").sum() * 100)
        .round(1)
        .alias("part_2026"),
    ]
    mo.vstack(
        [
            mo.md("**Tous les médecins**"),
            _tous.select(_parts).sort("secteur_activite"),
            mo.md("**Généralistes**"),
            _generalistes.select(_parts).sort("secteur_activite"),
        ]
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    | Question | Oui / En partie / Non | Pourquoi |
    |---|---|---|
    | Qui sont-ils ? (profil, titre de la DV1) | Non | Pas de sexe ni d'âge ; les spécialités sont déjà dans `effectifs` |
    | Où sont-ils ? | En partie | Lieu de chaque activité, par département et région : un médecin qui exerce dans deux départements compte dans les deux, alors que `effectifs` ne le place qu'au lieu de son activité la plus récente (Lisez-moi). Mais on compte des activités, pas des médecins : la table ne dit pas combien de médecins exercent dans un département |
    | Comment travaillent-ils ? | Oui | Pour le secteur : seule table de l'Excel qui dit où les médecins exercent (hôpital public, cabinet individuel ou de groupe, centre de santé, remplaçants...), activité par activité, avec le cumul d'activités (1,24 par médecin en 2012, 1,59 en 2026, 2.6). Pour le mode d'exercice, `effectifs` est meilleure : elle compte des médecins et distingue les mixtes. De 2012 à 2026 : cabinet individuel de 20,8 % à 12,0 % des activités (généralistes : de 28,5 % à 17,7 %), remplaçants de 3,8 % à 9,4 % (généralistes : de 6,0 % à 14,0 %), centres et maisons de santé de 2,6 % à 4,1 %. Limites : pas de temps de travail, pas d'activité principale, 5 activités au plus par médecin |
    | D'où viennent-ils ? | Non | Pas de lieu de diplôme ni de nationalité |

    ## 5. Conclusion

    - **Verdict** : table fiable (2.2, 2.4, 2.5 ; 1,59 activité par médecin en 2026 comme le Lisez-moi, 3). Seule table de l'Excel sur les secteurs d'exercice : utile pour « comment travaillent-ils ? », en parts d'activités, pas en nombre de médecins.
    - **Pièges** : on compte des activités, pas des médecins : ne pas additionner ni comparer avec `effectifs` (sauf pour les activités par médecin, 2.6), et une part d'activités n'est pas une part de médecins (un médecin à l'hôpital et en cabinet compte dans les deux secteurs) ; 5 activités au plus par médecin (Lisez-moi) ; l'évolution mélange plus de médecins et plus d'activités par médecin, avec deux sauts en 2024 et 2026 (2.6) ; le secteur « 10 » regroupe remplaçants et activités non renseignées (73 sur 31722 en 2024, 3) ; « 2-Salarié » regroupe tous les salariés (2.7) ; les totaux sont dans la table : filtrer avant de sommer (2.3).
    - **Nettoyages** : séparer code et libellé ; codes département sur 3 caractères à ramener au code INSEE ; corriger les libellés (espaces, apostrophes, accents, 2.7) ; renommer les colonnes `activit_s_` ; passer les années en lignes.
    - **Questions ouvertes** : saut de 2026 (+5,1 %), non expliqué (2.6) ; le secteur est-il celui de chaque activité ou de l'activité la plus récente ? Le Lisez-moi dit les deux, les sommes de la 2.5 vont dans le sens de chaque activité ; la hausse des activités par médecin (2.6) et celle des remplaçants (de 3,8 % à 9,4 % des activités, 4) sont-elles réelles, ou dues à un meilleur enregistrement ? 9918 activités de remplaçants salariées (2.5), alors qu'un remplaçant est en principe libéral ; seulement 273 activités libérales en centre ou maison de santé (2.5) : les maisons de santé sont-elles comptées en cabinet de groupe ? Pas de creux en 2019 ici (+1,5 %, 2.6), contrairement à `effectifs` (+18 médecins, 2.6).
    - **Pistes** : répartition des activités par secteur, par département (part du cabinet individuel, des centres de santé, des remplaçants) ; baisse du cabinet individuel et hausse du cabinet de groupe depuis 2012 (2.6) ; activités par médecin par département avec `effectifs`, en sachant que les deux tables ne placent pas les médecins de la même façon.
    """)


if __name__ == "__main__":
    app.run()
