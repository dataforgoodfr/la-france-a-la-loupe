import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium")


@app.cell
def _():
    from pathlib import Path
    import requests
    import json

    import pandas as pd
    import marimo as mo
    import plotly.express as px

    return Path, json, mo, pd, px, requests


@app.cell
def _(Path):
    D4G_DIR = Path(__file__).resolve().parent.parent.parent.parent
    LFALL_DIR = D4G_DIR / "la-france-a-la-loupe"
    DATA_DIR = D4G_DIR / "data-la-france-a-la-loupe"
    return (DATA_DIR,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Production
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Consommation des ménages par produit
    Données : [datagouv](https://www.data.gouv.fr/datasets/consommation-des-menages-par-produit?resource_id=c2494221-36bf-44d1-9fa1-9f7a82df1e9c)
    """)
    return


@app.cell
def _(DATA_DIR, pd):
    conso = pd.read_csv(
        DATA_DIR / "conso_menages_par_produit/DD_CNA_CONSO_MENAGES_PRODUITS_data.csv",
        sep=";",
    )
    metadata = pd.read_csv(
        DATA_DIR
        / "conso_menages_par_produit/DD_CNA_CONSO_MENAGES_PRODUITS_metadata.csv",
        sep=";",
    )
    return conso, metadata


@app.cell
def _(metadata):
    metadata
    return


@app.cell
def _(conso):
    conso
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Gaspillage
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Accès à une solution de recyclage des biodéchets à la source
    Données : [datagouv]([http://](https://www.data.gouv.fr/datasets/nombre-dhabitants-disposant-dune-solution-de-tri-a-la-source-des-biodechets?resource_id=3a7256bd-5e36-491d-971f-fae977cbe798))
    Mailles régionales et départementales, au 1e janvier 2025
    Comparaison à l'estimation de la population générale au 1e janvier 2025 ([INSEE](https://www.insee.fr/fr/statistiques/8331297))

    $\rightarrow$ Idée de dataviz : carte donnant la part de population ayant accès à une solution de tri à la source des biodéchets (mettre en lien avec la loi contraignant les mairies à proposer ce genre de solution)

    À faire :
    - Croiser les données avec la population générale ✅
    - Déterminer le ratio nombre_habitants / population générale ✅
    - Par région et département ✅
    - Revoir certaines valeurs non matchées sur les régions ❌
    - Faire la dataviz sur une carte (départements ✅ régions ❌)
    """)
    return


@app.cell
def _(DATA_DIR, pd):
    biodechets_dep = pd.read_csv(
        DATA_DIR
        / "nombre_habitants_solution_biodechets/nombre-dhabitants-disposant-dune-solution-de-tri-a-la-source-des-biodechets-departement.csv"
    )

    population_dep = pd.read_excel(
        DATA_DIR / "population_2025-01-01/estim-pop-dep-sexe-gca-1975-2025.xlsx",
        sheet_name="2025",
        skiprows=4,
    )

    population_dep = (
        population_dep[["Unnamed: 0", "Unnamed: 1", "Total"]]
        .rename(
            columns={
                "Unnamed: 0": "geocode_departement",
                "Unnamed: 1": "libelle_departement",
                "Total": "population",
            }
        )
        .dropna(subset="libelle_departement")
    )

    population_dep["geocode_departement"] = population_dep[
        "geocode_departement"
    ].astype(str)
    return biodechets_dep, population_dep


@app.cell
def _(DATA_DIR, pd):
    biodechets_reg = pd.read_csv(
        DATA_DIR
        / "nombre_habitants_solution_biodechets/nombre-dhabitants-disposant-dune-solution-de-tri-a-la-source-des-biodechets-region.csv"
    )

    population_reg = pd.read_excel(
        DATA_DIR / "population_2025-01-01/estim-pop-nreg-sexe-gca-1975-2025.xlsx",
        sheet_name="2025",
        skiprows=4,
    )

    population_reg = (
        population_reg[["Unnamed: 0", "Total"]]
        .rename(columns={"Unnamed: 0": "libelle_region", "Total": "population"})
        .dropna(subset="libelle_region")
    )

    population_reg["libelle_region"] = population_reg["libelle_region"].astype(str)
    return biodechets_reg, population_reg


@app.cell
def _(biodechets_dep, pd, population_dep):
    merged_dep = pd.merge(
        biodechets_dep,
        population_dep,
        on="geocode_departement",
        how="left",
        validate="1:1",
    )

    merged_dep["ratio"] = merged_dep["valeur"] / merged_dep["population"] * 100

    merged_dep = merged_dep.sort_values("ratio", ascending=False)
    return (merged_dep,)


@app.cell
def _(biodechets_reg, pd, population_reg):
    merged_reg = pd.merge(
        biodechets_reg, population_reg, on="libelle_region", how="left", validate="1:1"
    )

    merged_reg["ratio"] = merged_reg["valeur"] / merged_reg["population"] * 100

    merged_reg = merged_reg.sort_values("ratio", ascending=False)
    return


@app.cell
def _(json, requests):
    url = "https://france-geojson.gregoiredavid.fr/repo/departements.geojson"
    response = requests.get(url)
    dep_geojson = json.loads(response.text)
    return (dep_geojson,)


@app.cell
def _(dep_geojson, merged_dep, px):
    fig = px.choropleth(
        merged_dep,
        geojson=dep_geojson,
        locations="geocode_departement",
        featureidkey="properties.code",
        color="ratio",
        hover_name="libelle_departement_x",
        hover_data={"ratio": True},
        title="Taux de la population ayant accès à une solution de tri à la source des biodéchets par département",
    )

    fig.update_geos(fitbounds="locations", visible=False)

    fig.show()
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Todo
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    * Pivoter le fichier de population xlsx avec un onglet par année en un seul tableau (colonnes : département/région, code, année, valeur)
    """)
    return


@app.cell
def _():
    return


if __name__ == "__main__":
    app.run()
