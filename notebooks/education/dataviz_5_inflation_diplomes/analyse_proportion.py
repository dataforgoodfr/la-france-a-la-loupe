import marimo

__generated_with = "0.25.2"
app = marimo.App()


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Analyse de la donnée de proportion de bachelier

    Nous allons observer la variation de bachelier au cours des années et la relation avec la natalité.
    """)


@app.cell
def _():
    import datetime
    import os

    import marimo as mo
    import matplotlib.pyplot as plt
    import pandas as pd

    return datetime, mo, os, pd, plt


@app.cell
def _(pd):
    # https://www.data.gouv.fr/dataservices/explore-api-v2-75
    API_URL = "https://data.education.gouv.fr/api/explore/v2.1/"

    # https://data.education.gouv.fr/explore/assets/fr-en-proportion-de-bacheliers-dans-une-generation/
    DATASET_ID = "fr-en-proportion-de-bacheliers-dans-une-generation"

    def get_dataset_parquet(dataset_id: str):
        url = API_URL + f"catalog/datasets/{dataset_id}/exports/parquet"
        try:
            df = pd.read_parquet(url)
            return df
        except pd.errors.Pandas4Warning:
            print("There was an error")

    df = get_dataset_parquet(DATASET_ID)
    return (df,)


@app.cell
def _(df):
    df.info()


@app.cell
def _(df):
    df.sort_values("annee", ascending=True, inplace=True)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Dans ce dataset, on observe qu'il y a un mélange de data avec feature "perimetre_geo" et "caracteristique"

    Il y a une superposition des dates avec le perimetre_geo. De [1970, 2001] le perimetre_geo est uniquement "France hors DROM" puis il y a des superposition. A partir de 2001 nous prendrons "France hors Mayotte".

    Pour la "caracteristique" nous allons prendre uniquement les données définitives.
    """)


@app.cell
def _(df):
    df1 = df.loc[df["caracteristique"] == "données définitives"]
    return (df1,)


@app.cell
def _(df1):
    date_mayotte = df1[df1["perimetre_geo"] == "France hors Mayotte"]["annee"].tolist()
    date_drom = df1[df1["perimetre_geo"] == "France hors DROM"]["annee"].tolist()

    list_doublons_date = []
    for date in date_drom:
        if date in date_mayotte:
            list_doublons_date.append(date)
    print(f"Compte de doublons de date: {len(list_doublons_date)}")
    print(
        f"Date minimum {min(list_doublons_date)} | Date maximum {max(list_doublons_date)}"
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    On a 4 élements par année (Tous bachechier, général, techno, pro)

    9 doublons d'année

    4*9 = 36, le compte est bon.

    ---

    On va faire la jointure sur "perimetre_geo" de la table.
    """)


@app.cell
def _(df1):
    df_mayotte = df1[df1["perimetre_geo"] == "France hors Mayotte"]
    df_drom = df1[df1["perimetre_geo"] == "France hors DROM"]

    keys = ["annee", "serie"]

    df_merged = (
        df_mayotte.set_index(keys)
        .combine_first(df_drom.set_index(keys))
        .sort_index()
        .reset_index()
    )
    return (df_merged,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    On va s'intéressé seulement à 3 colonnes:
    - annee
    - serie
    - pourcentage_de_bacheliers_dans_une_generation
    """)


@app.cell
def _(df_merged):
    COLS = ["annee", "serie", "pourcentage_de_bacheliers_dans_une_generation"]
    df2 = df_merged[COLS].sort_values("annee")
    return (df2,)


@app.cell
def _(df2):
    COL_POURCENTAGE = "pourcentage_de_bacheliers_dans_une_generation"

    x = df2["annee"].unique()

    y_tous = df2[df2["serie"] == "Tous baccalauréats"][COL_POURCENTAGE]
    y_gen = df2[df2["serie"] == "Bac général"][COL_POURCENTAGE]
    y_techno = df2[df2["serie"] == "Bac technologique"][COL_POURCENTAGE]

    # Le bac pro après les filières gen et techno
    x_pro = df2[df2["serie"] == "Bac professionnel"]["annee"]
    y_pro = df2[df2["serie"] == "Bac professionnel"][COL_POURCENTAGE]
    return x, x_pro, y_gen, y_pro, y_techno, y_tous


@app.cell
def _(datetime, plt, x, x_pro, y_gen, y_pro, y_techno, y_tous):
    plt.title("Proportion de tous les bachelers au cours des années")
    plt.plot(
        x,
        y_tous,
        label="Tous baccalauréats",
    )
    plt.plot(
        x,
        y_gen,
        label="Général",
    )
    plt.plot(
        x,
        y_techno,
        label="Technologique",
    )
    plt.plot(
        x_pro,
        y_pro,
        label="Professionnel",
    )

    plt.vlines(
        datetime.date(1987, 1, 1),
        0,
        max(y_tous),
        colors="black",
    )

    plt.vlines(
        datetime.date(1995, 1, 1),
        0,
        max(y_tous),
        colors="black",
    )

    plt.legend()


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    A expliquer:

    - Pique en 2010 des bac pro => Possible réforme de Sarko sur pour envoyer ceux qui abandonne la seconde et après la 3ème en bac pro: https://www.letudiant.fr/educpros/actualite/bilan-du-quinquennat-sarkozy-un-bac-pro-en-trois-ans-bien-installe.html

    - Croissance à partir de 1990 des bac gen

    - Explosion du nombre de bachelier en 1987 => Pourrait correspondre à la période de baby-boom en france (pas sûre): https://fr.wikipedia.org/wiki/Baby-boom#/media/Fichier:Taux_de_natalit%C3%A9_en_France_de_1901_%C3%A0_2016.svg

    - Petit pique du bac techno en 1992 => Réforme avec la création de filière STI, STT (https://fr.wikipedia.org/wiki/Baccalaur%C3%A9at_technologique#1992%E2%80%932007)
    """)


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


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Donnée de l'INSEE sur la natalité en France
    L'objectif est regarder s'il y a une corrélation entre l'augmentation de la natalité et la proportion de bachelier. Pour ça nous allons prendre ce jeux de donnée: https://www.insee.fr/fr/statistiques/serie/000067677#Tableau

    On va ensuite regarder dans la fenêtre [1952 - 2005] le taux de natalité pour en concluer si 18 ans après [1970 - 2023] on a une influence dans la propotion de bachelier.

    De 1987 à 1995, on observe une forte augmentation de la proportion de bachelier. Regardons s'il y a un lien avec la naissance.
    """)


@app.cell
def _(os):
    if "valeurs_annuelles.csv" not in os.listdir("./"):
        print("! Il faut télécharger le fichier !")


@app.cell
def _(pd):
    PATH_DATASET_NATALITE = "./valeurs_annuelles.csv"
    df_natalite = pd.read_csv(PATH_DATASET_NATALITE, delimiter=";", header=3)
    return (df_natalite,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    On filtre notre dataset sur la même plage de date que celle de notre donnée sur les bacheliers. Que l'on slide de 18.
    """)


@app.cell
def _(df_natalite):
    start_date = 1970 - 18
    end_date = 2023 - 18
    mask_diplome = (df_natalite["Période"] >= start_date) & (
        df_natalite["Période"] <= end_date
    )
    df_natalite_filtre = df_natalite.loc[mask_diplome].sort_values(by="Période")
    return (df_natalite_filtre,)


@app.cell
def _(datetime, df_natalite, df_natalite_filtre, plt, x, y_tous):
    _, ax3 = plt.subplots(3, 1, figsize=(16, 16))
    ax3[0].set_title("Naissance en France par année")
    ax3[0].bar(df_natalite["Période"], df_natalite.iloc[:, 1], label="Naissance")
    ax3[0].vlines(1970 - 18, 0, 1e6, colors="red")
    ax3[0].vlines(2023 - 18, 0, 1e6, colors="red")

    ax3[1].set_title(
        "Naissance en France par année filtré sur la génération de bachelier"
    )
    ax3[1].bar(
        df_natalite_filtre["Période"], df_natalite_filtre.iloc[:, 1], label="Naissance"
    )
    ax3[1].vlines(1987 - 18, 0, 1e6, colors="black")
    ax3[1].vlines(1995 - 18, 0, 1e6, colors="black")

    ax3[2].set_title("Proportion de tout les bacheliers en France")
    ax3[2].plot(x, y_tous, label="Bachelier")
    ax3[2].vlines(
        datetime.date(1987, 1, 1),
        0,
        max(y_tous),
        colors="black",
    )

    ax3[2].vlines(
        datetime.date(1995, 1, 1),
        0,
        max(y_tous),
        colors="black",
    )

    plt.legend()


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Nous ne pouvons pas conclure à partir de la natalité que l'augmentation de la proportion de bachelier dans la période de [1987, 1995] provienne de la natalité. Il faut donc trouver une autre source.
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    #
    """)


if __name__ == "__main__":
    app.run()
