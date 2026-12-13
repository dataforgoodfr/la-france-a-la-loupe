import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium")


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    <h1>NATIONALITE ACQUISE EXCLUS DANS LES CHIFFRES ! </h1>
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Ce notebook analyse les personnes immigrés, ces <br>chiffres exclus les personne ayant obtenu la nationalité <br>

    sources :
    https://ec.europa.eu/eurostat/databrowser/product/page/migr_pop3ctb__custom_24605147

    https://ec.europa.eu/eurostat/statistics-explained/index.php?title=EU_population_diversity_by_citizenship_and_country_of_birth&etrans=fr#Data_sources


    https://ec.europa.eu/eurostat/cache/metadata/en/demo_pop_esms.htm
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
    <h2 style='color:red'> <br> 1 - NOMBRE DE PERSONNES IMMIGRE PAR PAYS </h2>
    """)
    return


@app.cell
def _():
    import marimo as mo
    import pandas as pd

    chemin = "notebooks/immigration/data_propres/Eurostat_population_immigre_personne_nat_acquise_exclu.xlsx"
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


@app.cell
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


@app.cell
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
    return (profil_age,)


@app.cell
def _(profil_age):
    profil_age.sum(axis=1).describe()
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    <h2 style='color:red'> 4 - Répartition par sexe </h2>
    """)
    return


@app.cell
def _(annees_analyse, chemin, pd):
    femmes = pd.read_excel(chemin, sheet_name="S03_F_TousAges").set_index(["code_geo", "pays"])[annees_analyse]
    return (femmes,)


@app.cell
def _(annee, femmes, nes_idx):
    part_femmes = (
        (femmes[annee] / nes_idx[annee] * 100)
        .round(1)
        .dropna()
        .rename("part_femmes")
        .reset_index()
    )
    part_femmes["groupe"] = "Autres pays"
    part_femmes.loc[part_femmes["code_geo"] == "FR", "groupe"] = "France"
    part_femmes.loc[part_femmes["code_geo"] == "EU27_2020", "groupe"] = "Moyenne UE27"
    part_femmes.sort_values("part_femmes")
    return (part_femmes,)


@app.cell
def _(annee, curseur_annee, mo, part_femmes, px):
    fig_femmes = px.bar(
        part_femmes.sort_values("part_femmes"),
        x="part_femmes",
        y="pays",
        orientation="h",
        color="groupe",
        color_discrete_map={"France": "#1F3864", "Moyenne UE27": "#E07B39", "Autres pays": "#B0B7C3"},
        text="part_femmes",
        range_x=[30, 65],
        title=f"Part de femmes parmi la population née à l'étranger en {annee}",
        labels={"part_femmes": "% de femmes", "pays": "", "groupe": ""},
        height=850,
    )
    fig_femmes.add_vline(x=50, line_dash="dash", line_color="black")
    mo.vstack([curseur_annee, fig_femmes])
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
 
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    <h2 style='color:red'> 5 - Répartition par tranche d'age </h2>
    """)
    return


@app.cell
def _(annees_analyse, chemin, pd):
    ordre_ages = [
        "Moins de 5 ans", "5 à 9 ans", "10 à 14 ans", "15 à 19 ans", "20 à 24 ans",
        "25 à 29 ans", "30 à 34 ans", "35 à 39 ans", "40 à 44 ans", "45 à 49 ans",
        "50 à 54 ans", "55 à 59 ans", "60 à 64 ans", "65 à 69 ans", "70 à 74 ans",
        "75 à 79 ans", "80 à 84 ans", "85 ans ou plus",
    ]

    sommaire = pd.read_excel(chemin, sheet_name="Sommaire", header=6)


    def lire_tranches(sexe):
        onglets = sommaire[(sommaire["sexe"] == sexe) & (sommaire["classe d'âge"].isin(ordre_ages))]
        return {
            ligne["classe d'âge"]: pd.read_excel(chemin, sheet_name=ligne["onglet"]).set_index(["code_geo", "pays"])[annees_analyse]
            for _, ligne in onglets.iterrows()
        }


    tr_total = lire_tranches("Total")
    return ordre_ages, tr_total


@app.cell
def _(annee, ordre_ages, pd, tr_total):
    tranches = pd.DataFrame({age: tr_total[age][annee] for age in ordre_ages})

    groupes_ages = {
        "Moins de 15 ans": ordre_ages[0:3],
        "15-29 ans": ordre_ages[3:6],
        "30-44 ans": ordre_ages[6:9],
        "45-64 ans": ordre_ages[9:13],
        "65 ans et plus": ordre_ages[13:18],
    }
    ordre_groupes = list(groupes_ages)

    groupes = pd.DataFrame({
        nom: tranches[liste].sum(axis=1, min_count=len(liste))
        for nom, liste in groupes_ages.items()
    })
    groupes_pct = groupes.div(groupes.sum(axis=1), axis=0).mul(100).round(1)
    groupes_pct
    return groupes_pct, ordre_groupes


@app.cell
def _(mo, nes_idx):
    liste_pays = sorted(
        p for p in nes_idx.index.get_level_values("pays") if not p.startswith("Union européenne")
    )
    choix_pays = mo.ui.dropdown(options=liste_pays, value="France", label="Pays")
    choix_pays
    return (choix_pays,)


@app.cell
def _(choix_pays):
    pays_choisi = choix_pays.value
    return


@app.cell
def _(annee, choix_pays, curseur_annee, groupes_pct, mo, ordre_groupes, px):
    comparaison = (
        groupes_pct.reset_index()
        .query("pays == @pays_choisi or code_geo == 'EU27_2020'")
        .melt(id_vars=["code_geo", "pays"], var_name="tranche", value_name="part_pct")
    )

    fig_tranches = px.bar(
        comparaison,
        x="tranche",
        y="part_pct",
        color="pays",
        barmode="group",
        text="part_pct",
        category_orders={"tranche": ordre_groupes},
        title=f"Répartition par tranche d'âge des personnes nées à l'étranger en {annee}",
        labels={"part_pct": "% des personnes nées à l'étranger", "tranche": "", "pays": ""},
        height=500,
    )
    mo.vstack([mo.hstack([choix_pays, curseur_annee]), fig_tranches])
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    <h2 style="color:red"> 6 - CARTOGRAPHIE </h2>
    """)
    return


@app.cell
def _():
    import plotly.graph_objects as go

    return


@app.cell
def _():
    codes_iso = {
        "AT": "AUT", "BE": "BEL", "BG": "BGR", "CH": "CHE", "CY": "CYP", "CZ": "CZE",
        "DE": "DEU", "DK": "DNK", "EE": "EST", "EL": "GRC", "ES": "ESP", "FI": "FIN",
        "FR": "FRA", "HR": "HRV", "HU": "HUN", "IE": "IRL", "IS": "ISL", "IT": "ITA",
        "LI": "LIE", "LT": "LTU", "LU": "LUX", "LV": "LVA", "MT": "MLT", "NL": "NLD",
        "NO": "NOR", "PL": "POL", "PT": "PRT", "RO": "ROU", "SE": "SWE", "SI": "SVN",
        "SK": "SVK", "TR": "TUR", "UK": "GBR",
    }
    return (codes_iso,)


@app.cell
def _(codes_iso, nes_etranger, parts):
    pays_liste = nes_etranger[["code_geo", "pays"]]
    pays_liste = pays_liste[pays_liste["code_geo"] != "EU27_2020"]

    carte_df = pays_liste.merge(parts[["code_geo", "nes_etranger", "part_pct"]], on="code_geo", how="left")
    carte_df["iso3"] = carte_df["code_geo"].map(codes_iso)

    avec_donnees = carte_df.dropna(subset=["part_pct"])
    sans_donnees = carte_df[carte_df["part_pct"].isna()]
    carte_df
    return (carte_df,)


@app.cell
def _(annee, carte_df, curseur_annee, mo, px):
    fig_carte = px.choropleth(
        carte_df,
        locations="iso3",
        color="part_pct",
        hover_name="pays",
        hover_data={"iso3": False, "part_pct": ":.1f", "nes_etranger": ":,.0f"},
        scope="europe",
        color_continuous_scale="Blues",
        range_color=[0, 35],
        labels={
            "part_pct": "Part de la population (%)",
            "nes_etranger": "Personnes nées à l'étranger",
        },
        title=f"Population née à l'étranger en {annee}",
        height=650,
    )
    fig_carte.update_geos(showcountries=True, countrycolor="white", showland=True, landcolor="#E5E5E5", showframe=False)
    fig_carte.update_layout(margin=dict(l=0, r=0, t=50, b=0), separators=", ")
    mo.vstack([curseur_annee, fig_carte])
    return


@app.cell
def _():
    return


if __name__ == "__main__":
    app.run()
