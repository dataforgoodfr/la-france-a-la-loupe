import marimo

__generated_with = "0.25.2"
app = marimo.App()


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Observation du nombre de diplomé dans le supérieur et le salaire des employé après le niveau d'étude

    Après avoir observer l'augmentation notable du nombre de bachelier. Il y a donc plus d'étudiant dans les filière supérieurs. Voyons comment ces bacheliers sont ensuite répartis.

    Ensuite nous regarderons à partir du niveau d'étude, quels sont les salaires obtenus et tenterons de répondre à la question sutei: Est-ce qu'il y a une course au diplome motivée par le salaire ?

    Données:

    Supérieur: https://www.insee.fr/fr/statistiques/8305504?sommaire=8306008

    Salaire: https://www.insee.fr/fr/statistiques/8305524?sommaire=8306008 [Moyenne 2021 - 2023]


    A ajouter:

    - Equivalence de diplome pour réorientation (plus facile)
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
    if "superieur.xlsx" not in os.listdir("./"):
        response = requests.get(
            "https://www.insee.fr/fr/statistiques/fichier/8305504/BFE2025-F3.xlsx"
        )
        with open("superieur.xlsx", "wb") as f:
            f.write(response.content)

    if "salaire.xlsx" not in os.listdir("./"):
        response = requests.get(
            "https://www.insee.fr/fr/statistiques/fichier/8305524/BFE2025-F13.xlsx"
        )
        with open("salaire.xlsx", "wb") as f:
            f.write(response.content)


@app.cell
def _(pd):
    PATH_DIPLOME = "./superieur.xlsx"
    # PATH_SALAIRE = "./salaire.xlsx"

    df_diplome = pd.read_excel(PATH_DIPLOME, header=2, skipfooter=7)
    # df_salaire = pd.read_excel(PATH_SALAIRE, header=2, skipfooter=4)
    return (df_diplome,)


@app.cell
def _(df_diplome, pd):
    df1 = df_diplome.apply(pd.to_numeric, errors="coerce").fillna(0)
    return (df1,)


@app.cell
def _(df_diplome):
    x_diplome = df_diplome.columns[1:]
    diplomes_list = df_diplome["Diplôme"]
    return diplomes_list, x_diplome


@app.cell
def _(df1, df_diplome, diplomes_list, np, plt, x_diplome):
    n_lines = len(df_diplome) - 1
    colors = plt.cm.turbo(np.linspace(0, 1, n_lines))
    plt.figure(figsize=(20, 20))
    for k in range(n_lines):
        plt.plot(
            x_diplome,
            df1.iloc[k, 1:],
            label=diplomes_list[k],
            color=colors[k],
            linewidth=2,
        )
    plt.legend(bbox_to_anchor=(1.02, 1), loc="upper left", ncol=1)
    plt.tight_layout()
    plt.legend()
    plt.show()


@app.cell
def _():
    return


if __name__ == "__main__":
    app.run()
