import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium")


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Ce notebook analyse les personnes immigrés, il comprend également les personnes ayant obtenu la nationalité.

    sources :
    https://ec.europa.eu/eurostat/databrowser/product/page/migr_pop3ctb__custom_24605147

    https://ec.europa.eu/eurostat/statistics-explained/index.php?title=EU_population_diversity_by_citizenship_and_country_of_birth&etrans=fr#Data_sources


    https://ec.europa.eu/eurostat/cache/metadata/en/demo_pop_esms.htm
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    <h2 style='color:red'> <br> 1 - NOMBRE DE PERSONNES IMMIGRE PAR PAYS </h2>
    """)
    return


@app.cell
def _():
    import marimo as mo
    import pandas as pd

    chemin = "notebooks/immigration/data_propres/Eurostat_population_nee_etranger.xlsx"
    chemin_pop = "notebooks/immigration/data_propres/Eurostat_population_totale.xlsx"

    nes_etranger = pd.read_excel(chemin, sheet_name="S01_T_TousAges")
    population = pd.read_excel(chemin_pop, sheet_name="S01_T_TousAges")

    nes_etranger.head()
    return chemin, mo, nes_etranger, pd, population


@app.cell
def _(mo):
    curseur_annee = mo.ui.slider(
        start=2009,
        stop=2025,
        step=1,
        value=2025,
        label="Année",
        show_value=True,
    )
    curseur_annee

    return (curseur_annee,)


@app.cell
def _(curseur_annee):
    annee = curseur_annee.value
    return (annee,)


@app.cell
def _(annee, nes_etranger, population):
    nes = nes_etranger[["code_geo", "pays", annee]].rename(columns={annee: "nes_etranger"})
    pop_annee = population[["code_geo", annee]].rename(columns={annee: "population"})

    parts = nes.merge(pop_annee, on="code_geo")
    parts["part_pct"] = (parts["nes_etranger"] / parts["population"] * 100).round(1)
    parts = parts.dropna().sort_values("part_pct", ascending=False)
    parts
    return (parts,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    <h2 style='color:red'> <br> 2 - PART DE LA POPULATION IMMIGRE AU FIL DU TEMPS </br></h2>
    """)
    return


@app.cell
def _():
    import plotly.express as px

    return (px,)


@app.cell
def _(parts):
    parts_graph = parts.copy()
    parts_graph["groupe"] = "Autres pays"
    parts_graph.loc[parts_graph["code_geo"] == "FR", "groupe"] = "France"
    parts_graph.loc[parts_graph["code_geo"] == "EU27_2020", "groupe"] = "Moyenne UE27"
    return (parts_graph,)


@app.cell
def _(annee, parts_graph, px):
    fig_parts = px.bar(
        parts_graph,
        x="part_pct",
        y="pays",
        orientation="h",
        color="groupe",
        color_discrete_map={"France": "#1F3864", "Moyenne UE27": "#E07B39", "Autres pays": "#B0B7C3"},
        text="part_pct",
        title=f"Part de la population née à l'étranger en {annee}",
        labels={"part_pct": "% de la population totale", "pays": "", "groupe": ""},
        height=850,
    )
    fig_parts.update_layout(yaxis={"categoryorder": "total ascending"})
    fig_parts
    return


@app.cell
def _(nes_etranger, population):
    annees_analyse = list(range(2009, 2026))

    nes_idx = nes_etranger.set_index(["code_geo", "pays"])[annees_analyse]
    pop_idx = population.set_index(["code_geo", "pays"])[annees_analyse]

    parts_toutes = (nes_idx / pop_idx * 100).round(1)
    parts_toutes
    return annees_analyse, nes_idx, parts_toutes


@app.cell
def _(mo):
    curseur_periode = mo.ui.range_slider(
        start=2009,
        stop=2025,
        step=1,
        value=[2015, 2025],
        label="Période",
        show_value=True,
    )
    curseur_periode
    return (curseur_periode,)


@app.cell
def _(curseur_periode):
    debut, fin = curseur_periode.value
    return debut, fin


@app.cell
def _(debut, fin, parts_toutes):
    evolution = parts_toutes[[debut, fin]].dropna()
    evolution.columns = ["part_debut", "part_fin"]
    evolution["ecart_points"] = (evolution["part_fin"] - evolution["part_debut"]).round(1)
    evolution = evolution.sort_values("ecart_points", ascending=False)
    evolution
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    <h2 style='color:red'> 3 - POPULATION IMMIGRE PAR TRANCHE D'AGE </h2>
    """)
    return


@app.cell
def _(annees_analyse, chemin, pd):
    moins15 = pd.read_excel(chemin, sheet_name="S13_T_moins15").set_index(["code_geo", "pays"])[annees_analyse]
    age_15_64 = pd.read_excel(chemin, sheet_name="S19_T_15-64").set_index(["code_geo", "pays"])[annees_analyse]
    plus65 = pd.read_excel(chemin, sheet_name="S52_T_65plus").set_index(["code_geo", "pays"])[annees_analyse]
    return age_15_64, moins15, plus65


@app.cell
def _(age_15_64, annee, moins15, nes_idx, pd, plus65):
    profil_age = pd.DataFrame({
        "pct_moins_15": moins15[annee] / nes_idx[annee] * 100,
        "pct_15_64": age_15_64[annee] / nes_idx[annee] * 100,
        "pct_65_plus": plus65[annee] / nes_idx[annee] * 100,
    }).round(1).dropna().sort_values("pct_65_plus", ascending=False)
    profil_age
    return


@app.cell
def _():
    return


if __name__ == "__main__":
    app.run()
