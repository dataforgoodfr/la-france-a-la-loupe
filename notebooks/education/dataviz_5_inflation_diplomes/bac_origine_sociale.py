import marimo

__generated_with = "0.25.2"
app = marimo.App()


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Analyse du nombre/proportion de bachelier en fonction de l'origine sociale

    Objectif:

    Montrer que l'augmentation du nombre de bachelier ne se traduit pas directement sur toute les classes sociale => Ce n'est pas le même bac suivant l'origine sociale.


    Idée de viz:

    ![alt text](image.png)


    Dataset:

    https://data.education.gouv.fr/explore/assets/fr-en-reussite-au-baccalaureat-origine-sociale/view/?page=1
    """)


@app.cell
def _():
    import os

    import matplotlib.pyplot as plt
    import numpy as np
    import pandas as pd
    import requests

    return np, os, pd, plt, requests


@app.cell
def _(os, requests):
    if "bac_origine_sociale.xlsx" not in os.listdir("./"):
        response = requests.get(
            "https://data.education.gouv.fr/api/explore/v2.1/catalog/datasets/fr-en-reussite-au-baccalaureat-origine-sociale/exports/xlsx/?lang=fr&timezone=Europe%2FParis&use_labels=true"
        )
        with open("bac_origine_sociale.xlsx", "wb") as f:
            f.write(response.content)


@app.cell
def _(pd):
    PATH_DATA = "./bac_origine_sociale.xlsx"
    df = pd.read_excel(PATH_DATA)
    df = df.sort_values(by="Année", ascending=True)

    return (df,)


@app.cell
def _(df):
    annee = df["Année"].unique()
    sociaux = df["Origine sociale"].unique()
    cols_bac = [
        "Nombre d'admis au baccalaureat général",
        "Nombre d'admis au baccalauréat technologique",
        "Nombre d'admis au baccalauréat professionnel",
    ]

    print(annee)
    print("---" * 50)
    print(sociaux)
    return annee, cols_bac, sociaux


@app.cell
def _(annee, df):
    annee_fixe = annee[-2]
    df_annee_fixe = df[df["Année"] == annee_fixe]
    return (df_annee_fixe,)


@app.cell
def _(cols_bac, df_annee_fixe, np, plt, sociaux):
    _, ax = plt.subplots(figsize=(7, 4.5))
    bottom = np.zeros(3)
    for i, origine in enumerate(sociaux):
        if origine != "Ensemble":
            table_prop = (
                df_annee_fixe[df_annee_fixe["Origine sociale"] == origine][cols_bac]
                / df_annee_fixe[df_annee_fixe["Origine sociale"] == "Ensemble"][
                    "Nombre d'admis au baccalauréat"
                ].to_numpy()[0]
            )
            values = table_prop.to_numpy()[0]
            ax.bar(
                ["Bac gen", "Bac techno", "Bac pro"],
                values,
                bottom=bottom,
                label=origine,
            )
            bottom += values  # the next series starts where this one ends
            print(f"{origine:<10} bottom after stacking: {bottom}")

    ax.set_ylabel("Proportion de bachelier")
    ax.legend(loc="upper left")
    plt.tight_layout()
    plt.savefig("./test.png")


if __name__ == "__main__":
    app.run()
