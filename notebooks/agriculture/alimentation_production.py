import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium")


@app.cell
def _():
    from pathlib import Path
    import requests
    import json

    import pandas as pd
    import marimo as mo
    import plotly.express as px
    import plotly.graph_objects as go

    return Path, go, json, mo, pd, px, requests


@app.cell
def _(Path):
    PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
    DATA_DIR = PROJECT_ROOT / "data/agri/"
    return (DATA_DIR,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Bilans : production et utilisation

    Les bilans permettent de décrire, quantifier et comparer :
    - **Les ressources** qui constituent les stocks disponibles à l'utilisation en France : production intérieure, importations, stocks au début
    - **Les emplois** qui décrivent les utilisation des stocks disponibles en France : consommation intérieure (consommation humaine, animale, transformation, pertes...), exportations, stocks finaux  

    ...mais aussi de déterminer des indicateurs :
    - **Variation de stocks** entre le début et la fin de la période d'observation (valable pour des produits qui se conservent comme le blé)
    - **Le taux d'auto-approvisionnement** (production intérieure / consommation intérieure) et donne une indication sur la capacité de la France à subvenir à ses besoins sans importation extérieure sur l'année en cours (exclut les stocks de début)

    On distingue deux niveaux de bilans pour détailler les sources et emplois des produits de l'agriculture en France :
    - **Niveau global** : sur toute la production agricole en France
    - **Niveau catégoriel** : zoom sur un produit (poires, blé tendre) ou catégorie de produit (céréales)
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Bilan FAO
    Données : [FAO - Food Balances](https://www.fao.org/faostat/en/#data/FBS)
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Helpers
    """)


@app.cell
def _():
    ELEMENT_NODES = {
        "Production": {
            "display_fr": "Production",
        },
        "Import quantity": {
            "display_fr": "Importations",
        },
        "Available": {
            "display_fr": "Disponible",
        },
        "Export quantity": {
            "display_fr": "Exportations",
        },
        "Food": {
            "display_fr": "Consommation humaine",
        },
        "Feed": {
            "display_fr": "Consommation animale",
        },
        "Losses": {
            "display_fr": "Pertes (sotckage, transport)",
        },
        "Processing": {
            "display_fr": "Transformation",
        },
        "Seed": {
            "display_fr": "Réutilisation (semances, reproduction...)",
        },
        "Other uses (non-food)": {
            "display_fr": "Autres usages (non alimentaires)",
        },
    }

    ELEMENT_LINKS = [
        ("Production","Available"),
        ("Import quantity", "Available"),
        ("Available","Export quantity"),
        ("Available","Food"),
        ("Available","Feed"),
        ("Available","Losses"),
        ("Available","Processing"),
        ("Available","Seed"),
        ("Available","Other uses (non-food)"),
    ]
    return ELEMENT_LINKS, ELEMENT_NODES


@app.cell
def _(ELEMENT_LINKS, ELEMENT_NODES, pd):
    def generate_sankey_elements(df: pd.DataFrame) -> tuple[list, list, list, list]:
        """
        Generates the elements to build a Sankey Diagram based on infos from a dataframe

        Parameters
        ----------
        df: pd.DataFrame
            df containing data (element names, values) to be displayed in Sankey

        Returns
        -------
        list: labels to be displayed
        list: list of sources
        list: list of targets
        list: list of values defning the width of the link between a source and a target
        """
    
        values = pd.Series(
            index=df["Element"],
            data=df["Value"].values
        )
    
        labels_orig = [label for label in ELEMENT_NODES]
        labels = [label for label in labels_orig if label in values.index or label == "Available"]
        labels_displayed = [ELEMENT_NODES[label]["display_fr"] for label in labels]
        links_filtered = [link for link in ELEMENT_LINKS if link[0] in labels and link[1] in labels]
        sources = [labels.index(link[0]) for link in links_filtered]
        targets = [labels.index(link[1]) for link in links_filtered]
        values = [values[link[0]] if link[0] != "Available" else values[link[1]] for link in links_filtered]

        return labels_displayed, sources, targets, values


    def generate_sankey_elements_by_product(df: pd.DataFrame, product: str) -> tuple[list, list, list, list]:
        """
        Generates the elements to build a Sankey Diagram filtered for a specific product

        Parameters
        ----------
        df: pd.DataFrame
            df containing data (element names, values) to be displayed in Sankey
        product: str
            Name of the product to be filtered on

        Returns
        -------
        list: labels to be displayed
        list: list of sources
        list: list of targets
        list: list of values defning the width of the link between a source and a target
        """

        df_filtered = df[df["Item"]==product]

        return generate_sankey_elements(df=df_filtered)


    def generate_sankey_elements_global(df: pd.DataFrame) -> tuple[list, list, list, list]:
        """
        Generates the elements to build a Sankey Diagram summing over all categories

        Parameters
        ----------
        df: pd.DataFrame
            df containing data (element names, values) to be displayed in Sankey

        Returns
        -------
        list: labels to be displayed
        list: list of sources
        list: list of targets
        list: list of values defning the width of the link between a source and a target
        """

        df_global = df.groupby("Element", as_index=False)[["Value"]].sum()

        return generate_sankey_elements(df=df_global)

    return generate_sankey_elements_by_product, generate_sankey_elements_global


@app.cell
def _(go):
    def plot_sankey(
        labels: list,
        sources: list,
        targets: list, 
        values: list, 
        product: str = None
    ) -> None:
        """Plots Sankey diagram"""
        fig = go.Figure(
            data=[
                go.Sankey(
                    node=dict(
                        pad=20,
                        thickness=10,
                        line={"color": "black", "width": 0.5},
                        label=labels,
                        color="red",
                    ),
                    link=dict(
                        source=sources,
                        target=targets,
                        value=values,
                    ),
                )
            ]
        )
        fig.update_layout(
            title_text=f"{product or "Global"} - Bilan agricole France 2024 en milliers de tonnes",
            font_size=10,
        )
    
        fig.show()

    return (plot_sankey,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Data load
    """)


@app.cell
def _(DATA_DIR, pd):
    fao = pd.read_csv(
        DATA_DIR / "fao_food_balances_2024/FAOSTAT_data_en_12-11-2026.csv"
    )
    return (fao,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Data visualisation
    """)


@app.cell
def _(fao, mo):
    available_products = sorted(fao["Item"].unique().tolist())
    product_dropdown = mo.ui.dropdown(options=available_products, label="Sélectionner un produit", value="Cereals, other")
    product_dropdown
    return (product_dropdown,)


@app.cell
def _(fao, generate_sankey_elements_by_product, plot_sankey, product_dropdown):
    labels_displayed, sources, targets, values = generate_sankey_elements_by_product(fao, product_dropdown.value)
    plot_sankey(labels_displayed, sources, targets, values, product_dropdown.value)


@app.cell
def _(fao, generate_sankey_elements_global, plot_sankey):
    labels_displayed_glob, sources_glob, targets_glob, values_glob = generate_sankey_elements_global(fao)
    plot_sankey(labels_displayed_glob, sources_glob, targets_glob, values_glob)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Bilan par catégorie de produits (Agreste)
    Données : [agreste](https://www.data.gouv.fr/datasets/agreste-bilans-d-approvisionnement?resource_id=02beabbf-d99c-45b6-8739-3fe10c82d922)
    """)


@app.cell
def _(go):
    # Exemple de Sankey sur le blé tendre

    labels = [
        "Production utilisable",  # 0
        "Importations",
        "Importations UE",
        "Importations autres",
        "Stocks de début",
        "Dispo",  # 5
        "Exportations",
        "Exportations UE",
        "Exportations autres",
        "Utilisation intérieure",
        "Consommation humaine (brute)",  # 10
        "Alimentation animale",
        "Transformation",
        "Semences",
        "Pertes",
        "Usages industriels",  # 15
        "Stocks finaux",
    ]

    fig_ble_dur = go.Figure(
        data=[
            go.Sankey(
                node=dict(
                    pad=20,
                    thickness=10,
                    line={"color": "black", "width": 0.5},
                    label=labels,
                    color="red",
                ),
                link=dict(
                    source=[0, 1, 2, 3, 4, 5, 6, 6, 5, 9, 9, 9, 9, 9, 9, 5],
                    target=[5, 5, 1, 1, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16],
                    value=[
                        35118,
                        900,
                        843,
                        57,
                        2848,
                        17395,
                        6986,
                        10409,
                        18761,
                        6020,
                        9199,
                        0,
                        561,
                        319,
                        2662,
                        2709,
                    ],
                ),
            )
        ]
    )

    fig_ble_dur.update_layout(
        title_text="Utilisation du blé tendre en France 2023-2024 (en milliers de tonnes)",
        font_size=10,
    )
    fig_ble_dur.show()


@app.cell
def _(go):
    # Exemple de Sankey sur les poires de table

    labels_poires = [
        "Vente des producteurs professionnels",  # 0
        "Importations",
        "Importations UE",
        "Importations autres",
        "Stocks de début",
        "Dispo",  # 5
        "Exportations",
        "Exportations UE",
        "Exportations autres",
        "Utilisation intérieure",
        "Consommation humaine",  # 10
        "Pertes et retraits",
        "Stocks finaux",
    ]

    fig_poires = go.Figure(
        data=[
            go.Sankey(
                node=dict(
                    pad=20,
                    thickness=10,
                    line={"color": "black", "width": 0.5},
                    label=labels_poires,
                    color="red",
                ),
                link=dict(
                    source=[0, 1, 2, 3, 4, 5, 6, 6, 5, 9, 9, 5],
                    target=[5, 5, 1, 1, 5, 6, 7, 8, 9, 10, 11, 12],
                    value=[128, 117, 100, 17, 2, 36, 34, 2, 210, 191, 19, 2],
                ),
            )
        ]
    )

    fig_poires.update_layout(
        title_text="Utilisation des poires de table en France 2023-2024 (en milliers de tonnes)",
        font_size=10,
    )
    fig_poires.show()


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Gaspillage
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Gaspillage alimentaire en 2024
    Données : [developpement-durable.gouv.fr](https://www.statistiques.developpement-durable.gouv.fr/dechets-et-gaspillage-alimentaires-en-france-en-2024-le-gaspillage-domicile-toujours-preponderant)
    $\rightarrow$ Idée de dataviz : diagramme de Sankey pour comprendre d'où viennent les déchets et gaspillages alimentaires et ce qui termine réellement dans l'assiette des français (croiser avec les données de consommation alimentaire annuelle par les français - en tonnes ou en kg/hab selon ce qui parle le plus)

    En France en 2024, 10M de tonnes de déchets alimentaires sont produits :
    - Déchéts alimentaires : déchets produits sur la chaîne alimentaires non comestibles (os, épluchures)
    - Gaspillage alimentaire : déchets comestibles.
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Accès à une solution de recyclage des biodéchets à la source
    Données : [datagouv]([http://](https://www.data.gouv.fr/datasets/nombre-dhabitants-disposant-dune-solution-de-tri-a-la-source-des-biodechets?resource_id=3a7256bd-5e36-491d-971f-fae977cbe798))
    Mailles régionales et départementales, au 1e janvier 2025
    Comparaison à l'estimation de la population générale au 1e janvier 2025 ([INSEE](https://www.insee.fr/fr/statistiques/8331297))

    $\rightarrow$ Idée de dataviz : carte donnant la part de population ayant accès à une solution de tri à la source des biodéchets (mettre en lien avec la loi contraignant les mairies à proposer ce genre de solution)
    """)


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


@app.cell
def _():
    return


if __name__ == "__main__":
    app.run()
