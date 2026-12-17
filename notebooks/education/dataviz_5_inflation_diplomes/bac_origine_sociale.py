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

    import marimo as mo
    import matplotlib.pyplot as plt
    import numpy as np
    import pandas as pd
    import requests

    return mo, np, os, pd, plt, requests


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
def _(annee, cols_bac, df, np, plt, sociaux):
    _, axs = plt.subplots(6, 5, figsize=(25, 20))
    num_col = 0
    for k, a in enumerate(annee):
        bottom = np.zeros(3)

        if k % 6 == 0 and k != 0:
            num_col += 1
        num_row = k % 6
        df_annee_fixe = df[df["Année"] == a]
        for i, origine in enumerate(sociaux):
            if origine != "Ensemble":
                table_prop = (
                    df_annee_fixe[df_annee_fixe["Origine sociale"] == origine][cols_bac]
                    / df_annee_fixe[df_annee_fixe["Origine sociale"] == "Ensemble"][
                        cols_bac
                    ].to_numpy()[0]
                )
                values = table_prop.to_numpy()[0]
                ax = axs[num_row, num_col]
                ax.bar(
                    ["Bac gen", "Bac techno", "Bac pro"],
                    values,
                    bottom=bottom,
                    label=origine,
                )
                bottom += values  # the next series starts where this one ends
                # print(f"{origine:<10} bottom after stacking: {bottom}")
                ax.set_title(f"Année {a}")
                ax.set_ylabel("Proportion de bachelier")
                # ax.legend(loc="upper right")
                ax.set_ylim(0, 1)
                # plt.tight_layout()
    plt.savefig("./stackbar_origine_sociale/bachelier_allplots.png")


@app.cell
def _(mo):
    mo.image("./stackbar_origine_sociale/bachelier_allplots.png")


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Modifications graphique + légende et titre
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    professeurs sont déjà comptés dans les cadres et les instituteurs sont déjà comptés dans les professions intermédiaires. Ils sont comptés deux fois.
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    #### Origines sociales regroupées selon la nomenclature DEPP (4 groupes):
    (Direction de l'évaluation, de la prospective et de la performance)

    - Les retraités dont l'ancienne profession est inconnue, et les indéterminés sont présentés à part.

    - Écarts avec la DEPP, dus au niveau de détail des données: les chefs d'entreprise de 10 salariés ou plus (très favorisée pour la DEPP) ne sont pas distingués des artisans et commerçants : ils sont classés en moyenne

    - Dans les données, les professeurs sont déjà inclus dans les cadres, et les instituteurs dans les professions intermédiaires.  Ici, ils ne sont comptés qu'une fois. Les instituteurs déplacés vers « très favorisée » (règle de la DEPP).
    """)


@app.cell
def _(annee, cols_bac, df, np, sociaux):
    groupes = {
        "Très favorisée": {
            "Cadres, professions intellectuelles supérieures": 1,
            "Professions intermédiaires : instituteurs et assimilés": 1,
        },
        "Favorisée": {
            "Professions intermédiaires": 1,
            "Professions intermédiaires : instituteurs et assimilés": -1,
        },
        "Moyenne": {
            "Agriculteurs exploitants": 1,
            "Artisans, commerçants, chefs d'entreprise": 1,
            "Employés": 1,
        },
        "Défavorisée": {
            "Ouvriers": 1,
            "Autres personnes sans activité professionnelle": 1,
        },
        "Retraités": {"Retraités": 1},
        "Indéterminée": {"Indéterminé": 1},
    }
    details_legende = {
        "Très favorisée": [
            "Cadres, prof. intellectuelles sup. (dont professeurs)",
            "Instituteurs et assimilés",
        ],
        "Favorisée": ["Professions intermédiaires (hors instituteurs)"],
        "Moyenne": [
            "Agriculteurs exploitants",
            "Artisans, commerçants, chefs d'entreprise",
            "Employés",
        ],
        "Défavorisée": ["Ouvriers", "Autres personnes sans activité professionnelle"],
        "Retraités": ["Retraités"],
        "Indéterminée": ["Indéterminé"],
    }
    couleurs = ["#1b4f8a", "#4f8fcf", "#f2b134", "#d1495b", "#8c6bb1", "#b0b0b0"]

    def effectifs_groupe(df_annee, groupe):
        """Nombre d'admis (gen, techno, pro) d'un groupe pour une année."""
        total = np.zeros(len(cols_bac))
        for cat, coef in groupes[groupe].items():
            total += (
                coef
                * df_annee[df_annee["Origine sociale"] == cat][cols_bac].to_numpy()[0]
            )
        return total

    # vérifie qu'aucune catégorie n'est oubliée ou mal orthographiée
    _toutes = {c for _cats in groupes.values() for c in _cats}
    _deja_incluses = {
        "Cadres, professions intellectuelles supérieures : professeurs et assimilés"
    }
    _manquantes = set(sociaux) - _toutes - _deja_incluses - {"Ensemble"}
    assert not _manquantes, f"Catégories non classées : {_manquantes}"

    # vérifie que les groupes additionnés redonnent exactement « Ensemble »
    for _a in annee:
        _d = df[df["Année"] == _a]
        _somme = sum(effectifs_groupe(_d, g) for g in groupes)
        _ens = _d[_d["Origine sociale"] == "Ensemble"][cols_bac].to_numpy()[0]
        assert np.allclose(_somme, _ens), f"Écart en {_a} : {_somme / _ens}"
    return couleurs, details_legende, effectifs_groupe, groupes


@app.cell
def _(
    annee,
    cols_bac,
    couleurs,
    details_legende,
    df,
    effectifs_groupe,
    groupes,
    mo,
    np,
    plt,
):
    _fig, _axs = plt.subplots(6, 5, figsize=(32, 20))
    _num_col = 0
    for _k, _a in enumerate(annee):
        _bottom = np.zeros(3)
        if _k % 6 == 0 and _k != 0:
            _num_col += 1
        _num_row = _k % 6
        _ax = _axs[_num_row, _num_col]
        _df_a = df[df["Année"] == _a]
        _ensemble = _df_a[_df_a["Origine sociale"] == "Ensemble"][cols_bac].to_numpy()[
            0
        ]
        for _groupe, _coul in zip(groupes, couleurs):
            _values = effectifs_groupe(_df_a, _groupe) / _ensemble
            _nom_gras = r"$\bf{" + _groupe.replace(" ", r"\ ") + "}$"
            _label = f"{_nom_gras}\n" + "\n".join(
                f"  • {c}" for c in details_legende[_groupe]
            )
            _ax.bar(
                ["Bac gen", "Bac techno", "Bac pro"],
                _values,
                bottom=_bottom,
                label=_label,
                color=_coul,
            )
            _bottom += _values
        _ax.set_title(f"Année {_a}")
        _ax.set_ylabel("Proportion de bacheliers")
        _ax.set_ylim(0, 1)

    _handles, _labels = _axs[0, 0].get_legend_handles_labels()
    _axs[5, 4].axis("off")
    _fig.legend(
        _handles[::-1],
        _labels[::-1],
        loc="center left",
        bbox_to_anchor=(0.79, 0.5),
        ncol=1,
        fontsize=12,
        title="Origine sociale",
        title_fontsize=16,
        frameon=False,
        labelspacing=1.5,
    )
    _fig.suptitle(
        "Qui obtient quel bac ? Origine sociale des bacheliers de 1997 à 2025",
        fontsize=20,
        fontweight="bold",
    )
    _fig.subplots_adjust(top=0.93, right=0.78, hspace=0.4)
    _fig.savefig("./stackbar_origine_sociale/bachelier_allplots.png")
    plt.close(_fig)
    mo.image("./stackbar_origine_sociale/bachelier_allplots.png")


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Entre 1997 et 2025, la composition sociale des bacheliers reste très différente d'une filière à l'autre. Les enfants de milieux très favorisés représentent environ 35% des bacheliers généraux, versus moins de 10% pour les bacheliers professionnels. À l'inverse, les enfants d'ouvriers et d'inactifs pèsent beaucoup plus pour les bacs techno et pro.

    Sur près de 30 ans, les écarts bougent peu. L'ouverture du bac au plus grand nombre n'a pas permis d'équilibre les différences sociales entre entre les filières. Chaque type de bac a son "profil type".
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Piste à creuser:
    Quel bac pour quelle milieu social
    """)


@app.cell
def _(annee, couleurs, df, effectifs_groupe, groupes, mo, np, plt):
    _filieres = ["Bac gen", "Bac techno", "Bac pro"]
    _groupes_vus = ["Très favorisée", "Favorisée", "Moyenne", "Défavorisée"]

    _fig, _axs = plt.subplots(1, 3, figsize=(20, 6), sharey=True)
    for _groupe, _coul in zip(groupes, couleurs):
        if _groupe not in _groupes_vus:
            continue
        _parts = []
        for _a in annee:
            _eff = effectifs_groupe(df[df["Année"] == _a], _groupe)
            _parts.append(
                _eff / _eff.sum()
            )  # répartition du groupe entre les 3 filières
        _parts = np.array(_parts)
        for _j, _ax in enumerate(_axs):
            _ax.plot(
                annee,
                _parts[:, _j],
                color=_coul,
                linewidth=2.5,
                marker="o",
                markersize=3,
                label=_groupe,
            )

    for _ax, _f in zip(_axs, _filieres):
        _ax.set_title(_f, fontsize=14, fontweight="bold")
        _ax.set_ylim(0, 1)
        _ax.grid(axis="y", alpha=0.3)
    _axs[0].set_ylabel("Part des bacheliers du groupe")
    _axs[2].legend(title="Origine sociale", frameon=False)
    _fig.suptitle(
        "Quel bac obtiennent les bacheliers, selon leur origine sociale ?",
        fontsize=16,
        fontweight="bold",
    )
    _fig.tight_layout()
    _fig.savefig("./stackbar_origine_sociale/filiere_par_origine.png")
    plt.close(_fig)
    mo.image("./stackbar_origine_sociale/filiere_par_origine.png")


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Notes réunion

    ajouter légende

    titre
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""

    """)


if __name__ == "__main__":
    app.run()
