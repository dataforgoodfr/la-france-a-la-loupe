import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium", sql_output="polars")


@app.cell(hide_code=True)
def _():
    import math
    from io import BytesIO

    import marimo as mo
    import matplotlib.pyplot as plt
    import pandas as pd
    import pynsee
    import requests
    from matplotlib import cm

    return math, mo, plt


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Présentation des données et du contexte :
    Intuition derrière la viz : Les faits de délinquance de proximité ne sont pas en augmentation mais il y a un focus médiatique sur le sujet.
    ## Données sur la délinquance :
    ### Lien :  https://www.data.gouv.fr/datasets/bases-statistiques-communale-departementale-et-regionale-de-la-delinquance-enregistree-par-la-police-et-la-gendarmerie-nationales
    Base de données du ministère de l'intérieur de recensement des actes de délinquance entre 2016 et 2025. <br>
    Ce sont les actes recensés par la police et la gendarmerie nationale et il y a une base pour les communes, une pour les départements et une pour les régions.<br>
    À noter :
    <br> "Les données diffusées sont limitées aux communes pour lesquelles plus de 5 faits ont été enregistrés pendant 3 années successives" <br>
    Les différents types de délinquance ne sont pas forcément aggrégeables ou comparables. Les unités sont différentes : pour certains il s'agit du nombre de victimes, du nombre de personnes mise en cause ou encore pour les actes avec des voitures en nombre de voiture. Le taux pour mille est aussi calculé de deux manières différentes : en nombre d'unités pour mille habitants ou pour les cambriolages en particulier, en nombre d'unités pour mille logements. <br>
    On peut en revanche comparer les évolutions : le taux augmente-t-il ou diminue-t-il ? <br>
    ### Étapes de traitement et axes d'analyse possible :
    - Sélectionner les délinquances correspondant au champs petite delinquance
    - Les nettoyer / aggréger : en particulier pour le traffic de stupefiants
    - Granularité nationale : différences d'évolution au cours du temps par type de délinquance (vs : comparaison avec données GDELT et sentiment d'insécurité)
    - Comparaison géographique en valeur absolue : quelles sont les régions/départements/communes ou les taux de délinquances sont les plus élevés ? les plus faibles ?
    - Comparaison géographique de l'évolution : y a-t-il des régions/départements/communes où l'évolution est différente ? Les régions/départements/communes oú la délinquance est la plus importante sont-elles les mêmes qu'en 2016 ?
    - Potentiels biais des statistiques : venant du fait que le recensement ne concerne que les polices et gendarmeries nationales ? venant du fait que les recensements dépendent des moyens donnés (augmentation des interpellations parce que plus de moyens / plus de focus ?) ?
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Import des données de la base statistique régionale
    """)
    return


@app.cell
def _():
    url_base_regionale= r"https://www.data.gouv.fr/api/1/datasets/r/75753852-aca0-4c53-bfd4-a29513358d2f"
    limit=10
    return limit, url_base_regionale


@app.cell
def _(limit, mo, url_base_regionale):
    _df = mo.sql(
        f"""
        -- Prévisualiser la table
        SELECT *
        FROM read_csv('{url_base_regionale}')
        LIMIT {limit}
        """
    )
    return


@app.cell
def _(mo, url_base_regionale):
    _df = mo.sql(
        f"""
        SELECT distinct indicateur, unite_de_compte 
        FROM read_csv('{url_base_regionale}')
        """
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Liste des vérifications effectuées :
    - Chaque infraction a bien 180 points (10 années et 18 régions) --> 18 infractions donc 3240 lignes
    - Le seul indicateur à 0 est l'usage de stupéfiants (AFD) entre 2016 et 2019 (venant du fait que cette metrique est créée à partir de 2020 cf documentation)
    """)
    return


@app.cell
def _(mo, url_base_regionale):
    df = mo.sql(
        f"""
        SELECT annee, indicateur, count(distinct Code_region)
        FROM  read_csv('{url_base_regionale}')
        WHERE nombre = 0
        GROUP BY 1,2
        """
    )
    return


@app.cell
def _(mo, url_base_regionale):
    agg_nat = mo.sql(
        f"""
        SELECT annee, indicateur, unite_de_compte, SUM(nombre) as nb_nat
        FROM READ_CSV('{url_base_regionale}')
        GROUP BY 1,2,3
        ORDER BY unite_de_compte
        """
    )
    return (agg_nat,)


@app.cell
def _(agg_nat, math, plt):
    import textwrap

    n_cols = 3
    n_indicateurs = agg_nat["indicateur"].n_unique()
    n_rows = math.ceil(n_indicateurs / n_cols)

    fig, axes = plt.subplots(
        n_rows,
        n_cols,
        figsize=(18, 4 * n_rows),
        squeeze=False
    )

    axes = axes.flatten()

    for i, ((indicateur,), df_ind) in enumerate(
        agg_nat.group_by("indicateur", maintain_order=True)
    ):
        ax = axes[i]

        for (unite,), df_unite in df_ind.group_by("unite_de_compte"):

            df_unite = df_unite.sort("annee")

            ax.plot(
                df_unite["annee"],
                df_unite["nb_nat"],
                marker="o",
                label=unite
            )

        ax.set_title(textwrap.fill(indicateur, width=40))
        ax.set_xlabel("Année")
        ax.set_ylabel("NB_NAT")
        ax.set_xticks(sorted(df_ind["annee"].unique()))
        ax.tick_params(axis="x", labelrotation=45)
        ax.legend(title="Unité de compte")
        ax.grid(alpha=0.3)

    # Masquer les emplacements inutilisés
    for ax in axes[n_indicateurs:]:
        ax.set_visible(False)

    fig.tight_layout()
    plt.close(fig)

    fig
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Import des données départementales :
    """)
    return


@app.cell
def _():
    url_base_departementale=r"https://www.data.gouv.fr/api/1/datasets/r/2b27a675-e3bf-41ef-a852-5fb9ab483967"
    return (url_base_departementale,)


@app.cell
def _(limit, mo, url_base_departementale):
    _df = mo.sql(
        f"""
        SELECT * 
        FROM READ_CSV('{url_base_departementale}')
        LIMIT {limit}
        """
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Les seuls chiffres présentant un écart entre la base départementale et la base régionale lorsqu'on les aggrège à l'échelle nationale et régionale sont ceux liés au trafic de stupéfiant
    """)
    return


@app.cell
def _(mo, url_base_departementale, url_base_regionale):
    _df = mo.sql(
        f"""
        WITH dep AS (
        	SELECT annee, indicateur, sum(nombre) as nb_nat_dep 
            FROM READ_CSV('{url_base_departementale}')
            group by 1,2 ),
        reg as (
            SELECT annee, indicateur, sum(nombre) as nb_nat_reg
            FROM READ_CSV('{url_base_regionale}')
            group by 1,2 )
        SELECT annee, indicateur, nb_nat_dep, nb_nat_reg
        FROM dep inner join reg using (annee, indicateur)
        GROUP BY 1,2,3,4
        HAVING nb_nat_dep <> nb_nat_reg
        ORDER BY ABS(nb_nat_dep-nb_nat_reg) DESC
        """
    )
    return


@app.cell
def _(mo, url_base_departementale, url_base_regionale):
    _df = mo.sql(
        f"""
        WITH dep AS (
        	SELECT annee, indicateur, Code_region, sum(nombre) as nb_reg_dep 
            FROM READ_CSV('{url_base_departementale}')
            group by 1,2,3)
        SELECT annee, indicateur, code_region, nombre as nb_reg_reg, nb_reg_dep
        FROM READ_CSV('{url_base_regionale}') reg inner join dep  using (annee, indicateur, Code_region)
        where nb_reg_dep <> nombre
        ORDER BY ABS(nb_reg_dep-nb_reg_reg) DESC
        """
    )
    return


if __name__ == "__main__":
    app.run()
