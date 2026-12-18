import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo
    import pandas as pd
    import geopandas as gpd
    import matplotlib.pyplot as plt
    import requests
    from io import BytesIO
    from pywaffle import Waffle

    return BytesIO, Waffle, gpd, mo, pd, plt, requests


@app.cell
def _():
    # Data utilisées
    url_pop_immi_dep = "https://www.insee.fr/fr/statistiques/fichier/6793282/IMMFRA23-F30.xlsx"
    url_ens_pop_fr = "https://www.insee.fr/fr/statistiques/fichier/7739582/ensemble.xlsx"
    url_map_dep = "https://raw.githubusercontent.com/gregoiredavid/france-geojson/master/departements-version-simplifiee.geojson"
    return url_ens_pop_fr, url_map_dep, url_pop_immi_dep


@app.cell
def _(BytesIO, pd, requests):
    # Methodes
    def load_excel(url):
            """Télécharge un fichier Excel et le garde en mémoire (rien n'est écrit sur le disque)."""
            response = requests.get(url, timeout=30, headers={"User-Agent": "Mozilla/5.0"})
            response.raise_for_status()
            return BytesIO(response.content)

    def read_data (file, sheet, header, footer, col, name):
        df = pd.read_excel(file, sheet_name=sheet, header=header, skipfooter=footer, usecols=col)
        df.columns = ["dep_code", "dep_name", name]
        df.dep_name = df.dep_name.str.strip()
        df[name]= pd.to_numeric(df[name], errors="coerce")
        return df

    def calcul_part_to_nb (df, new_col, col_part1, col_part2, nb_tot) :
        df = df.copy()
        nb1 = (df[col_part1] / 100 * df[nb_tot]).round()
        nb2 = (df[col_part2] / 100 * df[nb_tot]).round()
        df[new_col] = nb1.add(nb2, fill_value=0) 
        return df.drop(columns=[col_part1, col_part2])

    def create_points (df, col, pas):
        return df.sample_points(size=(df[col] / pas.value).astype(int), rng=42).explode(index_parts=False)

    return calcul_part_to_nb, create_points, load_excel, read_data


@app.cell
def _(load_excel, url_ens_pop_fr, url_pop_immi_dep):
    # Chargement des fichiers 
    file_pop_immi_dep = load_excel(url_pop_immi_dep)
    file_ens_pop_fr = load_excel(url_ens_pop_fr)
    return file_ens_pop_fr, file_pop_immi_dep


@app.cell
def _(file_ens_pop_fr, file_pop_immi_dep, gpd, read_data, url_map_dep):
    # Tableaux intermediaires + merges
    immi_dep = read_data(file_pop_immi_dep, "Figure 1", 2, 0, None, "part_immigres")
    desc_immi_dep = read_data(file_pop_immi_dep, "Figure 2", 2, 0, None, "part_descendants_immigres")
    pop_tot = read_data(file_ens_pop_fr, "Départements", 7, 0, ["Code département", "Nom du département", "Population municipale"], "nb_pop_municipale")
    geo_map_dep = (gpd.read_file(url_map_dep)
        .rename(columns={"code" :"dep_code", "nom": "dep_name"})
        .to_crs(2154)  # Lambert-93 
                  )

    lien_immi = (
        geo_map_dep
            .merge(pop_tot.drop(columns="dep_name"), on = "dep_code")
            .merge(immi_dep.drop(columns="dep_name"), on = "dep_code")
            .merge(desc_immi_dep.drop(columns="dep_name"), on = "dep_code")
    )
    return immi_dep, lien_immi


@app.cell
def _(immi_dep, pd):
    tot_immi = immi_dep.set_index("dep_code")
    tot_immi = tot_immi.loc["France hors Mayotte ", "part_immigres"]
    tot_immi_test = pd.DataFrame({"part": [tot_immi]})
    tot_immi_test
    return


@app.cell
def _(calcul_part_to_nb, lien_immi):
    # Tableau Final
    lien_immi_dep = calcul_part_to_nb(lien_immi, "nb_lien_immigres", "part_immigres", "part_descendants_immigres", "nb_pop_municipale")
    lien_immi_dep["nb_pop_reste"] = lien_immi_dep.nb_pop_municipale - lien_immi_dep.nb_lien_immigres
    lien_immi_dep
    return (lien_immi_dep,)


@app.cell
def _(mo):
    pas = mo.ui.slider(1000, 20000, step=1000, value=3000, label="Personne par point")
    return (pas,)


@app.cell
def _(create_points, lien_immi_dep, mo, pas):
    #Calcul des points à representer et légende
    pt_lien_immi = create_points(lien_immi_dep, "nb_lien_immigres", pas)
    pt_reste_pop = create_points(lien_immi_dep, "nb_pop_reste", pas)

    titre_carte = "La population vivant en France et son lien à l'immigration"
    sources = ["Insee, estimations de population 2020-2021", "Insee, Recensement de la population 2021"]

    legende = mo.md(f"""
    1 point = {pas.value:,} personnes

    <span style="color:#184e77; font-size:20px;">●</span> Immigrés et descendants d'immigrés  
    <span style="color:#d9ed92; font-size:20px;">●</span> Reste de la population  

    """.replace(",", " "))
    return legende, pt_lien_immi, pt_reste_pop, sources, titre_carte


@app.cell
def _(
    legende,
    lien_immi_dep,
    mo,
    pas,
    plt,
    pt_lien_immi,
    pt_reste_pop,
    sources,
    titre_carte,
):
    # Carte
    fig, ax = plt.subplots(figsize=(6.8, 6.8))

    lien_immi_dep.boundary.plot(ax=ax, color="#c2c2c2", linewidth=0.4)

    pt_reste_pop.plot(ax=ax, color="#d9ed92", markersize=0.5, alpha=0.7)
    pt_lien_immi.plot(ax=ax, color="#184e77", markersize=0.5, alpha=0.7)

    fig.text(0.5, 0.89, titre_carte, horizontalalignment='center', fontsize=12)
    fig.text(0.05, 0.1, "Sources :\n" + "\n".join(sources),
             fontsize=8, color="#777777", ha="left", va="bottom")

    ax.set_axis_off()

    mo.hstack([fig, mo.vstack([pas, legende])], justify="start", align="center")
    return


@app.cell
def _(Waffle, plt):
    # Waffle Chart // BROUILLON PAS DE VRAI DONNEES 

    # create simple dummy data
    data = {'immi': 10, 'desc_immi': 11, '3_gen': 10, 'married':8, 'reste_pop': 61}

    # Basic waffle
    plt.figure(
        FigureClass=Waffle,
        rows=1,
        columns=10,
        values=data,
        colors=["#184e77", "#1a759f", "#34a0a4", '#76c893', "#d9ed92"],
        legend={'loc': 'upper left', 'bbox_to_anchor': (1.05, 1)},
    )
    plt.show()
    return


if __name__ == "__main__":
    app.run()
