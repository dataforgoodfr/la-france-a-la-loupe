import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium", sql_output="polars")


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Exploration de la base GDELT 2026

    Ce notebook explore la base commune extraite de GDELT pour l'année 2026.
    La base contient les articles de presse française écrits en français.
    Chaque article cite au moins un lieu situé en France.
    La base couvre tous les thèmes.
    """)
    return


@app.cell
def _():
    import marimo as mo
    import altair as alt
    from pathlib import Path

    return Path, alt, mo


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Chargement

    DuckDB lit le fichier Parquet sans le charger en mémoire.
    """)
    return


@app.cell
def _(Path, mo):
    FICHIER = Path(mo.notebook_dir()).resolve().parents[1] / "data" / "gdelt" / "gdelt_gkg_fr_2026.parquet"
    SRC = f"read_parquet('{FICHIER}')"
    mo.stop(not FICHIER.exists(), mo.md(f"Le notebook ne trouve pas le fichier `{FICHIER}`."))
    return (SRC,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Volume

    Une ligne correspond à un article.
    """)
    return


@app.cell
def _(SRC, mo):
    _df = mo.sql(
        f"""
        SELECT *
        from {SRC}
        limit 1;
        """
    )
    return


@app.cell
def _(SRC, mo):
    _volume = mo.sql(
        f"""
        SELECT
            COUNT(*) AS articles,
            COUNT(DISTINCT date_article::DATE) AS jours,
            COUNT(DISTINCT SourceCommonName) AS medias,
            MIN(date_article)::DATE AS debut,
            MAX(date_article)::DATE AS fin
        FROM {SRC}
        """
    )
    return


@app.cell
def _(SRC, mo):
    _apercu = mo.sql(
        f"""
        SELECT date_article, SourceCommonName, page_title, tone, themes
        FROM {SRC}
        USING SAMPLE 10 ROWS
        """
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Colonnes

    Le tableau suivant résume les colonnes courtes et numériques.
    """)
    return


@app.cell
def _(SRC, mo):
    _profil = mo.sql(
        f"""
        SUMMARIZE SELECT date_article, SourceCommonName, tone, positive, negative, word_count
        FROM {SRC}
        """
    )
    return


@app.cell
def _(SRC, mo):
    _vides = mo.sql(
        f"""
        SELECT
            ROUND(100 * AVG((COALESCE(page_title, '') = '')::INT), 1) AS pct_sans_titre,
            ROUND(100 * AVG((COALESCE(V2Persons, '') = '')::INT), 1) AS pct_sans_personne,
            ROUND(100 * AVG((COALESCE(V2Organizations, '') = '')::INT), 1) AS pct_sans_organisation
        FROM {SRC}
        """
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Articles par jour
    """)
    return


@app.cell
def _(SRC, mo):
    par_jour = mo.sql(
        f"""
        SELECT date_article::DATE AS jour, COUNT(*) AS articles
        FROM {SRC}
        GROUP BY 1
        ORDER BY 1
        """
    )
    return (par_jour,)


@app.cell
def _(alt, par_jour):
    alt.Chart(par_jour).mark_line().encode(
        x=alt.X("jour:T", title=None),
        y=alt.Y("articles:Q", title="Articles"),
    ).properties(width="container", height=240)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Articles par jour de la semaine
    """)
    return


@app.cell
def _(SRC, mo):
    par_semaine = mo.sql(
        f"""
        SELECT isodow(date_article) AS num, dayname(date_article) AS jour,
               COUNT(*) / COUNT(DISTINCT date_article::DATE) AS articles_moyens
        FROM {SRC}
        GROUP BY 1, 2
        ORDER BY 1
        """
    )
    return (par_semaine,)


@app.cell
def _(alt, par_semaine):
    alt.Chart(par_semaine).mark_bar().encode(
        x=alt.X("jour:N", sort=alt.SortField("num"), title=None),
        y=alt.Y("articles_moyens:Q", title="Articles par jour"),
    ).properties(width=420, height=220)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Médias
    """)
    return


@app.cell
def _(SRC, mo):
    medias = mo.sql(
        f"""
        SELECT SourceCommonName AS media, COUNT(*) AS articles
        FROM {SRC}
        GROUP BY 1
        ORDER BY 2 DESC
        LIMIT 20
        """
    )
    return (medias,)


@app.cell
def _(alt, medias):
    alt.Chart(medias).mark_bar().encode(
        x=alt.X("articles:Q", title="Articles"),
        y=alt.Y("media:N", sort="-x", title=None),
    ).properties(width="container", height=400)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Thèmes

    Un article porte plusieurs thèmes.
    """)
    return


@app.cell
def _(SRC, mo):
    themes = mo.sql(
        f"""
        SELECT theme, COUNT(*) AS articles
        FROM (SELECT unnest(string_split(themes, ';')) AS theme FROM {SRC})
        WHERE theme <> ''
        GROUP BY 1
        ORDER BY 2 DESC
        LIMIT 30
        """
    )
    return (themes,)


@app.cell
def _(alt, themes):
    alt.Chart(themes).mark_bar().encode(
        x=alt.X("articles:Q", title="Articles"),
        y=alt.Y("theme:N", sort="-x", title=None),
    ).properties(width="container", height=540)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Pays cités

    Le code pays suit la norme FIPS. FR désigne la France.
    """)
    return


@app.cell
def _(SRC, mo):
    pays = mo.sql(
        f"""
        SELECT split_part(lieu, '#', 3) AS pays, COUNT(DISTINCT GKGRECORDID) AS articles
        FROM (SELECT GKGRECORDID, unnest(string_split(V2Locations, ';')) AS lieu FROM {SRC})
        GROUP BY 1
        ORDER BY 2 DESC
        LIMIT 15
        """
    )
    return (pays,)


@app.cell
def _(alt, pays):
    alt.Chart(pays).mark_bar().encode(
        x=alt.X("articles:Q", title="Articles"),
        y=alt.Y("pays:N", sort="-x", title=None),
    ).properties(width="container", height=320)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Ton moyen par mois

    Un ton négatif signale plus de mots négatifs que de mots positifs.
    """)
    return


@app.cell
def _(SRC, mo):
    ton = mo.sql(
        f"""
        SELECT date_trunc('month', date_article) AS mois, ROUND(AVG(tone), 2) AS ton_moyen
        FROM {SRC}
        GROUP BY 1
        ORDER BY 1
        """
    )
    return (ton,)


@app.cell
def _(alt, ton):
    alt.Chart(ton).mark_line(point=True).encode(
        x=alt.X("mois:T", title=None),
        y=alt.Y("ton_moyen:Q", title="Ton moyen", scale=alt.Scale(zero=False)),
    ).properties(width="container", height=220)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Part des articles liés au crime

    Cette part rapporte les articles liés au crime au total des articles.
    La liste de thèmes reste provisoire.
    """)
    return


@app.cell
def _(SRC, mo):
    part_crime = mo.sql(
        f"""
        SELECT
            date_trunc('month', date_article) AS mois,
            ROUND(100 * AVG(list_has_any(string_split(themes, ';'),
                ['SOC_GENERALCRIME', 'UNGP_CRIME_VIOLENCE', 'CRIME_COMMON_ROBBERY',
                 'CRIME_ILLEGAL_DRUGS', 'RAPE', 'KIDNAP'])::INT), 1) AS pct_crime
        FROM {SRC}
        GROUP BY 1
        ORDER BY 1
        """
    )
    return (part_crime,)


@app.cell
def _(alt, part_crime):
    alt.Chart(part_crime).mark_line(point=True).encode(
        x=alt.X("mois:T", title=None),
        y=alt.Y("pct_crime:Q", title="Part des articles (%)", scale=alt.Scale(zero=False)),
    ).properties(width="container", height=220)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Constats

    La base contient 672 545 articles sur 356 jours.
    Elle couvre 199 médias.
    Un jour compte en moyenne 1 890 articles.
    Un jour de semaine compte environ 2 100 articles.
    Un jour de week-end en compte environ 1 350.
    Sud Ouest et La Dépêche publient le plus d'articles.
    Les articles liés au crime représentent 15,8 % du total.
    Le ton moyen reste légèrement négatif.
    Le filtre retient aussi des faits étrangers.
    Ces articles citent un lieu en France en plus du lieu principal.
    """)
    return


@app.cell
def _():
    return


@app.cell
def _():
    return


if __name__ == "__main__":
    app.run()
