import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium", sql_output="polars")


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Exploration du jeu de données GDELT GKG « insécurité » (presse française)

    **Objectif** : comprendre comment le jeu de données a été extrait, comment il est organisé,
    ce que contient chaque colonne, et se faire une première idée des tendances.

    **Source** : extraction de Régis depuis la table BigQuery `gdelt-bq.gdeltv2.gkg_partitioned`
    (notebook `gdelt_gkg.py` de la branche `insecurite-issues-71-et-167`).
    Fichier : `data/insecurite/gdelt_gkg_final.parquet` (2,8 Go, non versionné).

    **À retenir** (voir la dernière section) : environ 3 millions d'articles de presse française
    classés « insécurité » par GDELT entre janvier 2019 et septembre 2025, soit ~1 250 par jour.
    Ce sont des volumes **bruts** issus d'une classification automatique.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 1 - Import des packages
    """)
    return


@app.cell
def _():
    import marimo as mo
    import altair as alt
    import polars as pl
    from pathlib import Path

    return Path, alt, mo, pl


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 2 - Comment les données ont été extraites

    ### D'où viennent les données ?
    [GDELT](https://www.gdeltproject.org/) surveille en continu la presse écrite, audiovisuelle et web
    de presque tous les pays. Chaque article est analysé **automatiquement** : des algorithmes en extraient
    les thèmes, les lieux, les personnes, les organisations et le ton. Le résultat est la
    **GKG** (*Global Knowledge Graph*) : **une ligne par article**. Elle est publiée gratuitement
    sur BigQuery, dans le projet public `gdelt-bq`.

    ### Quels filtres ont été appliqués ?
    La requête de Régis, lancée **jour par jour** (une partition BigQuery par jour), garde un article si :

    | Filtre | Colonne | Règle |
    |---|---|---|
    | Langue | `TranslationInfo` | commence par `srclc:fra` (article écrit en français) |
    | Média français | `SourceCommonName` | domaine en `.fr`, ou l'un des ~20 médias français en `.com`/`.net` (BFM TV, L'Obs, Marianne, CNews, France 24…) |
    | Thème « insécurité » | `V2Themes` | contient au moins un des ~30 thèmes retenus (crime, vol, drogue, viol, violences, enlèvement, terrorisme, manifestation, extrémisme…) |

    ```sql
    SELECT GKGRECORDID, DATE, SourceCommonName, DocumentIdentifier,
           REGEXP_EXTRACT(Extras, r'<PAGE_TITLE>(.*?)</PAGE_TITLE>') AS page_title,
           V2Themes, V2Persons, V2Organizations, V2Locations, V2Tone, TranslationInfo
    FROM `gdelt-bq.gdeltv2.gkg_partitioned`
    WHERE _PARTITIONTIME >= TIMESTAMP('<jour>') AND _PARTITIONTIME < TIMESTAMP('<jour + 1>')
      AND STARTS_WITH(TranslationInfo, 'srclc:fra')
      AND (ENDS_WITH(SourceCommonName, '.fr') OR SourceCommonName IN (<médias hors .fr>))
      AND REGEXP_CONTAINS(V2Themes, r'(SOC_GENERALCRIME|UNGP_CRIME_VIOLENCE|...|TERROR|PROTEST|EXTREMISM)')
    ```

    ### Quel nettoyage a été fait ensuite ? (fonction `clean()`)
    - `DATE` (texte AAAAMMJJHHMMSS) convertie en vraie date → colonne `date` ;
    - `V2Tone` découpé en 7 colonnes numériques (`tone`, `positive`, `negative`…) ;
    - `V2Themes` simplifié en `themes` : liste des thèmes sans doublons ni positions ;
    - titre HTML décodé ; doublons d'URL supprimés **à l'intérieur de chaque journée**.

    ### Points d'attention sur l'extraction
    - Le filtre de thèmes cherche un **morceau de texte**, pas un thème exact : `PROTEST` capte aussi
      `TAX_RELIGION_PROTESTANT`, `RAPE` capte `WB_1615_THERAPEUTIC`.
    - Certains thèmes sont **très larges** (`PROTEST`, `EXTREMISM`, `WB_2433_CONFLICT_AND_VIOLENCE`).
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 3 - Chargement et organisation du jeu de données

    Le fichier n'est **pas chargé en mémoire** : DuckDB le lit directement et ne lit que les colonnes
    demandées par chaque requête. Le chemin est calculé à partir de l'emplacement du notebook.
    """)
    return


@app.cell
def _(Path, mo):
    GKG = str((Path(mo.notebook_dir()) / ".." / ".." / "data" / "insecurite" / "gdelt_gkg_final.parquet").resolve())
    mo.stop(
        not Path(GKG).exists(),
        mo.md(f"⚠️ Fichier introuvable : `{GKG}`. Déposez `gdelt_gkg_final.parquet` dans `data/insecurite/`."),
    )
    # DuckDB ne distingue pas majuscules et minuscules dans les noms de colonnes :
    # la colonne `date` (créée par clean()) entre en conflit avec `DATE` et serait renommée `date_1`.
    # On la renomme explicitement `date_article` dans une sous-requête réutilisée partout.
    SRC = f"(SELECT * EXCLUDE (date_1), date_1 AS date_article FROM read_parquet('{GKG}'))"
    mo.md(f"Fichier lu : `{GKG}`")
    return (SRC,)


@app.cell
def _(SRC, mo):
    _volume = mo.sql(
        f"""
        -- Grain : 1 ligne = 1 article
        SELECT
            COUNT(*)                                AS nb_articles,
            COUNT(DISTINCT GKGRECORDID)             AS nb_identifiants,
            COUNT(DISTINCT DocumentIdentifier)      AS nb_url_distinctes,
            COUNT(DISTINCT SourceCommonName)        AS nb_medias,
            MIN(date_article)::DATE                         AS premier_jour,
            MAX(date_article)::DATE                         AS dernier_jour,
            COUNT(DISTINCT date_article::DATE)              AS nb_jours_presents
        FROM {SRC}
        """
    )
    return


@app.cell
def _(SRC, mo):
    _apercu = mo.sql(
        f"""
        -- Aperçu : 10 articles tirés au hasard (colonnes courtes)
        SELECT date_article, SourceCommonName, page_title, tone, word_count, themes, DocumentIdentifier
        FROM {SRC}
        USING SAMPLE 10 ROWS
        """
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 4 - Dictionnaire des colonnes

    20 colonnes : 11 viennent directement de BigQuery, 9 ont été ajoutées par `clean()`.
    Les colonnes « liste » contiennent plusieurs valeurs séparées par `;`, chacune suivie de sa
    position dans le texte (`,1234`).

    | Colonne | Origine | Type | Description | Exemple |
    |---|---|---|---|---|
    | `GKGRECORDID` | BigQuery | texte | Identifiant unique de l'article dans GDELT | `20190101000000-123` |
    | `DATE` | BigQuery | entier | Quart d'heure de collecte, AAAAMMJJHHMMSS | `20190101000000` |
    | `SourceCommonName` | BigQuery | texte | Domaine du média | `sudouest.fr` |
    | `DocumentIdentifier` | BigQuery | texte | URL de l'article | `https://www.sudouest.fr/...` |
    | `page_title` | BigQuery (extrait de `Extras`) | texte | Titre de la page | `Fusillade mortelle dans le Doubs…` |
    | `V2Themes` | BigQuery | liste | Thèmes détectés + position dans le texte | `CRIME,1079;KILL,821;…` |
    | `V2Persons` | BigQuery | liste | Personnes citées + position | `Christophe Castaner,1577;…` |
    | `V2Organizations` | BigQuery | liste | Organisations citées + position | `gendarmerie nationale,312;…` |
    | `V2Locations` | BigQuery | liste | Lieux : `type#nom#pays#région#…#lat#long#id#position` | `4#Paris, France…#FR#FR00#…` |
    | `V2Tone` | BigQuery | texte | 7 mesures de ton séparées par des virgules | `-3.2,1.1,4.3,5.4,22.1,0.5,412` |
    | `TranslationInfo` | BigQuery | texte | Langue source et moteur de traduction | `srclc:fra;eng:GT-FRA 1.0` |
    | `date` | `clean()` | date-heure | `DATE` convertie. ⚠️ Dans DuckDB, renommée `date_article` (conflit avec `DATE`) | `2019-01-01 00:00:00` |
    | `tone` | `clean()` | décimal | Ton global (positif − négatif), de −100 à +100 | `-3.2` |
    | `positive` | `clean()` | décimal | Part de mots positifs (%) | `1.1` |
    | `negative` | `clean()` | décimal | Part de mots négatifs (%) | `4.3` |
    | `polarity` | `clean()` | décimal | Intensité émotionnelle (positif + négatif) | `5.4` |
    | `activity_density` | `clean()` | décimal | Densité de mots d'action | `22.1` |
    | `self_group_density` | `clean()` | décimal | Densité de pronoms personnels / de groupe | `0.5` |
    | `word_count` | `clean()` | entier | Nombre de mots de l'article | `412` |
    | `themes` | `clean()` | liste | Thèmes distincts, sans position | `CRIME;KILL;TERROR` |
    """)
    return


@app.cell
def _(SRC, mo):
    _profil_num = mo.sql(
        f"""
        -- Profil des colonnes courtes et numériques (min, max, valeurs distinctes, % de vides...)
        SUMMARIZE SELECT DATE, date_article, SourceCommonName, TranslationInfo,
                         tone, positive, negative, polarity, activity_density, self_group_density, word_count
        FROM {SRC}
        """
    )
    return


@app.cell
def _(SRC, mo):
    _completude = mo.sql(
        f"""
        -- Complétude des colonnes texte : part des articles où la colonne est vide
        SELECT
            ROUND(100 * AVG((page_title IS NULL OR page_title = '')::INT), 1)           AS pct_sans_titre,
            ROUND(100 * AVG((V2Themes IS NULL OR V2Themes = '')::INT), 1)               AS pct_sans_theme,
            ROUND(100 * AVG((V2Locations IS NULL OR V2Locations = '')::INT), 1)         AS pct_sans_lieu,
            ROUND(100 * AVG((V2Persons IS NULL OR V2Persons = '')::INT), 1)             AS pct_sans_personne,
            ROUND(100 * AVG((V2Organizations IS NULL OR V2Organizations = '')::INT), 1) AS pct_sans_organisation
        FROM {SRC}
        """
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 5 - Les valeurs qui composent les colonnes

    ### 5.1 Dates (`date`) : combien d'articles par jour ?
    """)
    return


@app.cell
def _(SRC, mo):
    articles_jour = mo.sql(
        f"""
        SELECT date_article::DATE AS jour, COUNT(*) AS nb_articles
        FROM {SRC}
        GROUP BY 1
        ORDER BY 1
        """
    )
    return (articles_jour,)


@app.cell
def _(alt, articles_jour):
    (
        alt.Chart(articles_jour)
        .mark_line(strokeWidth=1)
        .encode(
            x=alt.X("jour:T", title=None),
            y=alt.Y("nb_articles:Q", title="Articles par jour"),
            tooltip=["jour:T", "nb_articles:Q"],
        )
        .properties(width="container", height=260, title="Articles « insécurité » par jour")
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 5.2 Médias (`SourceCommonName`)
    """)
    return


@app.cell
def _(SRC, mo):
    top_medias = mo.sql(
        f"""
        SELECT SourceCommonName AS media,
               COUNT(*) AS nb_articles,
               ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS pct
        FROM {SRC}
        GROUP BY 1
        ORDER BY 2 DESC
        LIMIT 25
        """
    )
    return (top_medias,)


@app.cell
def _(alt, top_medias):
    (
        alt.Chart(top_medias)
        .mark_bar()
        .encode(
            x=alt.X("nb_articles:Q", title="Articles"),
            y=alt.Y("media:N", sort="-x", title=None),
            tooltip=["media:N", "nb_articles:Q", "pct:Q"],
        )
        .properties(width="container", height=480, title="Les 25 médias les plus représentés")
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 5.3 Thèmes (`themes`)

    Chaque article porte **plusieurs dizaines de thèmes** GDELT. Les plus fréquents ne sont pas
    forcément liés à l'insécurité : ils décrivent le contexte (gouvernement, santé…).
    """)
    return


@app.cell
def _(SRC, mo):
    nb_themes_article = mo.sql(
        f"""
        SELECT LEAST(len(string_split(themes, ';')), 100) AS nb_themes, COUNT(*) AS nb_articles
        FROM {SRC}
        GROUP BY 1
        ORDER BY 1
        """
    )
    return (nb_themes_article,)


@app.cell
def _(alt, nb_themes_article):
    (
        alt.Chart(nb_themes_article)
        .mark_bar()
        .encode(
            x=alt.X("nb_themes:Q", title="Nombre de thèmes par article (plafonné à 100)"),
            y=alt.Y("nb_articles:Q", title="Articles"),
        )
        .properties(width="container", height=220, title="Combien de thèmes par article ?")
    )
    return


@app.cell
def _(SRC, mo):
    top_themes = mo.sql(
        f"""
        SELECT theme, COUNT(*) AS nb_articles
        FROM (SELECT unnest(string_split(themes, ';')) AS theme FROM {SRC})
        WHERE theme <> ''
        GROUP BY 1
        ORDER BY 2 DESC
        LIMIT 30
        """
    )
    return (top_themes,)


@app.cell
def _(alt, top_themes):
    (
        alt.Chart(top_themes)
        .mark_bar()
        .encode(
            x=alt.X("nb_articles:Q", title="Articles"),
            y=alt.Y("theme:N", sort="-x", title=None),
            tooltip=["theme:N", "nb_articles:Q"],
        )
        .properties(width="container", height=560, title="Les 30 thèmes les plus fréquents (tous thèmes confondus)")
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Les thèmes du filtre d'extraction** : combien d'articles portent **exactement** chacun d'eux ?
    (Un article peut en porter plusieurs : la somme dépasse le nombre d'articles.)
    """)
    return


@app.cell
def _():
    THEMES_FILTRE = [
        "SOC_GENERALCRIME", "UNGP_CRIME_VIOLENCE", "WB_2453_ORGANIZED_CRIME", "CRIME_COMMON_ROBBERY",
        "CRIME_ILLEGAL_DRUGS", "ORGANIZED_CRIME", "CRIME_CARTELS", "CRIME_LOOTING",
        "UNREST_SELF_IDENTIFIED_HATE_CRIME", "WB_2457_CYBER_CRIME", "WB_2074_PROCEEDS_OF_CRIME",
        "WB_1831_ENVIRONMENTAL_CRIME_AND_LAW_ENFORCEMENT", "CRIME_STEAL_LIVESTOCK", "WB_2915_ENVIRONMENTAL_CRIME",
        "WB_2455_CRIME_NETWORKS", "WB_741_URBAN_CRIME_AND_VIOLENCE", "WB_1936_ENVIRONMENTAL_CRIME_ENFORCEMENT",
        "RAPE", "WB_2443_RAPE_AND_SEXUAL_VIOLENCE", "KIDNAP", "WB_2441_DOMESTIC_VIOLENCE",
        "WB_2433_CONFLICT_AND_VIOLENCE", "WB_2465_REVOLUTIONARY_VIOLENCE", "WB_742_YOUTH_AND_GENDER_BASED_VIOLENCE",
        "GENDER_VIOLENCE", "WB_2901_GENDER_BASED_VIOLENCE", "TERROR", "PROTEST", "EXTREMISM",
    ]
    return (THEMES_FILTRE,)


@app.cell
def _(SRC, THEMES_FILTRE, mo):
    _liste_sql = ", ".join(f"'{t}'" for t in THEMES_FILTRE)
    themes_filtre = mo.sql(
        f"""
        SELECT theme, COUNT(*) AS nb_articles
        FROM (SELECT unnest(string_split(themes, ';')) AS theme FROM {SRC})
        WHERE theme IN ({_liste_sql})
        GROUP BY 1
        ORDER BY 2 DESC
        """
    )
    return (themes_filtre,)


@app.cell
def _(alt, themes_filtre):
    (
        alt.Chart(themes_filtre)
        .mark_bar()
        .encode(
            x=alt.X("nb_articles:Q", title="Articles"),
            y=alt.Y("theme:N", sort="-x", title=None),
            tooltip=["theme:N", "nb_articles:Q"],
        )
        .properties(width="container", height=520, title="Articles par thème du filtre d'extraction")
    )
    return


@app.cell
def _(SRC, THEMES_FILTRE, mo):
    _liste_sql = ", ".join(f"'{t}'" for t in THEMES_FILTRE)
    _hors_filtre_exact = mo.sql(
        f"""
        -- Articles retenus SANS aucun thème exact du filtre :
        -- ils ne sont là qu'à cause d'une correspondance partielle (ex. PROTESTANT, THERAPEUTIC)
        SELECT COUNT(*) AS nb_articles_sans_theme_exact,
               ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM {SRC}), 2) AS pct
        FROM {SRC}
        WHERE NOT list_has_any(string_split(themes, ';'), [{_liste_sql}])
        """
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 5.4 Lieux (`V2Locations`)

    Le pays est le 3ᵉ champ de chaque lieu, en code **FIPS** (`FR` France, `US` États-Unis, `UK` Royaume-Uni,
    `GM` Allemagne, `UP` Ukraine, `RS` Russie, `IS` Israël…). Un article de presse française peut parler
    d'un autre pays.
    """)
    return


@app.cell
def _(SRC, mo):
    top_pays = mo.sql(
        f"""
        WITH lieux AS (
            SELECT GKGRECORDID, unnest(string_split(V2Locations, ';')) AS lieu
            FROM {SRC}
        )
        SELECT split_part(lieu, '#', 3) AS pays_fips, COUNT(DISTINCT GKGRECORDID) AS nb_articles
        FROM lieux
        WHERE lieu <> ''
        GROUP BY 1
        ORDER BY 2 DESC
        LIMIT 15
        """
    )
    return (top_pays,)


@app.cell
def _(alt, top_pays):
    (
        alt.Chart(top_pays)
        .mark_bar()
        .encode(
            x=alt.X("nb_articles:Q", title="Articles citant au moins un lieu du pays"),
            y=alt.Y("pays_fips:N", sort="-x", title="Pays (FIPS)"),
            tooltip=["pays_fips:N", "nb_articles:Q"],
        )
        .properties(width="container", height=360, title="Pays cités dans les articles")
    )
    return


@app.cell
def _(SRC, mo):
    _part_france = mo.sql(
        f"""
        SELECT
            COUNT(*) FILTER (WHERE V2Locations LIKE '%#FR#%')           AS articles_citant_la_france,
            COUNT(*) FILTER (WHERE V2Locations IS NULL OR V2Locations = '') AS articles_sans_lieu,
            COUNT(*)                                                    AS total,
            ROUND(100.0 * articles_citant_la_france / total, 1)         AS pct_citant_la_france
        FROM {SRC}
        """
    )
    return


@app.cell
def _(SRC, mo):
    _top_lieux_fr = mo.sql(
        f"""
        -- Lieux français les plus cités (nom complet GDELT)
        WITH lieux AS (
            SELECT GKGRECORDID, unnest(string_split(V2Locations, ';')) AS lieu
            FROM {SRC}
        )
        SELECT split_part(lieu, '#', 2) AS lieu, COUNT(DISTINCT GKGRECORDID) AS nb_articles
        FROM lieux
        WHERE split_part(lieu, '#', 3) = 'FR'
        GROUP BY 1
        ORDER BY 2 DESC
        LIMIT 20
        """
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 5.5 Personnes et organisations (`V2Persons`, `V2Organizations`)
    """)
    return


@app.cell
def _(SRC, mo):
    _top_personnes = mo.sql(
        f"""
        WITH p AS (
            SELECT GKGRECORDID, split_part(unnest(string_split(V2Persons, ';')), ',', 1) AS personne
            FROM {SRC}
        )
        SELECT personne, COUNT(DISTINCT GKGRECORDID) AS nb_articles
        FROM p WHERE personne <> ''
        GROUP BY 1 ORDER BY 2 DESC LIMIT 20
        """
    )
    return


@app.cell
def _(SRC, mo):
    _top_organisations = mo.sql(
        f"""
        WITH o AS (
            SELECT GKGRECORDID, split_part(unnest(string_split(V2Organizations, ';')), ',', 1) AS organisation
            FROM {SRC}
        )
        SELECT organisation, COUNT(DISTINCT GKGRECORDID) AS nb_articles
        FROM o WHERE organisation <> ''
        GROUP BY 1 ORDER BY 2 DESC LIMIT 20
        """
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 5.6 Ton (`tone`) et longueur (`word_count`)

    Le ton est négatif quand l'article contient plus de mots négatifs que positifs.
    Sur un sujet comme l'insécurité, on s'attend à un ton majoritairement négatif.
    """)
    return


@app.cell
def _(SRC, mo):
    distribution_ton = mo.sql(
        f"""
        SELECT ROUND(GREATEST(LEAST(tone, 15), -15)) AS ton_arrondi, COUNT(*) AS nb_articles
        FROM {SRC}
        GROUP BY 1 ORDER BY 1
        """
    )
    return (distribution_ton,)


@app.cell
def _(alt, distribution_ton):
    (
        alt.Chart(distribution_ton)
        .mark_bar()
        .encode(
            x=alt.X("ton_arrondi:O", title="Ton (arrondi, borné à ±15)"),
            y=alt.Y("nb_articles:Q", title="Articles"),
        )
        .properties(width="container", height=220, title="Distribution du ton des articles")
    )
    return


@app.cell
def _(SRC, mo):
    distribution_mots = mo.sql(
        f"""
        SELECT LEAST(word_count // 100 * 100, 3000) AS tranche_mots, COUNT(*) AS nb_articles
        FROM {SRC}
        GROUP BY 1 ORDER BY 1
        """
    )
    return (distribution_mots,)


@app.cell
def _(alt, distribution_mots):
    (
        alt.Chart(distribution_mots)
        .mark_bar()
        .encode(
            x=alt.X("tranche_mots:O", title="Nombre de mots (tranches de 100, plafonné à 3 000)"),
            y=alt.Y("nb_articles:Q", title="Articles"),
        )
        .properties(width="container", height=220, title="Longueur des articles")
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 5.7 Langue (`TranslationInfo`) et titres (`page_title`)
    """)
    return


@app.cell
def _(SRC, mo):
    _langue = mo.sql(
        f"""
        SELECT TranslationInfo, COUNT(*) AS nb_articles
        FROM {SRC}
        GROUP BY 1 ORDER BY 2 DESC
        """
    )
    return


@app.cell
def _(SRC, mo):
    _titres = mo.sql(
        f"""
        -- 20 titres au hasard : le meilleur moyen de juger la pertinence du filtre
        SELECT date_article::DATE AS jour, SourceCommonName, page_title
        FROM {SRC}
        WHERE page_title <> ''
        USING SAMPLE 20 ROWS
        """
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 6 - Quelques graphes pour se faire une idée
    """)
    return


@app.cell
def _(SRC, mo):
    articles_mois = mo.sql(
        f"""
        SELECT date_trunc('month', date_article)::DATE AS mois,
               COUNT(*) AS nb_articles,
               ROUND(AVG(tone), 2) AS ton_moyen
        FROM {SRC}
        GROUP BY 1 ORDER BY 1
        """
    )
    return (articles_mois,)


@app.cell
def _(alt, articles_mois):
    _base = alt.Chart(articles_mois).encode(x=alt.X("mois:T", title=None))
    alt.vconcat(
        _base.mark_line(point=True).encode(
            y=alt.Y("nb_articles:Q", title="Articles par mois"),
            tooltip=["mois:T", "nb_articles:Q"],
        ).properties(width=640, height=220, title="Articles « insécurité » par mois"),
        _base.mark_line(point=True, color="#D85A30").encode(
            y=alt.Y("ton_moyen:Q", title="Ton moyen", scale=alt.Scale(zero=False)),
            tooltip=["mois:T", "ton_moyen:Q"],
        ).properties(width=640, height=160, title="Ton moyen par mois"),
    )
    return


@app.cell
def _(SRC, mo):
    calendrier = mo.sql(
        f"""
        SELECT year(date_article) AS annee, month(date_article) AS mois, COUNT(*) AS nb_articles
        FROM {SRC}
        GROUP BY 1, 2
        """
    )
    return (calendrier,)


@app.cell
def _(alt, calendrier):
    (
        alt.Chart(calendrier)
        .mark_rect()
        .encode(
            x=alt.X("mois:O", title="Mois"),
            y=alt.Y("annee:O", title=None),
            color=alt.Color("nb_articles:Q", title="Articles", scale=alt.Scale(scheme="oranges")),
            tooltip=["annee:O", "mois:O", "nb_articles:Q"],
        )
        .properties(width=480, height=240, title="Calendrier : articles par année et par mois")
    )
    return


@app.cell
def _(SRC, mo):
    jour_semaine = mo.sql(
        f"""
        SELECT isodow(date_article) AS num_jour, dayname(date_article) AS jour_semaine,
               COUNT(*) / COUNT(DISTINCT date_article::DATE) AS moyenne_articles_par_jour
        FROM {SRC}
        GROUP BY 1, 2 ORDER BY 1
        """
    )
    return (jour_semaine,)


@app.cell
def _(alt, jour_semaine):
    (
        alt.Chart(jour_semaine)
        .mark_bar()
        .encode(
            x=alt.X("jour_semaine:N", sort=alt.SortField("num_jour"), title=None),
            y=alt.Y("moyenne_articles_par_jour:Q", title="Articles par jour (moyenne)"),
        )
        .properties(width=480, height=220, title="Selon le jour de la semaine")
    )
    return


@app.cell
def _(SRC, mo):
    _pics = mo.sql(
        f"""
        -- Les 10 jours les plus chargés : à vérifier avec l'actualité
        SELECT date_article::DATE AS jour, COUNT(*) AS nb_articles
        FROM {SRC}
        GROUP BY 1 ORDER BY 2 DESC LIMIT 10
        """
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 7 - Contrôles qualité
    """)
    return


@app.cell
def _(articles_jour, mo, pl):
    _jours = articles_jour["jour"]
    _attendus = pl.date_range(_jours.min(), _jours.max(), interval="1d", eager=True)
    _presents = set(_jours.to_list())
    _manquants = [d for d in _attendus.to_list() if d not in _presents]
    _bas = articles_jour.filter(pl.col("nb_articles") < 200)
    mo.md(
        f"""
        - **Jours attendus** : {len(_attendus)} — **présents** : {len(_jours)} — **manquants** : {len(_manquants)}
        - Premier et dernier jour manquant : {min(_manquants) if _manquants else '-'} → {max(_manquants) if _manquants else '-'}
        - **Jours anormalement bas** (< 200 articles, probable panne de collecte) : {len(_bas)}

        {mo.as_html(_bas)}
        """
    )
    return


@app.cell
def _(SRC, mo):
    _doublons = mo.sql(
        f"""
        -- URL présentes plusieurs fois (même article réindexé un autre jour)
        SELECT COUNT(*) - COUNT(DISTINCT DocumentIdentifier) AS lignes_en_double
        FROM {SRC}
        """
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 8 - Premiers constats et limites

    **Ce que contient le jeu de données**
    - ~3,04 millions d'articles, du 1er janvier 2019 au 24 septembre 2025 ; ~1 250 articles par jour ; 655 médias.
    - Presse régionale très présente (Sud Ouest, La Dépêche, Le Télégramme…) aux côtés des nationaux (Franceinfo, BFM TV, Le Monde…).
    - Ton moyen négatif (≈ −3), comme attendu.
    - Seuls ~57 % des articles citent un lieu en France : une partie de la couverture porte sur l'international (Ukraine, Russie, Israël, États-Unis…).

    **Ce qu'il faut corriger ou compléter**
    - 17 jours manquants (15 juin → 1er juillet 2025) et septembre 2025 incomplet ; données absentes après le 24/09/2025.
    - Doublons d'URL entre journées : à supprimer au staging.
    - Filtre de thèmes trop large et correspondances partielles : à affiner (thèmes exacts, familles, `PROTEST`/`EXTREMISM` à part).
    - Pas de total d'articles par jour : les volumes sont **bruts**, une hausse peut venir du volume collecté par GDELT.

    **Limites de GDELT**
    - Mesure l'attention médiatique, pas la délinquance.
    - Un même fait est compté autant de fois qu'il y a d'articles.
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
