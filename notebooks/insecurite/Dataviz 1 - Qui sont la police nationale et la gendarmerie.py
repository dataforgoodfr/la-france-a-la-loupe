import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium")


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Description de la dataviz

    Issue github: https://github.com/dataforgoodfr/la-france-a-la-loupe/issues/193

    **Discussion**: Qui sont la police nationale/municipale, gendarmerie?
    - Quel est leur périmètre (légal/géographique)?
    - Quel est leur financement?
    - Quels sont les effectifs

    **Liens utiles**
    - https://www.ccomptes.fr/sites/default/files/2025-01/20250113-La-repartition-des-zones-de-competence-entre-la-police-et-la-gendarmerie-nationales.pdf
    - https://www.ccomptes.fr/sites/default/files/2026-02/20260205-S2025-1682-Modele-territorial-gendarmerie-nationale.pdf
    - rapport annuel cours des comptes: https://www.ccomptes.fr/sites/default/files/2026-03/20260325-RPA-2026-2e-partie_0.pdf
    """)
    return


@app.cell
def _():
    import math
    from io import BytesIO, TextIOBase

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
    # Recuperation des datasets
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Effectifs - Import des données de "http://lepanierasalade.fr/"

    Les effectifs de police/gendarmerie sont accessibles via une demande à la CADA (https://www.data.gouv.fr/explore/cada/20212125) le site lepanierasalade.fr a fait un recensement jusqu'en 2022 mais il faudrait valider la source.
    """)
    return


@app.cell
def _(pd):
    url_panier_salade_base = r"https://docs.google.com/spreadsheets/d/160g2Vmeu24BtntoCb-2QvUHg_b_YjDnI7MlPOvINdoo/export?format=csv&gid="

    # effectif_pref_police = pd.read_csv(url_panier_salade_base + "364767872")
    effectif_gendarmerie = pd.read_csv(url_panier_salade_base + "667374588")
    effectif_police = pd.read_csv(url_panier_salade_base + "1730275182")
    effectif_police_2022 = pd.read_csv(url_panier_salade_base + "801679028")
    return effectif_gendarmerie, effectif_police, effectif_police_2022


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Map des compétences territoriales

    La map des compétences territoriales donne la couverture des communes par brigade de gendarmerie ou comissariat de police
    """)
    return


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
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Population par département
    """)
    return


@app.cell
def _(pd):
    # Utilisation des fichiers INSEE directement
    url_population_insee = r"https://www.insee.fr/fr/statistiques/fichier/8290591/ensemble.xlsx"
    # population totale en metropole
    population_metropole = pd.read_excel(url_population_insee, sheet_name="Départements", skiprows=7)
    population_metropole = population_metropole.rename(columns={"Code département": "code_insee"})
    population_metropole = population_metropole.loc[:, ["code_insee", "Population totale"]]
    # population totale en outre mers
    population_outre_mer = pd.read_excel(url_population_insee, sheet_name="Collectivités outre-mer", skiprows=7)
    population_outre_mer = population_outre_mer.rename(columns={"Code collectivité": "code_insee"})
    population_outre_mer = population_outre_mer.loc[:, ["code_insee", "Population totale"]].groupby("code_insee").sum().reset_index()
    # merge dans un dataset
    population_departement = pd.concat([population_metropole, population_outre_mer], ignore_index=True)
    return (population_departement,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Formatage
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Effectifs de la gendarmerie

    Les effectifs de gendarmerie sont donnés par "Compagnie de gendarmerie départementale (CGD)", équivalent au découpage de l'arrondissement (https://www.ccomptes.fr/sites/default/files/2026-02/20260205-S2025-1682-Modele-territorial-gendarmerie-nationale.pdf?utm_source=chatgpt.com#page=12). On n'est pas sur une équivalence 1:1 donc difficile à utiliser. Il existe un découpage par groupement de gendarmerie (équivalent département) ou brigade (équivalent canton)

    Le dataset des compétences territoriales donne la couverture des communes par les brigades mais la correspondance compagnie > brigade n'est pas trouvable de manière systématique, on peut trouver la data pour certains département mais il faudrait une recherche systématique...
    """)
    return


@app.cell
def _(effectif_gendarmerie):
    # Test: on rassemble les effectifs par départements pour recouper avec une carte INSEE
    effectif_gendarmerie_dep = effectif_gendarmerie.rename(columns={"Départements": "code_insee", "Au 31/12/2022": "total_gendarmerie_2022"})
    effectif_gendarmerie_dep = effectif_gendarmerie_dep.groupby("code_insee").apply(
        "sum"
    ).reset_index()
    # Ajout d'une statistique d'évolution en pourcentage
    effectif_gendarmerie_dep["evolution_gendarmerie"] = (
        (
            effectif_gendarmerie_dep["total_gendarmerie_2022"]
            - effectif_gendarmerie_dep["Au 31/12/2011"]
        )
        / effectif_gendarmerie_dep["Au 31/12/2011"]
        * 100
    )
    effectif_gendarmerie_dep = effectif_gendarmerie_dep.loc[:, ["code_insee", "total_gendarmerie_2022", "evolution_gendarmerie"]]
    effectif_gendarmerie_dep
    return (effectif_gendarmerie_dep,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Effectifs de police
    """)
    return


@app.cell
def _(effectif_police_2022):
    # Test: on rassemble les effectifs par départements pour recouper avec une carte INSEE
    effectif_police_dep = effectif_police_2022.rename(columns={"Département": "code_insee", "Total": "total_police_2022"}).drop("Circonscription", axis=1)
    effectif_police_dep = effectif_police_dep.groupby("code_insee").sum()
    effectif_police_dep
    return (effectif_police_dep,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Effectifs totaux
    """)
    return


@app.cell
def _(effectif_gendarmerie_dep, effectif_police_dep, population_departement):
    # on mets ensemble
    effectifs_totaux = effectif_police_dep.merge(effectif_gendarmerie_dep, on="code_insee", how="inner")
    effectifs_totaux["total"] = effectifs_totaux["total_police_2022"] + effectifs_totaux["total_gendarmerie_2022"]

    # normalisation par la population
    effectifs_totaux = effectifs_totaux.merge(
        population_departement, 
        on="code_insee", 
        how="left"
    )
    # Calcul des densités de gendarmerie
    effectifs_totaux["effectif_gendarmerie_norm"] = effectifs_totaux["total_gendarmerie_2022"] / effectifs_totaux["Population totale"] * 1000
    effectifs_totaux["effectif_police_norm"] = effectifs_totaux["total_police_2022"] / effectifs_totaux["Population totale"] * 1000
    effectifs_totaux["effectif_total_norm"] = effectifs_totaux["total"] / effectifs_totaux["Population totale"] * 1000
    effectifs_totaux
    return (effectifs_totaux,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Les visualisations
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Comparaison des effectifs
    """)
    return


@app.cell
def _(effectifs_totaux, plt):
    effectifs_nationaux = effectifs_totaux.loc[:, ["total_police_2022", "total_gendarmerie_2022"]].sum()
    fig_eff_nat, ax_eff_nat = plt.subplots(1, 1)
    pie = ax_eff_nat.pie(effectifs_nationaux, labels=["Police", "Gendarmerie"])
    ax_eff_nat.pie_label(pie, effectifs_nationaux.values)
    ax_eff_nat.set_title("Effectifs 2022")
    plt.show()
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Evolutions
    """)
    return


@app.cell
def _(effectifs_totaux_annuels):
    effectifs_totaux_annuels.loc[:"2020"]
    return


@app.cell
def _(effectif_gendarmerie, effectif_police, pd, plt):
    evol_gendarmerie = effectif_gendarmerie.iloc[:, 2:]
    evol_gendarmerie = evol_gendarmerie.sum()
    evol_gendarmerie = evol_gendarmerie.rename(lambda x: x.split("/")[-1])

    evol_police = effectif_police.iloc[:, 3:]
    evol_police = evol_police.sum()
    evol_police = evol_police.rename(lambda x: x.split("/")[-1])
    evol_police = evol_police.drop("2022") # comptage différent

    effectifs_totaux_annuels = pd.DataFrame([evol_police, evol_gendarmerie], index=["police", "gendarmerie"]).T

    # affichage
    fig_evol, ax_evol = plt.subplots(figsize=(8, 4))
    effectifs_totaux_annuels.loc[:"2020"].plot(kind="bar", stacked=True, ax=ax_evol)
    ax_evol.spines['top'].set_visible(False)
    ax_evol.spines['right'].set_visible(False)
    ax_evol.set_ylabel('Effectif national')
    ax_evol.legend(bbox_to_anchor=(1.03, 0.6))
    plt.show()
    return (effectifs_totaux_annuels,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Cartes
    """)
    return


@app.cell
def _(pynsee):
    pynsee.get_geodata("ADMINEXPRESS-COG-CARTO-PE.LATEST:region")
    return


@app.cell
def _(effectifs_totaux, math, pynsee):
    # On récupère la carte des départements LATEST (il y a un bug entre 2022 et transform_oversee) et on merge avec les effectifs et la population par département
    mapdep = pynsee.get_geodata("ADMINEXPRESS-COG.LATEST:departement").to_crs(epsg=3857)

    # Ajout des effectifs
    mapdep = mapdep.merge(
        effectifs_totaux,
        on="code_insee",
        how="left",
        validate="1:1",
    )

    # visualisation des outre mers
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
    # Visualisation des effectifs de gendarmerie par département
    _fig, axes = plt.subplots(3, 2, figsize=[20, 30])
    axes = axes.ravel()

    for i, eff_type in enumerate(["total_gendarmerie_2022", "effectif_gendarmerie_norm", "total_police_2022", "effectif_police_norm", "total", "effectif_total_norm"]):
        mapdep.fillna(0).plot(
            color=".95", ax=axes[i]
        )  # fond de map gris pour les départements sans data
        mapdep.plot(
            column=eff_type,
            cmap=cm.Oranges,
            legend=True,
            ax=axes[i],
            legend_kwds={
                "fraction": 0.02,
                "pad": 0.004,
                "label": "unités/habitant" if eff_type.endswith("_norm") else "unités",
            },
        )
        axes[i].set_axis_off()
        axes[i].set(title=eff_type)
    plt.show()
    return


@app.cell
def _(cm, mapdep, plt):
    # Visualisation de l'évolution des effectifs par département
    _fig_evo, ax_evo = plt.subplots(1, 1, figsize=[10, 10])
    mapdep.fillna(0).plot(
        color="black", ax=ax_evo
    )  # fond de map noir pour les départements sans data
    mapdep.plot(
        column="evolution_gendarmerie",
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
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Questions/remarques
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Remarques:
    - Les effectifs de police nationales pèsent beaucoup plus que ceux de la gendarmerie

    Questions:
    - Est-ce que le découpage départemental est pertinent pour ces effectifs?
    - Est-ce que la carte d'évolution est intéréssante?
    - Comment rendre visuel un outlier comme Mayotte?
    - Comment on montre Paris, qui n'a que la garde républicaine et n'est pas comptabilisé ici
    - Est-ce qu'on ne veut pas plutôt comparer police et gendardmerie directement => comparaison taille des effectifs vs comparaison surface du territoire couvert?

    Todo:
    - Montrer différences de territoires couverts
    - Montrer moyens financiers respectifs
    """)
    return


if __name__ == "__main__":
    app.run()
