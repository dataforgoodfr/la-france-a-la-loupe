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
    # À ADAPTER : nom du dossier de la table (dans data/dev/lake/sante)
    dossier_table = "medecins_rpps_2012_2026_effectifs"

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
def _(mo, table):
    # mo.vstack affiche plusieurs éléments les uns sous les autres
    mo.vstack(
        [
            # Nombre de lignes et de colonnes
            mo.md(f"**Dimensions** : {table.height:,} lignes × {table.width} colonnes"),
            # Tableau avec une ligne par colonne : son nom et son type
            mo.ui.table(
                [
                    {"colonne": nom, "type": str(type_)}
                    for nom, type_ in table.schema.items()
                ],
                page_size=10,
                selection=None,
            ),
            # Aperçu des 10 premières lignes
            table.head(10),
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
    # Les nombres à virgule sont arrondis à 1 chiffre pour être lisibles
    table.describe().with_columns(pl.col(pl.Float64).round(1))


@app.cell
def _(pl, table):
    # Nombre de valeurs différentes dans chaque colonne
    table.select(pl.all().n_unique())


@app.cell
def _(cs, table):
    # Part des valeurs égales à 0 (en %) : nombre de zéros / nombre total de cases de nombres
    valeurs = table.select(cs.numeric())
    nb_zeros = (valeurs == 0).sum().sum_horizontal()[0]
    nb_cases = valeurs.height * valeurs.width
    round(nb_zeros / nb_cases * 100, 1)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Constat** :

    ### 2.3 Fiche d'identité des colonnes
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
    cle = table.select(pl.col(pl.String)).columns

    # Une ligne en double = deux lignes identiques ; une clé en double = deux lignes
    # qui décrivent la même chose (mêmes valeurs dans toutes les colonnes de la clé)
    mo.md(f"""
    - Clé : {cle}
    - Lignes en double : **{table.is_duplicated().sum()}**
    - Clés en double : **{table.select(cle).is_duplicated().sum()}**
    """)
    return (cle,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Constat** :

    ### 2.5 Cohérence
    """)


@app.cell
def _(cs, table):
    # Nombre de valeurs négatives dans chaque colonne de nombres (on attend 0)
    table.select((cs.numeric() < 0).sum())


@app.cell
def _(cle, mo, pl, table):
    # Vérifier qu'une ligne de total est bien égale à la somme du détail.
    # Le contrôle est écrit une fois dans une fonction, puis appliqué à chaque colonne.
    # À ADAPTER : la colonne de valeurs
    colonne_valeur = "effectif_2026"

    def controle_total(colonne_testee, valeur_total, lignes):
        # Les autres colonnes de la clé servent à associer chaque total à son détail
        autres_colonnes = [c for c in cle if c != colonne_testee]

        # D'un côté, les lignes de total
        totaux = lignes.filter(pl.col(colonne_testee) == valeur_total).select(
            autres_colonnes + [colonne_valeur]
        )
        # De l'autre, la somme des lignes de détail
        sommes = (
            lignes.filter(pl.col(colonne_testee) != valeur_total)
            .group_by(autres_colonnes)
            .agg(pl.col(colonne_valeur).sum().alias("somme_detail"))
        )
        # On met les deux côte à côte et on compte les lignes où ils sont différents
        comparaison = totaux.join(sommes, on=autres_colonnes)
        ecarts = comparaison.filter(pl.col(colonne_valeur) != pl.col("somme_detail"))
        return f"| {colonne_testee} | {valeur_total} | {comparaison.height:,} | **{ecarts.height}** |"

    # À ADAPTER : une ligne par colonne qui a un total (colonne, valeur de total, lignes)
    mo.md(
        "| Colonne | Valeur de total | Combinaisons comparées | Écarts |\n"
        "|---|---|---|---|\n"
        + controle_total("sexe", "0-Ensemble", table)
        + "\n"
        + controle_total("tranche_age", "00-Ensemble", table)
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Constat** :

    ### 2.6 Évolution
    """)


@app.cell
def _(cs, mo, pl, table):
    # Garder la ligne où chaque colonne de découpage est à sa valeur de total
    # À ADAPTER : une condition par colonne de découpage (valeurs de total : voir 2.3)
    ligne_total = table.filter(
        pl.col("territoire") == "0-France entière",
        pl.col("specialites_agregees") == "00-Ensemble",
        pl.col("specialites") == "00-Ensemble",
        pl.col("exercice") == "0-Ensemble",
        pl.col("tranche_age") == "00-Ensemble",
        pl.col("sexe") == "0-Ensemble",
    )

    # Passer les colonnes d'années en lignes (une ligne par année),
    # puis calculer l'écart avec l'année précédente
    evolution = (
        ligne_total.select(cs.numeric())
        .unpivot(variable_name="annee", value_name="valeur")
        .with_columns(variation=pl.col("valeur").diff())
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
    # Liste des valeurs de la colonne géographique, pour vérifier le format des codes
    # À ADAPTER : nom de la colonne géographique
    colonne_geo = "departement"

    mo.ui.table(
        table.select(colonne_geo).unique().sort(colonne_geo),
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
