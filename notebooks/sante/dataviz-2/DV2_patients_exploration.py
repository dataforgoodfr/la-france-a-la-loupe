import marimo

__generated_with = "0.25.2"
app = marimo.App()


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Qui sont les patients ?

    Insight: Qui sont les patients (soignés)?

        en fonction des zones rurales/urbaines
        en fonction des zones favorisées/défavorisées
        Taux d’emplois
        maladies chroniques
        Espérance de vie (ou espérance de vie en bonne santé)

    Data viz souhaitée : cartographie

    ## Dataset pathologies

    Source AMELI
    https://data.ameli.fr/explore/assets/effectifs/export/?page=1&refine=annee%3A2024&refine=region%3A99

    L'échantillon contient uniquement les données de 2024.
    """)
    return


@app.cell
def _(mo, pl):
    df = pl.read_parquet("pathologies_sample.parquet")

    mo.md(f"Chargé {len(df)} de lignes et {len(df.columns)} colonnes : {df.columns}")
    return (df,)


@app.cell
def _(df):
    df.describe()
    return


@app.cell
def _(df, mo, pl):
    _annees = df['annee'].unique().dt.year().cast(pl.String).to_list()
    mo.md(f"Années disponibles : {', '.join(_annees)}")
    return


@app.cell
def _(df, mo):
    tranches_age = df['cla_age_5'].unique().to_list()
    tranches_age.sort()
    mo.md(f"Tranches d'âge disponibles : {', '.join(tranches_age)}")
    return


@app.cell
def _(df, mo):
    sexes = df['libelle_sexe'].unique().to_list()
    sexes.sort()
    mo.md(f"Sexes disponibles : {', '.join(sexes)}")
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    La colonne 'top' est un code pour chaque combinaison des 3 niveaux de patho
    """)
    return


@app.cell
def _(df, pl):
    df.group_by(['patho_niv1', 'patho_niv2', 'patho_niv3', 'top']).agg(pl.col('npop').sum())
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Pour trier l'arborescence des pathologies, on peut utiliser le référentiel des pathologies https://data.ameli.fr/explore/assets/referentiel-pathologies/
    """)
    return


@app.cell
def _(df, pl):
    df.filter(pl.col("top") == 'TFC_CAT_EXC')
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    A quoi correspond npop ? La population totale des patients ?
    Est-ce que tout age et tout sexe correspondent à des sommes de toutes les autres catégories ?
    """)
    return


@app.cell
def _(date, df, pl):
    df.filter(pl.col("annee") == date(2024, 1, 1))['ntop'].sum()
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Patientèle par territoire des professionels de santé libéraux

    https://data.ameli.fr/explore/assets/patientele/

    Ce jeu de données présente des informations sur la patientèle des professionnels de santé libéraux :

        nombre de patients uniques (file active) ;
        nombre de patients « médecin traitant » (uniquement pour les médecins généralistes et les pédiatres).
    """)
    return


@app.cell
def _():
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Imports et utilitaires
    """)
    return


@app.cell
def _():
    import marimo as mo
    import polars as pl
    from datetime import date

    return date, mo, pl


@app.cell
def _():
    return


if __name__ == "__main__":
    app.run()
