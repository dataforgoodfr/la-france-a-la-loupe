import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium")


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # [DV1] Exploration de la table ... (Issue #121)

    ## 1. Présentation

    - **Source** :
    - **Lien** :
    - **Table** :
    - **Champ** :
    """)


@app.cell
def _():
    # marimo pour le notebook, polars pour lire et manipuler les tableaux
    import marimo as mo
    import polars as pl

    # selectors permet de choisir des colonnes par type (ex. toutes les colonnes de nombres)
    import polars.selectors as cs

    return cs, mo, pl


@app.cell
def _(mo, pl):
    # ATTENTION : mettre le nom du dossier de la table (dans data/dev/lake/sante) ;
    # si la source n'est pas dans le lake, lire le fichier téléchargé
    # avec pl.read_parquet(chemin_du_fichier)
    dossier_table = ""

    # Chemin vers le lake, à partir du dossier du notebook
    chemin_lake = mo.notebook_dir() / "../../data/dev/lake/sante"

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
            mo.md(f"**Dimensions** : {table.height:,} lignes × {table.width} colonnes"),
            # Aperçu des 10 premières lignes, avec le type de chaque colonne
            table.head(10).with_columns(pl.col(pl.Float64).round(2)),
        ]
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Constat** :

    ### 2.2 Complétude
    """)


@app.cell
def _(pl, table):
    # Résumé de chaque colonne : nombre de valeurs, valeurs vides (null_count), min, max, moyenne
    table.describe().with_columns(pl.col(pl.Float64).round(1))


@app.cell
def _(cs, mo, pl, table):
    # Zéros dans chaque colonne de nombres : nombre, puis part (en %)
    valeurs = table.select(cs.numeric())
    mo.vstack(
        [
            valeurs.select((pl.all() == 0).sum()),
            valeurs.select(((pl.all() == 0).mean() * 100).round(1)),
        ]
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Constat** :

    ### 2.3 Valeurs possibles de chaque colonne
    """)


@app.cell
def _(mo, pl, table):
    # Tableau avec une ligne par colonne de la table
    mo.ui.table(
        [
            {
                "colonne": c,
                "nb de valeurs": table[c].n_unique(),
                "min": str(table[c].min()),
                "max": str(table[c].max()),
                # Liste des valeurs, seulement pour les colonnes texte qui en ont 20 ou moins
                # (sinon la liste serait trop longue à lire)
                "valeurs": ", ".join(table[c].drop_nulls().unique().sort())
                if table[c].dtype == pl.String and table[c].n_unique() <= 20
                else "",
            }
            for c in table.columns
        ],
        page_size=25,
        selection=None,
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Constat** :

    ### 2.4 Unicité
    """)


@app.cell
def _(mo, pl, table):
    # La clé : les colonnes texte, qui décrivent une ligne (les découpages)
    # ATTENTION : une colonne de valeurs peut aussi être en texte ; dans ce cas, écrire la clé à la main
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
    **Constat** :

    ### 2.5 Cohérence
    """)


@app.cell
def _(cs, table):
    # Nombre de valeurs négatives dans chaque colonne de nombres
    table.select((cs.numeric() < 0).sum())


@app.cell
def _(mo, pl, table):
    # Vérifier qu'une ligne de total est égale à la somme de son détail
    # ATTENTION : remplir les 4 lignes ci-dessous ; pour un autre total, copier la cellule
    # (les noms qui commencent par _ restent propres à la cellule, la copie ne gêne pas)
    _totaux = table.filter()  # lignes de total
    _detail = table.filter()  # lignes de détail
    _cles = []  # colonnes qui relient un total à son détail
    _valeur = ""  # colonne de valeurs

    # Arrêt propre tant que la cellule n'est pas remplie
    mo.stop(
        not _valeur,
        mo.md("*Cellule à remplir : totaux, détail, clés et colonne de valeurs*"),
    )

    # Somme du détail, puis comparaison avec la ligne de total
    _sommes = _detail.group_by(_cles).agg(pl.col(_valeur).sum().alias("somme_detail"))
    _comparaison = _totaux.join(_sommes, on=_cles)
    _ecarts = _comparaison.filter(pl.col(_valeur) != pl.col("somme_detail"))
    mo.md(
        f"Combinaisons comparées : {_comparaison.height} ; écarts : **{_ecarts.height}**"
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Constat** :

    ### 2.6 Évolution
    """)


@app.cell
def _(mo, pl, table):
    # Évolution du total d'une année à l'autre
    # ATTENTION : remplir le filtre de la ligne de total de chaque année, et les noms
    # des colonnes dans _annee et _valeur ; si les années sont en colonnes, les passer
    # d'abord en lignes avec .unpivot
    _annee = ""  # colonne des années
    _valeur = ""  # colonne de valeurs

    # Arrêt propre tant que la cellule n'est pas remplie
    mo.stop(
        not _valeur,
        mo.md("*Cellule à remplir : filtre, colonne des années et colonne de valeurs*"),
    )

    evolution = (
        table.filter()
        .sort(_annee)
        .select(_annee, _valeur, variation=pl.col(_valeur).diff())
    )
    mo.ui.table(evolution, page_size=20, selection=None)
    return (evolution,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Constat** :

    ### 2.7 Conformité
    """)


@app.cell
def _(mo, table):
    # Liste des codes d'une colonne géographique, pour vérifier leur format
    # ATTENTION : mettre le nom de la colonne ; pour une autre colonne, copier la cellule
    _colonne_geo = ""

    # Arrêt propre tant que la colonne n'est pas remplie
    mo.stop(
        not _colonne_geo, mo.md("*Cellule à remplir : nom de la colonne géographique*")
    )

    mo.ui.table(
        table.select(_colonne_geo).unique().sort(_colonne_geo),
        page_size=10,
        selection=None,
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Constat** :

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
    | | | | |

    ## 4. Utilité pour la DV1

    | Question | Oui / En partie / Non | Pourquoi |
    |---|---|---|
    | Où sont-ils ? | | |
    | Comment travaillent-ils ? | | |
    | D'où viennent-ils ? | | |

    ## 5. Conclusion

    - **Verdict** :
    - **Pièges** :
    - **Nettoyages** :
    - **Questions ouvertes** :
    - **Pistes** :
    """)


if __name__ == "__main__":
    app.run()
