import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo
    import pandas as pd
    import pydata_google_auth
    import html
    from datetime import timedelta

    return html, pd, pydata_google_auth, timedelta


@app.cell
def _(pydata_google_auth):
    # Connexion à BigQuery
    from google.cloud import bigquery
    PROJECT_ID = "PROJECT_ID" 
    credentials = pydata_google_auth.get_user_credentials(
        ["https://www.googleapis.com/auth/bigquery"],
    )
    client = bigquery.Client(project=PROJECT_ID, credentials=credentials)
    return bigquery, client


@app.cell
def _():
    from datetime import date

    START_DATE = date(2019, 1, 1) 
    END_DATE   = date(2026, 12, 14)
    return END_DATE, START_DATE, date


@app.cell
def _():
    from pathlib import Path

    FRENCH_DOMAINS_ONLY = True       # False = toute la presse en langue française

    MAX_GB_PER_QUERY = 10           # plafond de sécurité par requête (1 requête = 1 mois max)

    # Médias français hors .fr (les .fr sont tous inclus automatiquement)
    EXTRA_FRENCH_DOMAINS = [
        "bfmtv.com", "lci.fr", "nouvelobs.com", "la-croix.com", "marianne.net",
        "valeursactuelles.com", "france24.com", "rfi.fr", "tf1info.fr", "challenges.fr",
        "huffingtonpost.fr", "slate.fr", "konbini.com", "lexpress.fr", "lepoint.fr",
        "francebleu.fr", "europe1.fr", "rtl.fr", "cnews.fr", "lejdd.fr",
    ]

    # CRIME NON TAX OR WAR CRIME (WB_2510_WAR_CRIMES) OR WB_2513_CRIMES_AGAINST_HUMANITY	
    # List établie en cherchant sur cette page : https://data.gdeltproject.org/api/v2/guides/LOOKUP-GKGTHEMES.TXT
    # CRIME, RAPE, VIOLENCE, KIDNAP, TERROR, PROTEST, EXTREMISM
    # CRISISLEX_C07_SAFETY ? 
    LIST_THEME = r"(SOC_GENERALCRIME|UNGP_CRIME_VIOLENCE|WB_2453_ORGANIZED_CRIME|CRIME_COMMON_ROBBERY|CRIME_ILLEGAL_DRUGS|ORGANIZED_CRIME|CRIME_CARTELS|CRIME_LOOTING|UNREST_SELF_IDENTIFIED_HATE_CRIME|WB_2457_CYBER_CRIME|WB_2074_PROCEEDS_OF_CRIME|WB_1831_ENVIRONMENTAL_CRIME_AND_LAW_ENFORCEMENT|CRIME_STEAL_LIVESTOCK|WB_2915_ENVIRONMENTAL_CRIME|WB_2455_CRIME_NETWORKS|WB_741_URBAN_CRIME_AND_VIOLENCE|WB_1936_ENVIRONMENTAL_CRIME_ENFORCEMENT|RAPE|WB_2443_RAPE_AND_SEXUAL_VIOLENCE|KIDNAP|WB_2441_DOMESTIC_VIOLENCE|WB_2433_CONFLICT_AND_VIOLENCE|WB_2465_REVOLUTIONARY_VIOLENCE|WB_742_YOUTH_AND_GENDER_BASED_VIOLENCE|GENDER_VIOLENCE|WB_2901_GENDER_BASED_VIOLENCE|WB_741_URBAN_CRIME_AND_VIOLENCE|TERROR|PROTEST|EXTREMISM)"
    return (
        EXTRA_FRENCH_DOMAINS,
        FRENCH_DOMAINS_ONLY,
        LIST_THEME,
        MAX_GB_PER_QUERY,
    )


@app.cell
def _(EXTRA_FRENCH_DOMAINS, FRENCH_DOMAINS_ONLY, LIST_THEME, date):
    def build_query(start: date, end: date) -> str:
        source_filter = "TRUE"
        if FRENCH_DOMAINS_ONLY:
            extra = ", ".join(f"'{d}'" for d in EXTRA_FRENCH_DOMAINS)
            source_filter = f"(ENDS_WITH(SourceCommonName, '.fr') OR SourceCommonName IN ({extra}))"

        theme_filter = f"REGEXP_CONTAINS(V2Themes, r'{LIST_THEME}')"

        return f"""
        SELECT
          GKGRECORDID,
          DATE,
          SourceCommonName,
          DocumentIdentifier,
          REGEXP_EXTRACT(Extras, r'<PAGE_TITLE>(.*?)</PAGE_TITLE>') AS page_title,
          V2Themes,
          V2Persons,
          V2Organizations,
          V2Locations,
          V2Tone,
          TranslationInfo
        FROM `gdelt-bq.gdeltv2.gkg_partitioned`
        WHERE _PARTITIONTIME >= TIMESTAMP('{start.isoformat()}')
          AND _PARTITIONTIME <  TIMESTAMP('{end.isoformat()}')
          AND STARTS_WITH(TranslationInfo, 'srclc:fra')
          AND {source_filter}
          AND {theme_filter}
        """


    return (build_query,)


@app.cell
def _(END_DATE, START_DATE, build_query):
    build_query(START_DATE, END_DATE)
    return


@app.cell
def _(html, pd):
    TONE_COLS = ["tone", "positive", "negative", "polarity",
                 "activity_density", "self_group_density", "word_count"]

    def clean(df: pd.DataFrame) -> pd.DataFrame:
        df = df.copy()
        df["date"] = pd.to_datetime(df["DATE"].astype(str), format="%Y%m%d%H%M%S", errors="coerce")

        tone = df["V2Tone"].fillna("").str.split(",", expand=True)
        for i, col in enumerate(TONE_COLS):
            df[col] = pd.to_numeric(tone[i], errors="coerce") if i in tone.columns else pd.NA

        # "THEME_A,123;THEME_B,456;THEME_A,789" -> "THEME_A;THEME_B"
        df["themes"] = (
            df["V2Themes"].fillna("")
            .apply(lambda s: ";".join(sorted({t.split(",")[0] for t in s.split(";") if t})))
        )

        df["page_title"] = df["page_title"].fillna("").map(html.unescape)
        df = df.drop_duplicates(subset="DocumentIdentifier")
        return df

    return (clean,)


@app.cell
def _(
    END_DATE,
    MAX_GB_PER_QUERY,
    START_DATE,
    bigquery,
    build_query,
    clean,
    client,
    timedelta,
):
    max_bytes = int(MAX_GB_PER_QUERY * 1e9)
    start_date_query = START_DATE

    while start_date_query < END_DATE:
        end_date_query = start_date_query + timedelta(days=1)
        out = f"./gdelt_gkg/gkg_fr_{start_date_query:%Y%m%d}_{end_date_query:%Y%m%d}.parquet"

        sql = build_query(start_date_query, end_date_query)
        cfg = bigquery.QueryJobConfig(maximum_bytes_billed=max_bytes)  # échoue plutôt que dépasser le plafond
        print(f"Extraction {start_date_query} → {end_date_query} …", end=" ")
        df = client.query(sql, job_config=cfg).to_dataframe()
        df = clean(df)
        print(f"Nombre de lignes : {df.shape[0]}")
        df.to_parquet(out, index=False)
        start_date_query = end_date_query
    return


@app.cell
def _():
    return


if __name__ == "__main__":
    app.run()
