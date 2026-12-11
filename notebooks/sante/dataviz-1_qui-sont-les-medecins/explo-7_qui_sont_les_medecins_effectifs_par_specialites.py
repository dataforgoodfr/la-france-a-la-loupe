import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium")


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # [DV1] Exploration de la table effectifs_par_specialites (Issue #121)

    ## 1. Présentation

    - **Source** : `Médecins RPPS 2012-2026.xlsx`, DREES, « La démographie des professionnels de santé depuis 2012 », publié le 2 juillet 2026, Licence Ouverte v2.0
    - **Lien** : https://data.drees.solidarites-sante.gouv.fr/explore/dataset/la-demographie-des-professionnels-de-sante-depuis-2012/information/
    - **Table** : `medecins_rpps_2012_2026_effectifs_par_specialites` (onglet « Effectifs par spécialités »)
    - **Champ** : médecins inscrits à l'Ordre, actifs au 1er janvier, exerçant en France métropolitaine ou dans les DROM (Lisez-moi DREES). France entière seulement, sans territoire. Spécialités sur 3 niveaux emboîtés : 2 groupes agrégés, 14 spécialités, et le détail des qualifications (codes « SM »).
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
    dossier_table = "medecins_rpps_2012_2026_effectifs_par_specialites"

    # Chemin vers le lake, à partir du dossier du notebook
    chemin_lake = mo.notebook_dir() / "../../../data/dev/lake/sante"

    # Lecture de tous les fichiers parquet du dossier dans un seul tableau
    table = pl.read_parquet(f"{chemin_lake}/{dossier_table}/*.parquet")
    return (table,)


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
    **Constat** : 108 lignes × 18 colonnes. 3 colonnes de découpage en texte, emboîtées (`specialites_agregees` > `specialites` > `specialites_detaillees`), et 15 colonnes de valeurs en entiers (`effectif_2012` à `effectif_2026`). Pas de colonne géographique : France entière seulement.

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


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Constat** : aucune case vide (`null_count` à 0 dans toutes les colonnes). Zéros : 37 lignes (34,3 %) en 2012, 1 (0,9 %) de 2024 à 2026. Ce ne sont pas des données manquantes : ce sont des qualifications qui n'existaient pas encore (2.6).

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
    **Constat** : chaque colonne de découpage a une valeur de total, écrite différemment : « 0-Ensemble » (`specialites_agregees`), « 00-Ensemble » (`specialites`), « Ensemble » (`specialites_detaillees`). Nombre de valeurs : `specialites_agregees` 3 (2 groupes + Ensemble), `specialites` 15 (14 spécialités + Ensemble), `specialites_detaillees` 92 (dont Ensemble et « non renseigné »).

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


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Constat** : 0 ligne en double, 0 clé en double : une ligne = une combinaison unique des 3 colonnes de découpage.

    ### 2.5 Cohérence
    """)


@app.cell
def _(pl, table):
    # Nombre de valeurs négatives dans chaque colonne de nombres
    table.select((pl.col(pl.Int64, pl.Float64) < 0).sum())


@app.cell
def _(pl, table):
    # Les années sont en colonnes : on les passe en lignes (une ligne par année)
    # pour contrôler les totaux sur les 15 années d'un coup
    table_longue = table.unpivot(
        index=table.select(pl.col(pl.String)).columns,
        variable_name="annee",
        value_name="effectif",
    ).with_columns(pl.col("annee").str.tail(4))
    return (table_longue,)


@app.cell
def _(mo, pl, table_longue):
    # Vérifier qu'une ligne de total est égale à la somme de son détail :
    # lignes de total, lignes de détail, colonnes qui relient un total à son détail
    # Qualifications détaillées -> spécialité
    _totaux = table_longue.filter(
        (pl.col("specialites_detaillees") == "Ensemble")
        & (pl.col("specialites") != "00-Ensemble")
    )
    _detail = table_longue.filter(pl.col("specialites_detaillees") != "Ensemble")
    _cles = ["specialites", "annee"]
    _valeur = "effectif"

    # Somme du détail, puis comparaison avec la ligne de total
    _sommes = _detail.group_by(_cles).agg(pl.col(_valeur).sum().alias("somme_detail"))
    _comparaison = _totaux.join(_sommes, on=_cles)
    _ecarts = _comparaison.filter(pl.col(_valeur) != pl.col("somme_detail"))
    # Si les 3 nombres affichés sont égaux, chaque total a un détail
    # et chaque groupe de détail a un total
    mo.md(
        f"Qualifications détaillées -> spécialité : lignes de total {_totaux.height} ; groupes de détail : {_sommes.height} ; combinaisons comparées : {_comparaison.height} ; écarts : **{_ecarts.height}**"
    )


@app.cell
def _(mo, pl, table_longue):
    # Vérifier qu'une ligne de total est égale à la somme de son détail :
    # lignes de total, lignes de détail, colonnes qui relient un total à son détail
    # Spécialités -> groupe agrégé
    _totaux = table_longue.filter(
        (pl.col("specialites") == "00-Ensemble")
        & (pl.col("specialites_agregees") != "0-Ensemble")
    )
    _detail = table_longue.filter(
        (pl.col("specialites") != "00-Ensemble")
        & (pl.col("specialites_detaillees") == "Ensemble")
    )
    _cles = ["specialites_agregees", "annee"]
    _valeur = "effectif"

    # Somme du détail, puis comparaison avec la ligne de total
    _sommes = _detail.group_by(_cles).agg(pl.col(_valeur).sum().alias("somme_detail"))
    _comparaison = _totaux.join(_sommes, on=_cles)
    _ecarts = _comparaison.filter(pl.col(_valeur) != pl.col("somme_detail"))
    # Si les 3 nombres affichés sont égaux, chaque total a un détail
    # et chaque groupe de détail a un total
    mo.md(
        f"Spécialités -> groupe agrégé : lignes de total {_totaux.height} ; groupes de détail : {_sommes.height} ; combinaisons comparées : {_comparaison.height} ; écarts : **{_ecarts.height}**"
    )


@app.cell
def _(mo, pl, table_longue):
    # Vérifier qu'une ligne de total est égale à la somme de son détail :
    # lignes de total, lignes de détail, colonnes qui relient un total à son détail
    # Groupes agrégés -> total
    _totaux = table_longue.filter(pl.col("specialites_agregees") == "0-Ensemble")
    _detail = table_longue.filter(
        (pl.col("specialites_agregees") != "0-Ensemble")
        & (pl.col("specialites") == "00-Ensemble")
    )
    _cles = ["annee"]
    _valeur = "effectif"

    # Somme du détail, puis comparaison avec la ligne de total
    _sommes = _detail.group_by(_cles).agg(pl.col(_valeur).sum().alias("somme_detail"))
    _comparaison = _totaux.join(_sommes, on=_cles)
    _ecarts = _comparaison.filter(pl.col(_valeur) != pl.col("somme_detail"))
    # Si les 3 nombres affichés sont égaux, chaque total a un détail
    # et chaque groupe de détail a un total
    mo.md(
        f"Groupes agrégés -> total : lignes de total {_totaux.height} ; groupes de détail : {_sommes.height} ; combinaisons comparées : {_comparaison.height} ; écarts : **{_ecarts.height}**"
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Constat** : aucune valeur négative. Les 3 niveaux de total sont égaux à la somme de leur détail sur les 15 années : 0 écart, aucun détail sans total.

    ### 2.6 Évolution
    """)


@app.cell
def _(mo, pl, table_longue):
    # Évolution du total d'une année à l'autre : la ligne tout « Ensemble »
    _annee = "annee"
    _valeur = "effectif"

    evolution = (
        table_longue.filter(pl.col("specialites_agregees") == "0-Ensemble")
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
def _(pl, table_longue):
    # Propre à cette table : variation d'une année à l'autre pour chacune des 14 spécialités,
    # pour voir d'où viennent le creux de 2019 et les hausses de 2024 à 2026
    (
        table_longue.filter(
            pl.col("specialites") != "00-Ensemble",
            pl.col("specialites_detaillees") == "Ensemble",
        )
        # Une ligne par année, une colonne par spécialité
        .pivot(on="specialites", index="annee", values="effectif")
        .sort("annee")
        # diff() : différence avec la ligne du dessus, donc avec l'année précédente
        # (pl.exclude("annee") : toutes les colonnes sauf l'année)
        .with_columns(pl.exclude("annee").diff())
    )


@app.cell
def _(pl, table, table_longue):
    # Propre à cette table : qualifications détaillées absentes en 2012 (effectif à 0),
    # avec la première année où elles comptent au moins un médecin
    _absentes_2012 = table.filter(
        pl.col("specialites_detaillees") != "Ensemble",
        pl.col("effectif_2012") == 0,
    ).select("specialites", "specialites_detaillees", "effectif_2012", "effectif_2026")

    # Première année avec au moins un médecin : la plus petite année où l'effectif > 0
    _premiere_annee = (
        table_longue.filter(
            pl.col("specialites_detaillees") != "Ensemble", pl.col("effectif") > 0
        )
        .group_by("specialites", "specialites_detaillees")
        .agg(premiere_annee=pl.col("annee").min())
    )

    # how="left" : on garde toutes les qualifications absentes en 2012
    _absentes_2012.join(
        _premiere_annee, on=["specialites", "specialites_detaillees"], how="left"
    ).sort("premiere_annee", "specialites_detaillees")


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Constat** :

    - **Total** : 215930 médecins en 2012, 242185 en 2026 ; +0,3 % à +1,0 % par an, sauf 2019 (+18) et 2024 à 2026 (+1,4 %, +1,6 %, +2,1 %).
    - **2019** : 11 spécialités sur 14 y ont une de leurs 3 plus faibles variations : le creux ne vient pas d'une seule spécialité.
    - **2024 à 2026** : « 14-Autre spécialité » +1961 en 2024 et +1788 en 2026 ; la médecine générale, en baisse de 2019 à 2024, remonte en 2025 (+1010) et 2026 (+955).
    - **Nouvelles qualifications** : 37 qualifications à 0 en 2012, dont 20 apparues en 2024.
    - **Nomenclature** : SM26 passe de 52405 à 26618 et SM53 de 38487 à 71365 (2.1) : changement de titre, pas évolution réelle. Ne pas comparer le détail dans le temps.

    ### 2.7 Conformité
    """)


@app.cell
def _(pl, table):
    # Propre à cette table (pas de colonne géographique) : libellés détaillés qui ne suivent
    # pas le format « SMxx Nom » attendu, ou qui contiennent un chiffre dans le nom
    table.filter(
        ~pl.col("specialites_detaillees").str.contains(r"^SM\d{2} [^\d]+$")
    ).select("specialites", "specialites_detaillees").unique().sort(
        "specialites", "specialites_detaillees"
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Constat** : 16 des 20 lignes sont des totaux « Ensemble » et « non renseigné », attendus. SM68 et SM71 sortent seulement à cause de « (réforme 2017) ». Restent 2 vraies erreurs de libellé, déjà présentes dans l'Excel : « SM01 A0tomie » et « SM87 Pédiatrie option néo0tologie » (« na » remplacé par « 0 »). Hors de ce filtre : « SM56 CHIRURGIE ORALE » en majuscules (2.6).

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
    | Médecins en activité, France entière, 1er janvier 2026 | 242185 | 242200 | [Communiqué DREES du 02/07/2026](https://drees.solidarites-sante.gouv.fr/communique-de-presse-jeux-de-donnees/jeux-de-donnees/260702-medecins-supplementaires-en-activite-en-France-au-1er-janvier-2026) |

    **Constat** : 242185 dans ce notebook, 242200 dans le communiqué (arrondi à la centaine) : cohérent.

    ## 4. Utilité pour la DV1
    """)


@app.cell
def _(pl, table):
    # Part de chaque spécialité dans l'ensemble des médecins, en 2012 et en 2026 (en %)
    _specialites = table.filter(
        pl.col("specialites") != "00-Ensemble",
        pl.col("specialites_detaillees") == "Ensemble",
    ).select("specialites", "effectif_2012", "effectif_2026")

    _total_2012 = _specialites["effectif_2012"].sum()
    _total_2026 = _specialites["effectif_2026"].sum()
    _specialites.with_columns(
        part_2012=(pl.col("effectif_2012") / _total_2012 * 100).round(1),
        part_2026=(pl.col("effectif_2026") / _total_2026 * 100).round(1),
        # Évolution de l'effectif entre 2012 et 2026, en %
        evolution_pct=(
            (pl.col("effectif_2026") - pl.col("effectif_2012"))
            / pl.col("effectif_2012")
            * 100
        ).round(1),
    ).sort("specialites")


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    | Question | Oui / En partie / Non | Pourquoi |
    |---|---|---|
    | Qui sont-ils ? (profil, titre de la DV1) | En partie | Spécialité détaillée (92 qualifications), que `effectifs` n'a pas ; mais France entière seulement, sans sexe ni âge |
    | Où sont-ils ? | Non | Pas de territoire |
    | Comment travaillent-ils ? | Non | Pas de mode ni de secteur d'exercice |
    | D'où viennent-ils ? | Non | Pas de lieu de diplôme ni de nationalité |

    **Constat** : la médecine générale passe de 47,0 % des médecins en 2012 à 41,7 % en 2026 (-0,5 % en effectif) ; « 14-Autre spécialité » de 10,2 % à 14,1 % (+54,4 %). Ces parts sont déjà calculables avec `effectifs`, qui a les 14 spécialités ; cette table n'ajoute que le détail des qualifications.

    ## 5. Conclusion

    - **Verdict** : table fiable (2.2, 2.4, 2.5 ; 242185 médecins en 2026 comme la DREES, 3). Peu utile pour la DV1 : elle ne fait que détailler les spécialités, en France entière.
    - **Pièges** : la nomenclature change (2.6) : ne pas comparer les qualifications détaillées dans le temps ; le total s'écrit « 0-Ensemble » ici et « 00-Ensemble » dans `effectifs` (voir le notebook `explo-1_qui_sont_les_medecins_effectifs.py`).
    - **Nettoyages** : séparer code et libellé ; corriger « A0tomie », « néo0tologie », « CHIRURGIE ORALE » (2.7) ; harmoniser le total avec `effectifs` ; passer les années en lignes.
    - **Questions ouvertes** : creux de 2019 (+18 médecins), présent dans presque toutes les spécialités (2.6) ; hausses de 2024 à 2026.
    - **Pistes** : à garder seulement si la DV1 veut un niveau plus fin que les 14 spécialités, en France entière.
    """)


if __name__ == "__main__":
    app.run()
