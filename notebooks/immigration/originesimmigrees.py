import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium")


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Analyse des origines des personnes immigrés dasn les pays d'europe basée sur les données EUROSTAT.
    """)
    return


@app.cell
def _():
    import altair as alt
    import marimo as mo
    import pandas as pd

    df = pd.read_csv(
        mo.notebook_dir() / "data_brute" / "migr_imm1ctz__custom_25480324_linear.csv",
        usecols=["citizen", "geo", "TIME_PERIOD", "OBS_VALUE", "OBS_FLAG"],
    )
    df.columns = ["nationalite", "pays", "annee", "effectif", "flag"]
    df.head()
    return alt, df, mo


@app.cell
def _(df, mo):
    choix_pays = mo.ui.dropdown(sorted(df["pays"].unique()), value="France", label="Pays")
    choix_annee = mo.ui.slider(1998, 2024, value=2024, label="Année", show_value=True)
    mo.hstack([choix_pays, choix_annee], justify="start")
    return choix_annee, choix_pays


@app.cell
def _(alt, choix_pays, df):
    total = df[(df["pays"] == choix_pays.value) & (df["nationalite"] == "Total")]
    alt.Chart(total).mark_line(point=True).encode(
        x="annee:O", y="effectif:Q", tooltip=["annee", "effectif", "flag"]
    ).properties(title=f"Entrées totales : {choix_pays.value}")
    return


@app.cell
def _(alt, choix_pays, df):
    noms = {
        "Reporting country": "Nationaux",
        "EU27 countries (from 2020) except reporting country": "UE27",
        "Non-EU27 countries (from 2020) nor reporting country": "Hors UE27",
    }
    groupes = df[(df["pays"] == choix_pays.value) & (df["annee"] >= 2020)].copy()
    groupes["groupe"] = groupes["nationalite"].map(noms)
    groupes = groupes.dropna(subset=["groupe"])
    alt.Chart(groupes).mark_bar().encode(
        x="annee:O", y="effectif:Q", color="groupe:N", tooltip=["annee", "groupe", "effectif"]
    ).properties(title=f"Nationaux, UE, hors UE : {choix_pays.value}")
    return


@app.cell
def _(alt, choix_annee, choix_pays, df):
    agregats = (
        r"countries|European|^(?:Total|Reporting country|Foreign country and stateless"
        r"|Stateless|Unknown|Others|Recognised non-citizens|Soviet Union|Yugoslavia|Czechoslovakia"
        r"|Africa|America|Asia|Europe\*|Oceania|Caribbean|Melanesia|Micronesia|Polynesia"
        r"|Australia and New Zealand|South America|South-Eastern Asia"
        r"|(?:Central|Eastern|Northern|Southern|Western) (?:Africa|America|Asia))$"
    )
    top10 = df[
        (df["pays"] == choix_pays.value)
        & (df["annee"] == choix_annee.value)
        & (df["nationalite"] != choix_pays.value)
        & ~df["nationalite"].str.contains(agregats)
    ].nlargest(10, "effectif")
    alt.Chart(top10).mark_bar().encode(
        x="effectif:Q", y=alt.Y("nationalite:N", sort="-x"), tooltip=["nationalite", "effectif"]
    ).properties(title=f"Top 10 des nationalités : {choix_pays.value}, {choix_annee.value}")
    return


if __name__ == "__main__":
    app.run()
