import marimo

__generated_with = "0.25.2"
app = marimo.App()


@app.cell
def _():
    import datetime

    import marimo as mo
    import matplotlib.pyplot as plt
    import pandas as pd
    import numpy as np

    return mo, np, pd, plt


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    API du ministère de l'éducation nationale
    """)
    return


@app.cell
def _():
    # https://www.data.gouv.fr/dataservices/explore-api-v2-75
    API_URL = "https://data.education.gouv.fr/api/explore/v2.1/"
    return (API_URL,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Fonction pour extraire en parquet de la donnée à partir d'un dataset_id
    """)
    return


@app.cell
def _(API_URL, pd):
    def get_dataset_parquet(dataset_id: str):
        url = API_URL + f"catalog/datasets/{dataset_id}/exports/parquet"
        try:
            df = pd.read_parquet(url)
            return df
        except pd.errors.Pandas4Warning:
            print("There was an error")

    return (get_dataset_parquet,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    On récupère le dataset de la propotion de bachier
    """)
    return


@app.cell
def _():
    # https://data.education.gouv.fr/explore/assets/fr-en-proportion-de-bacheliers-dans-une-generation/
    DATASET_ID = "fr-en-proportion-de-bacheliers-dans-une-generation"
    return (DATASET_ID,)


@app.cell
def _(DATASET_ID, get_dataset_parquet):
    df = get_dataset_parquet(DATASET_ID)
    return (df,)


@app.cell
def _(df):
    df.info()
    return


@app.cell
def _(df):
    df.head()
    return


@app.cell
def _(df):
    df[
        (df["perimetre_geo"].isin(["France hors DROM", "France hors Mayotte"]))
        &
        (df["serie"] == "Tous baccalauréats")].sort_values(by="annee")
    return


@app.cell
def _(df):
    df["perimetre_geo"].unique()
    return


@app.cell
def _(df):
    df["caracteristique"].unique()
    return


@app.cell
def _(df):
    df[df["caracteristique"] == "données provisoires"]
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Filtrage par colonne
        - On veut le pourcentage par génération
        - On prend uniquement les données définitives (sinon il y a des doublons de séries ex. pour l'année 1971 il y aura deux fois le bac général, ...)
    """)
    return


@app.cell
def _(df):
    COLS = ["annee", "pourcentage_de_bacheliers_dans_une_generation", "serie"]
    df2 = df[df["caracteristique"] == "données définitives"]
    df2 = df2[df2["perimetre_geo"] == "France hors Mayotte"][COLS]
    return (df2,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Vue global: Tous baccalauréats
    """)
    return


@app.cell
def _(df2):
    df2.sort_values(by=["annee"], inplace=True)
    return


@app.cell
def _(df2):
    y_tous = df2[df2["serie"] == "Tous baccalauréats"][
        ["annee", "pourcentage_de_bacheliers_dans_une_generation"]
    ]

    y_gen = df2[df2["serie"] == "Bac général"][
        ["annee", "pourcentage_de_bacheliers_dans_une_generation"]
    ]

    y_techno = df2[df2["serie"] == "Bac technologique"][
        ["annee", "pourcentage_de_bacheliers_dans_une_generation"]
    ]

    y_pro = df2[df2["serie"] == "Bac professionnel"][
        ["annee", "pourcentage_de_bacheliers_dans_une_generation"]
    ]
    return y_gen, y_pro, y_techno, y_tous


@app.cell
def _(df2):
    df2[df2["serie"] == "Tous baccalauréats"]
    return


@app.cell
def _(df2):
    df2.iloc[165, :]
    return


@app.cell
def _(plt, y_gen, y_pro, y_techno, y_tous):
    plt.title("Proportion de tous les bachelers au cours des années")
    plt.plot(
        y_tous["annee"],
        y_tous["pourcentage_de_bacheliers_dans_une_generation"],
        label="Tous baccalauréats",
    )
    plt.plot(
        y_gen["annee"],
        y_gen["pourcentage_de_bacheliers_dans_une_generation"],
        label="Gen",
    )
    plt.plot(
        y_techno["annee"],
        y_techno["pourcentage_de_bacheliers_dans_une_generation"],
        label="Techno",
    )
    plt.plot(
        y_pro["annee"],
        y_pro["pourcentage_de_bacheliers_dans_une_generation"],
        label="Pro",
    )
    plt.legend()
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    A expliquer:

    - Pique en 2010 des bac pro => Possible réforme de Sarko sur pour envoyer ceux qui abandonne la seconde et après la 3ème en bac pro: https://www.letudiant.fr/educpros/actualite/bilan-du-quinquennat-sarkozy-un-bac-pro-en-trois-ans-bien-installe.html

    - Croissance à partir de 1990 des bac gen

    - Explosion du nombre de bachelier en 1987 => Pourrait correspondre à la période de baby-boom en france (pas sûre): https://fr.wikipedia.org/wiki/Baby-boom#/media/Fichier:Taux_de_natalit%C3%A9_en_France_de_1901_%C3%A0_2016.svg

    - Petit pique du bac techno en 1992 => Réforme avec la création de filière STI, STT (https://fr.wikipedia.org/wiki/Baccalaur%C3%A9at_technologique#1992%E2%80%932007)
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    On observe bien une inflation des diplômes au fil des années
    Depuis 2010 on a une très grosse montée des diplomés et ça ne fait que de croître.

    On peut se poser comme question:
    - Par région comment ça se passe ? La variation de bachelier par région
    - Combien travail après le BAC
    - Combien entre à l'université et combien en sont diplomé. Regarder la répartition bachelier gen, tech, pro
    - Combien vont en BTS/DUT ou formation professionnalisante et combien en sont diplomé. Regarder la répartition bachelier gen, tech, pro
    - Est-ce qu'il y a suffisemment de place pour acceuillir ses étudiants ?
    - La direction que prends les étudiants en fonction du cursus d'étude sup
    - Pourquoi les élèves veulent faire des études longues
    - Regarder le CAP
    - Regarder le VAE (diplôme obtenu après une expérience pro)
    - L'algorithme est-il une solution pour gérer l'augmentation des élèves et les limites sturcturelles ?
    - Comment cette inflation fait baisser la valeur des diplomes et aussi créer des privilièges ?
    - Quels sont les nouveaux critères de valuation des diplomes ?
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Donnée de l'INSEE concernant la natalité en France
    L'objectif est regarder s'il y a une corrélation entre l'augmentation de la natalité et la proportion de bachelier. Pour ça nous allons prendre ce jeux de donnée: https://www.insee.fr/fr/statistiques/serie/000067677#Tableau

    On va ensuite regarder dans la fenêtre [1952 - 2007] le taux de natalité pour en concluer si 18 ans après [1970 - 2025] on a une influence dans la propotion de bachelier.
    """)
    return


@app.cell
def _():
    PATH_DATASET_NATALITE = "/home/mathieu/data_for_good/dfg-lab/serie_000067677_29112026/valeurs_annuelles.csv"
    return (PATH_DATASET_NATALITE,)


@app.cell
def _(PATH_DATASET_NATALITE, pd):
    df_natalite = pd.read_csv(PATH_DATASET_NATALITE, delimiter=";", header=3)
    return (df_natalite,)


@app.cell
def _(df_natalite):
    df_natalite
    return


@app.cell
def _(df_natalite):
    # Dans le cas d'un dataset non filtré sur la période
    start_date = 1952
    end_date = 2007
    mask = (df_natalite['Période'] >= start_date) & (df_natalite['Période'] <= end_date)
    df_natalite_filtre = df_natalite.loc[mask]
    return (df_natalite_filtre,)


@app.cell
def _(df_natalite_filtre, plt):
    plt.title("Nombre de population en France chaque année")
    plt.bar(df_natalite_filtre["Période"], df_natalite_filtre.iloc[:, 1], label="Population")
    plt.legend()
    return


@app.cell
def _(df_natalite):
    df_natalite["Période"]
    return


@app.cell
def _(y_tous):
    y_tous["annee"].apply(lambda x: x.year)
    return


@app.cell
def _(df_natalite_filtre, y_tous):
    print(len(df_natalite_filtre["Période"]), len(y_tous["annee"]))
    return


@app.cell
def _(df_natalite_filtre):
    print(df_natalite_filtre["Période"].min(), df_natalite_filtre["Période"].max())
    return


@app.cell
def _(y_tous):
    print(y_tous["annee"].min(), y_tous["annee"].max())
    return


@app.cell
def _(df_natalite_filtre, np, plt, y_tous):
    fig, ax1 = plt.subplots(figsize=(10, 5))
    ax2 = ax1.twinx()

    # 1. Bars from 1952–2007 plotted iteratively across 1970–2025
    bars = ax1.bar(
        df_natalite_filtre["Période"],
        df_natalite_filtre.iloc[:, 1],
        width=0.75,
        color="#94a3b8",
        alpha=0.28,
        zorder=1,
        label="Natalité (1952–2007)",
    )

    # 2. Foreground lines on 1970–2025
    (line1,) = ax2.plot(
        y_tous["annee"].apply(lambda x: x.year),
        y_tous["pourcentage_de_bacheliers_dans_une_generation"],
        color="#2563eb",
        linewidth=2.2,
        zorder=4,
        label="Proportion de bachelier (1970 - 2025)",
    )

    # Keep ax1 behind ax2 so lines sit cleanly on top
    ax1.set_zorder(1)
    ax2.set_zorder(2)
    ax1.patch.set_visible(False)

    # X-axis from 1970 to 2025
    ax1.set_xlim(1969, 2026)
    ax1.set_ylim(600_000, 900_000)
    ticks = np.arange(1970, 2026, 5)
    ax1.set_xticks(ticks)
    ax1.set_xticklabels([f"{y}\n({y - 18})" for y in ticks])

    ax1.set_xlabel("Année bachelier (1970–2025)  |  (Bar: Année naissance 1952–2007)")
    ax1.set_ylabel("Nombre de naissance")
    ax2.set_ylabel("Proportion de bachelier (%)")

    # Separate legends for bars and lines
    bar_legend = ax1.legend(handles=[bars], title="Natalité", loc="upper left", frameon=True)
    ax1.add_artist(bar_legend)
    ax2.legend(handles=[line1], title="Proportion de bachelier", loc="upper right", frameon=True)

    plt.tight_layout()
    plt.show()
    return


@app.cell
def _():
    return


if __name__ == "__main__":
    app.run()
