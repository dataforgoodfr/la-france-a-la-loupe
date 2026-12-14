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

    return mo, pd, pydata_google_auth, timedelta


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

    START_DATE = date(2019, 6, 1) 
    END_DATE   = date(2026, 12, 14)
    return END_DATE, START_DATE, date


@app.cell
def _():
    LIST_WORDS = ["'insécurité'", "'délinquance'"]
    return (LIST_WORDS,)


@app.cell
def _(LIST_WORDS):
    REQUEST = f"""
        SELECT * FROM `gdelt-bq.gdeltv2.web_1grams` 
        WHERE _PARTITIONTIME < "2026-12-12" 
        AND _PARTITIONTIME >= "2026-12-11" AND LANG = 'FRENCH' 
        AND NGRAM IN ({','.join(LIST_WORDS)})
    """
    return


@app.cell
def _(LIST_WORDS, date):
    def build_query(start: date, end: date) -> str:

        return f"""
        SELECT * FROM `gdelt-bq.gdeltv2.web_1grams` 
        WHERE _PARTITIONTIME >= "{start.isoformat()}" 
        AND _PARTITIONTIME < "{end.isoformat()}" AND LANG = 'FRENCH' 
        AND NGRAM IN ({','.join(LIST_WORDS)})
        """

    return (build_query,)


@app.cell
def _(START_DATE, build_query, timedelta):
    build_query(START_DATE, START_DATE + timedelta(days=1))
    return


@app.cell
def _(END_DATE, START_DATE, bigquery, build_query, client, timedelta):
    MAX_GB_PER_QUERY = 10 
    max_bytes = int(MAX_GB_PER_QUERY * 1e9)
    start_date_query = START_DATE

    while start_date_query < END_DATE:
        end_date_query = start_date_query + timedelta(days=1)
        out = f"./gdelt_ngram/ngram_fr_{start_date_query:%Y%m%d}_{end_date_query:%Y%m%d}.parquet"

        sql = build_query(start_date_query, end_date_query)
        cfg = bigquery.QueryJobConfig(maximum_bytes_billed=max_bytes)  # échoue plutôt que dépasser le plafond
        print(f"Extraction {start_date_query} → {end_date_query} …", end=" ")
        df = client.query(sql, job_config=cfg).to_dataframe()
        # df = clean(df)
        print(f"Nombre de lignes : {df.shape[0]}")
        df.to_parquet(out, index=False)
        start_date_query = end_date_query
        #print(f"{len(df):,} articles → {out.name}")
    return


@app.cell
def _():
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    #Exploration des données et affichage
    """)
    return


@app.cell
def _(pd):
    from pathlib import Path

    OUTPUT_DIR = Path("./gdelt_ngram")

    files = sorted(OUTPUT_DIR.glob("ngram_fr*.parquet"))
    df_ngram = pd.concat((pd.read_parquet(f) for f in files), ignore_index=True)
    return (df_ngram,)


@app.cell
def _(df_ngram):
    df_ngram.shape
    return


@app.cell
def _(df_ngram):
    df_ngram.head(100)
    return


@app.cell
def _(df_ngram):
    df_ngram.to_parquet("./gdelt_ngram.parquet", index=False)
    return


@app.cell
def _():
    return


if __name__ == "__main__":
    app.run()
