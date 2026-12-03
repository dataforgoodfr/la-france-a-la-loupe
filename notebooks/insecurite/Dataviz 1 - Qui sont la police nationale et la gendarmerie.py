import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium")


@app.cell
def _():
    import math
    from io import BytesIO

    import marimo as mo
    import matplotlib.pyplot as plt
    import pandas as pd
    import pynsee
    import requests
    from matplotlib import cm

    return BytesIO, cm, math, mo, pd, plt, pynsee, requests


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Liens
    - https://www.ccomptes.fr/sites/default/files/2025-01/20250113-La-repartition-des-zones-de-competence-entre-la-police-et-la-gendarmerie-nationales.pdf
    - https://www.ccomptes.fr/sites/default/files/2026-02/20260205-S2025-1682-Modele-territorial-gendarmerie-nationale.pdf?utm_source=chatgpt.com#page=12
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Import des données de "http://lepanierasalade.fr/"

    Les effectifs de police/gendarmerie sont accessibles via une demande à la CADA (https://www.data.gouv.fr/explore/cada/20212125) le site lepanierasalade.fr a fait un recensement jusqu'en 2022 mais il faudrait valider la source.
    """)


@app.cell
def _(pd):
    url_panier_salade_base = r"https://docs.google.com/spreadsheets/d/160g2Vmeu24BtntoCb-2QvUHg_b_YjDnI7MlPOvINdoo/export?format=csv&gid="

    # effectif_pref_police = pd.read_csv(url_panier_salade_base + "364767872")
    effectif_gendarmerie = pd.read_csv(url_panier_salade_base + "667374588")
    effectif_police = pd.read_csv(url_panier_salade_base + "1730275182")
    return effectif_gendarmerie, effectif_police


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Map des compétences territoriales

    La map des compétences territoriales donne la couverture des communes par brigade de gendarmerie ou comissariat de police
    """)


@app.cell
def _(BytesIO, mo, pd, requests):
    url_competence_territoriale = r"https://www.data.gouv.fr/api/1/datasets/r/c53cd4d4-4623-4772-9b8c-bc72a9cdf4c2"

    resp = requests.get(url_competence_territoriale)
    resp.raise_for_status()
    map_competence_territoriale = pd.read_csv(BytesIO(resp.content), sep=";")
    mo.ui.table(map_competence_territoriale)
    return (map_competence_territoriale,)


@app.cell
def _(map_competence_territoriale, mo):
    print(
        "Certaines communes ont une couverture mixte police/gendarmerie, sans indication de leur répartition territoriale précise"
    )
    dupcom = map_competence_territoriale.code_commune.value_counts()
    dupcom = list(dupcom[dupcom > 1].index)
    mo.ui.table(
        map_competence_territoriale[
            map_competence_territoriale.code_commune.isin(dupcom)
        ]
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Exemple des effectifs de la gendarmerie

    Les effectifs de gendarmerie sont donnés par "Compagnie de gendarmerie départementale (CGD)", équivalent au découpage de l'arrondissement (https://www.ccomptes.fr/sites/default/files/2026-02/20260205-S2025-1682-Modele-territorial-gendarmerie-nationale.pdf?utm_source=chatgpt.com#page=12). On n'est pas sur une équivalence 1:1 donc difficile à utiliser. Il existe un découpage par groupement de gendarmerie (équivalent département) ou brigade (équivalent canton)

    Le dataset des compétences territoriales donne la couverture des communes par les brigades mais la correspondance compagnie > brigade n'est pas trouvable de manière systématique, on peut trouver la data pour certains département mais il faudrait une recherche systématique...
    """)


@app.cell
def _(effectif_gendarmerie, mo):
    mo.ui.table(effectif_gendarmerie)


@app.cell
def _(effectif_gendarmerie, mo):
    # Test: on rassemble les effectifs par départements pour recouper avec une carte INSEE
    effectif_gendarmerie_dep = effectif_gendarmerie.drop(
        columns="Compagnie de gendarmerie départementale"
    )
    effectif_gendarmerie_dep = effectif_gendarmerie_dep.groupby("Départements").apply(
        "sum"
    )
    mo.ui.table(effectif_gendarmerie_dep)
    return (effectif_gendarmerie_dep,)


@app.cell
def _(effectif_gendarmerie_dep):
    # Ajout d'une statistique d'évolution en pourcentage
    effectif_gendarmerie_dep["evolution"] = (
        (
            effectif_gendarmerie_dep["Au 31/12/2021"]
            - effectif_gendarmerie_dep["Au 31/12/2011"]
        )
        / effectif_gendarmerie_dep["Au 31/12/2011"]
        * 100
    )
    print(
        "Mayotte (976) passe de 2 à 140 (6700% d'évolution), ce qui masque complétement les autres évolutions."
    )
    effectif_gendarmerie_dep.evolution.describe()


@app.cell
def _(effectif_gendarmerie_dep, math, pynsee):
    # On récupère la carte des départements LATEST (il y a un bug entre 2022 et transform_oversee) et on merge avec les effectifs
    mapdep = pynsee.get_geodata("ADMINEXPRESS-COG.LATEST:departement").to_crs(epsg=3857)
    mapdep = mapdep.merge(
        effectif_gendarmerie_dep,
        left_on="code_insee",
        right_on="Départements",
        how="left",
        validate="1:1",
    )
    mapdep = mapdep.copy().transform_overseas(
        departement=["971", "972", "974", "973", "976"],
        factor=[1.5, 1.5, 1.5, 0.35, 1.5],
        startAngle=math.pi * (1 - 2 * 1 / 9),
    )
    # Cette méthode duplique les départements, il faut merge avant
    mapdep = mapdep.zoom(
        departement=["75", "92", "93", "91", "77", "78", "95", "94"],
        factor=1.5,
        startAngle=math.pi * (1 - 3.5 * 1 / 9),
    )
    return (mapdep,)


@app.cell
def _(cm, mapdep, plt):
    # Visualisation des effectifs par département
    _fig, ax = plt.subplots(1, 1, figsize=[10, 10])
    mapdep.fillna(0).plot(
        color=".95", ax=ax
    )  # fond de map gris pour les départements sans data
    mapdep.plot(
        column="Au 31/12/2018",
        cmap=cm.cividis,
        legend=True,
        ax=ax,
        legend_kwds={"fraction": 0.02, "pad": 0.004},
    )
    ax.set_axis_off()
    ax.set(title="Effectif de gendarmerie par département")
    plt.show()


@app.cell
def _(cm, mapdep, plt):
    # Visualisation de l'évolution des effectifs par département
    _fig_evo, ax_evo = plt.subplots(1, 1, figsize=[10, 10])
    mapdep.fillna(0).plot(
        color="black", ax=ax_evo
    )  # fond de map noir pour les départements sans data
    mapdep.plot(
        column="evolution",
        cmap=cm.PuOr_r,
        legend=True,
        ax=ax_evo,
        legend_kwds={
            "fraction": 0.02,
            "pad": 0.004,
            "label": "Taux d'évolution en 10 ans (%)",
        },
        vmin=-10,
        vmax=10,
    )
    ax_evo.set_axis_off()
    ax_evo.set(title="Evolution des effectifs de gendarmerie par département")
    plt.show()


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Questions:
    - Est-ce que le découpage départemental est pertinent pour ces effectifs?
    - Est-ce que la carte d'évolution est intéréssante?
    - Comment rendre visuel un outlier comme Mayotte?
    - Comment on montre Paris, qui n'a que la garde républicaine et n'est pas comptabilisé ici
    - Est-ce qu'on ne veut pas plutôt comparer police et gendardmerie directement => comparaison taille des effectifs vs comparaison surface du territoire couvert?
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # [WIP] Exemple des effectifs de police
    """)


@app.cell
def _(effectif_police, mo):
    mo.ui.table(effectif_police)


@app.cell
def _(effectif_police):
    effectif_police.describe(include="all")


if __name__ == "__main__":
    app.run()
