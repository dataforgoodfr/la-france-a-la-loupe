import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium")


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Santé Publique Dataviz 2 : Qui sont les patients (soignés)? #122
    # Explo 2
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    [Santé publique · Issue #13 · dataforgoodfr/la-france-a-la-loupe](https://github.com/dataforgoodfr/la-france-a-la-loupe/issues/13)

    > Insight: Qui sont les patients (soignés)?
    >
    > -   en fonction des zones rurales/urbaines
    > -   en fonction des zones favorisées/défavorisées
    > -   Taux d’emplois
    > -   maladies chroniques
    > -   Espérance de vie (ou espérance de vie en bonne santé)
    >
    > Data viz souhaitée : cartographie

    A l'aide d'un notebook :
    1- Sélectionner la / les sources de données utiles (cf liste [#13](https://github.com/dataforgoodfr/la-france-a-la-loupe/issues/13))
    2- Nettoyer les données
    3- Valider ou proposer une data viz qui répond à l'insight
    """)


@app.cell
def _():
    import marimo as mo
    import plotly.express as px
    import polars as pl

    return mo, pl, px


@app.cell
def _():
    # pour le téléchargement de fichiers excel
    import io

    import requests

    return io, requests


@app.cell
def _():
    # pour le téléchargement de fichiers geojson
    import json
    from urllib.request import urlopen

    return json, urlopen


@app.cell
def _(io, pl, requests):
    # téléchargement de données démographiques

    # Données départementales et régionales
    # État civil et estimations de population - Insee Résultats
    # https://www.insee.fr/fr/statistiques/8999023
    _url = "https://www.insee.fr/fr/statistiques/fichier/8999023/4_Deces_mortalite_espvie_depreg.xlsx"
    _contenu = requests.get(_url, timeout=30).content

    # récupération des onglets du fichier excel
    onglets = pl.read_excel(
        io.BytesIO(_contenu), sheet_id=0, has_header=False, raise_if_empty=False
    )
    return (onglets,)


@app.cell
def _(onglets):
    # liste des ongltes
    list(onglets.keys())


@app.cell
def _(mo, onglets, pl):
    # récupération d'un onglet (objet de type polars.dataframe.frame.DataFrame)
    df = onglets["2025"]

    # récupération du nom des colonnes
    columns1 = df.head(3).to_dicts().pop()
    columns2 = df.head(4).to_dicts().pop()

    # affichage dans la même cellule
    # mo.output.append(columns1)
    # mo.output.append(columns2)

    # fusion des deux lignes de nom de colonnes
    columns = {}
    prev_key = None

    for key in columns1:
        columns[key] = (
            columns1[key] if columns1[key] is not None else columns1[prev_key]
        )

        if columns2[key] is not None:
            columns[key] += " "
            columns[key] += columns2[key]

        prev_key = key

    # affichage dans la même cellule
    # mo.output.append(columns)

    # renommage du nom des colonnes
    df = df.rename(columns)

    # exclusion des premières et dernières lignes contenant des méta-données
    df = df.slice(4, 120)

    # conversion des types de données
    df = df.with_columns(
        pl.col("Décès1").cast(pl.Int32),
        pl.col("Taux brut de mortalité pour 1 000 habitants").cast(
            pl.Float64, strict=False
        ),
        pl.col("Espérance de vie à la naissance Femmes").cast(pl.Float64, strict=False),
        pl.col("Espérance de vie à la naissance Hommes").cast(pl.Float64, strict=False),
    )

    # enlever le code de la région en préfixe du code du département
    df = df.with_columns(pl.col("Code REG-DEP").str.slice(0, 2).alias("Code REG"))

    # enlever le code de la région en préfixe du code du département
    df = df.with_columns(pl.col("Code REG-DEP").str.slice(2, 2).alias("Code DEP"))

    # moyenne de deux colonnes
    df = df.with_columns(
        (
            (
                pl.col("Espérance de vie à la naissance Femmes")
                + pl.col("Espérance de vie à la naissance Hommes")
            )
            / 2
        ).alias("Espérance de vie à la naissance"),
    )

    # affichage dans la même cellule
    mo.output.append(df.head(15))
    mo.output.append(df.tail(15))
    return (df,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 1. Espérance de vie par département
    """)


@app.cell
def _(df, mo, pl):
    # exclusion des lignes correspondant à une région (on ne garde que les départements)
    df_departements = df.filter(pl.col("Code DEP").str.len_chars() > 0)

    # affichage dans la même cellule
    mo.output.append(df_departements.head(15))
    mo.output.append(df_departements.tail(15))
    mo.output.append(df_departements.describe())
    return (df_departements,)


@app.cell
def _(json, urlopen):
    # téléchargement des contours administratifs départementaux

    # [Jeu de données - Contours administratifs | data.gouv.fr](https://www.data.gouv.fr/datasets/contours-administratifs?resource_id=c23532d8-4792-4957-b305-d9e0d2ddade5&tab=metadata)
    # id: c23532d8-4792-4957-b305-d9e0d2ddade5
    # Départements 2026 1000m GeoJSON
    _url = (
        "https://www.data.gouv.fr/api/1/datasets/r/c23532d8-4792-4957-b305-d9e0d2ddade5"
    )

    with urlopen(_url) as _response:
        geojson_departements = json.load(_response)

    # geojson_departements['features'][0]
    return (geojson_departements,)


@app.cell
def _(df_departements, geojson_departements, px):
    # affichage des données sous forme de carte

    _fig = px.choropleth_map(
        df_departements,
        geojson=geojson_departements,
        featureidkey="properties.code",
        locations="Code DEP",
        color="Espérance de vie à la naissance",
        # sélection de la palette parmi "Greys", "YlGnBu", "Greens", "YlOrRd", "Bluered", "RdBu", "Reds", "Blues", "Picnic", "Rainbow", "Portland", "Jet", "Hot", "Blackbody", "Earth", "Electric", "Viridis", "Cividis"
        color_continuous_scale="Viridis",
        map_style="carto-positron",
        zoom=4.5,
        center={"lat": 46.000000, "lon": 2.000000},
        labels={"Espérance de vie à la naissance": "Espérance de vie à la naissance"},
    )
    _fig.update_layout(margin={"r": 0, "t": 0, "l": 0, "b": 0})
    _fig.show()


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 2. Espérance de vie par région
    """)


@app.cell
def _(df, mo, pl):
    # exclusion des lignes correspondant à une région (on ne garde que les départements)
    df_regions = df.filter(pl.col("Code DEP").str.len_chars() == 0)

    # affichage dans la même cellule
    mo.output.append(df_regions.head(15))
    mo.output.append(df_regions.tail(15))
    mo.output.append(df_regions.describe())
    return (df_regions,)


@app.cell
def _(json, urlopen):
    # téléchargement des contours administratifs régionaux

    # [Jeu de données - Contours administratifs | data.gouv.fr](https://www.data.gouv.fr/datasets/contours-administratifs?resource_id=8b744661-32eb-4e98-b9e8-9e5e08c7ac38&tab=metadata)
    # id: 8b744661-32eb-4e98-b9e8-9e5e08c7ac38
    # Régions 2026 1000m GeoJSON
    _url = (
        "https://www.data.gouv.fr/api/1/datasets/r/8b744661-32eb-4e98-b9e8-9e5e08c7ac38"
    )

    with urlopen(_url) as _response:
        geojson_regions = json.load(_response)

    # geojson_regions['features'][0]
    return (geojson_regions,)


@app.cell
def _(df_regions, geojson_regions, px):
    # affichage des données sous forme de carte

    _fig = px.choropleth_map(
        df_regions,
        geojson=geojson_regions,
        featureidkey="properties.code",
        locations="Code REG",
        color="Espérance de vie à la naissance",
        # sélection de la palette parmi "Greys", "YlGnBu", "Greens", "YlOrRd", "Bluered", "RdBu", "Reds", "Blues", "Picnic", "Rainbow", "Portland", "Jet", "Hot", "Blackbody", "Earth", "Electric", "Viridis", "Cividis"
        color_continuous_scale="Viridis",
        map_style="carto-positron",
        zoom=4.5,
        center={"lat": 46.000000, "lon": 2.000000},
        labels={"Espérance de vie à la naissance": "Espérance de vie à la naissance"},
    )
    _fig.update_layout(margin={"r": 0, "t": 0, "l": 0, "b": 0})
    _fig.show()


if __name__ == "__main__":
    app.run()
