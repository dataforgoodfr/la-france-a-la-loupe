import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium")


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Sources des données ONU, les chiffres comprennents également les personnes étranger ayant obtenu la nationalité.
    """)
    return


@app.cell
def _():
    import altair as alt
    import marimo as mo
    import pandas as pd

    return alt, mo, pd


@app.cell
def _(mo, pd):
    annees_onu = [1990, 1995, 2000, 2005, 2010, 2015, 2020, 2024]

    _brut = pd.read_excel(
        mo.notebook_dir() / "data_brute" / "undesa_pd_2024_ims_stock_by_sex_destination_and_origin (1).xlsx",
        sheet_name="Table 1",
        skiprows=11,
        header=None,
        usecols="B,E:O",
        names=["pays", "code_pays", "origine", "code_origine", *annees_onu],
    )
    onu = _brut.melt(
        id_vars=["pays", "code_pays", "origine", "code_origine"],
        var_name="annee",
        value_name="effectif",
    )
    onu["annee"] = onu["annee"].astype(int)
    onu["effectif"] = pd.to_numeric(onu["effectif"], errors="coerce")
    for _col in ["pays", "origine"]:
        onu[_col] = onu[_col].str.strip().str.rstrip("*")

    onu = onu[onu["code_pays"] < 900]
    onu.head()
    return annees_onu, onu


@app.cell
def _(annees_onu, mo, onu):
    choix_pays_onu = mo.ui.dropdown(sorted(onu["pays"].unique()), value="France", label="Pays")
    choix_annee_onu = mo.ui.slider(steps=annees_onu, value=2024, label="Année", show_value=True)
    mo.hstack([choix_pays_onu, choix_annee_onu], justify="start")
    return choix_annee_onu, choix_pays_onu


@app.cell
def _(alt, annees_onu, choix_pays_onu, onu):
    total_onu = onu[(onu["pays"] == choix_pays_onu.value) & (onu["origine"] == "World")]
    alt.Chart(total_onu).mark_line(point=True).encode(
        x=alt.X("annee:Q", axis=alt.Axis(format="d", values=annees_onu)),
        y="effectif:Q",
        tooltip=["annee", "effectif"],
    ).properties(title=f"Personnes nées à l'étranger : {choix_pays_onu.value}")
    return


@app.cell
def _(alt, choix_pays_onu, onu):
    continents = {
        903: "Afrique",
        904: "Amérique latine et Caraïbes",
        905: "Amérique du Nord",
        908: "Europe",
        909: "Océanie",
        935: "Asie",
        2003: "Origine non précisée",
    }
    par_continent = onu[
        (onu["pays"] == choix_pays_onu.value) & onu["code_origine"].isin(continents)
    ].copy()
    par_continent["continent"] = par_continent["code_origine"].map(continents)
    alt.Chart(par_continent).mark_bar().encode(
        x="annee:O", y="effectif:Q", color="continent:N", tooltip=["annee", "continent", "effectif"]
    ).properties(title=f"Continent de naissance : {choix_pays_onu.value}")
    return


@app.cell
def _(alt, choix_annee_onu, choix_pays_onu, onu):
    top10_onu = onu[
        (onu["pays"] == choix_pays_onu.value)
        & (onu["annee"] == choix_annee_onu.value)
        & (onu["code_origine"] < 900)
    ].nlargest(10, "effectif")
    alt.Chart(top10_onu).mark_bar().encode(
        x="effectif:Q", y=alt.Y("origine:N", sort="-x"), tooltip=["origine", "effectif"]
    ).properties(title=f"Top 10 des pays de naissance : {choix_pays_onu.value}, {choix_annee_onu.value}")
    return


if __name__ == "__main__":
    app.run()
