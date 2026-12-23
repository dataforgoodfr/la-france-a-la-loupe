import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium")


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Extraction GDELT GKG 2026 — base commune « presse française, sujets en France »

    Adapté du notebook `gdelt_gkg.py` de Régis (branche `insecurite-issues-71-et-167`).
    Objectif : une **base commune** à toutes les thématiques (insécurité, immigration, agriculture,
    éducation…). Chaque groupe filtre et modélise ensuite selon ses besoins.

    **Règles d'extraction** (une requête BigQuery par jour, du 01/01/2026 au 22/12/2026 inclus) :

    | Filtre | Colonne | Règle |
    |---|---|---|
    | Langue française | `TranslationInfo` | commence par `srclc:fra` |
    | Presse française | `SourceCommonName` | domaine en `.fr` ou média français de la liste |
    | Sujet en France | `V2Locations` | cite au moins un lieu dont le pays est `FR` |
    | Thèmes | — | **aucun filtre** (tous les sujets) |

    **Différences avec le notebook de Régis**
    - plus de filtre de thèmes (base commune, et total des articles disponible pour normaliser) ;
    - filtre « au moins un lieu en France » ;
    - identifiant du projet GCP lu dans `.env` (`GCP_PROJECT_ID`) ;
    - `date` renommée `date_article` (évite le conflit avec `DATE` dans DuckDB) ;
    - reprise possible : les jours déjà extraits sont ignorés ;
    - fusion finale avec DuckDB (sans tout charger en mémoire).

    **Utilisation**
    1. Laisser `MODE_TEST = True` : estimation du coût (dry run) puis extraction d'**un seul jour**.
    2. Vérifier le coût estimé, le nombre de lignes et la taille du fichier.
    3. Passer `MODE_TEST = False` et lancer en ligne de commande, depuis la racine du dépôt :
       `uv run python notebooks/insecurite/extraction_gkg_2026.py`
    4. Une fois tous les jours extraits, passer `FUSIONNER = True` pour produire le Parquet unique.
    """)
    return


@app.cell
def _():
    import html
    import os
    from datetime import date, timedelta
    from pathlib import Path

    import duckdb
    import marimo as mo
    import pandas as pd
    import pydata_google_auth
    from dotenv import load_dotenv
    from google.cloud import bigquery

    return Path, bigquery, date, duckdb, html, load_dotenv, mo, os, pd, pydata_google_auth, timedelta


@app.cell
def _(Path, date, mo):
    # --- Paramètres ---------------------------------------------------------
    MODE_TEST = True          # True : dry run + extraction d'un seul jour (START_DATE)
    FUSIONNER = False         # True : fusionne les fichiers journaliers en un Parquet unique

    START_DATE = date(2026, 1, 1)
    END_DATE = date(2026, 12, 23)     # exclue : la dernière journée extraite est le 22/12/2026
    MAX_GB_PER_QUERY = 10             # plafond de sécurité par requête (échoue plutôt que dépasser)

    REPO = Path(mo.notebook_dir()).resolve().parents[1]
    OUT_DIR = REPO / "data" / "gdelt" / "2026"                       # fichiers journaliers (ignorés par git)
    OUT_FICHIER = REPO / "data" / "gdelt" / "gdelt_gkg_fr_2026.parquet"  # fichier fusionné

    # Médias français hors .fr (les .fr sont tous inclus automatiquement)
    EXTRA_FRENCH_DOMAINS = [
        "bfmtv.com", "lci.fr", "nouvelobs.com", "la-croix.com", "marianne.net",
        "valeursactuelles.com", "france24.com", "rfi.fr", "tf1info.fr", "challenges.fr",
        "huffingtonpost.fr", "slate.fr", "konbini.com", "lexpress.fr", "lepoint.fr",
        "francebleu.fr", "europe1.fr", "rtl.fr", "cnews.fr", "lejdd.fr",
    ]
    return (
        END_DATE,
        EXTRA_FRENCH_DOMAINS,
        FUSIONNER,
        MAX_GB_PER_QUERY,
        MODE_TEST,
        OUT_DIR,
        OUT_FICHIER,
        REPO,
        START_DATE,
    )


@app.cell
def _(REPO, bigquery, load_dotenv, os, pydata_google_auth):
    # --- Connexion à BigQuery ----------------------------------------------
    # L'identifiant du projet est lu dans le fichier .env à la racine du dépôt (GCP_PROJECT_ID=...).
    load_dotenv(REPO / ".env")
    PROJECT_ID = os.environ["GCP_PROJECT_ID"]

    credentials = pydata_google_auth.get_user_credentials(
        ["https://www.googleapis.com/auth/bigquery"],
    )
    client = bigquery.Client(project=PROJECT_ID, credentials=credentials)
    print(f"Connecté au projet : {PROJECT_ID}")
    return (client,)


@app.cell
def _(EXTRA_FRENCH_DOMAINS, date):
    def build_query(start: date, end: date) -> str:
        extra = ", ".join(f"'{d}'" for d in EXTRA_FRENCH_DOMAINS)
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
          AND STARTS_WITH(TranslationInfo, 'srclc:fra')                                    -- langue française
          AND (ENDS_WITH(SourceCommonName, '.fr') OR SourceCommonName IN ({extra}))        -- presse française
          AND REGEXP_CONTAINS(V2Locations, r'#FR#')                                        -- au moins un lieu en France
        """

    return (build_query,)


@app.cell
def _(html, pd):
    TONE_COLS = ["tone", "positive", "negative", "polarity",
                 "activity_density", "self_group_density", "word_count"]

    def clean(df: pd.DataFrame) -> pd.DataFrame:
        df = df.copy()
        # `date_article` plutôt que `date` : DuckDB ne distingue pas `date` de `DATE`
        df["date_article"] = pd.to_datetime(df["DATE"].astype(str), format="%Y%m%d%H%M%S", errors="coerce")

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
def _(END_DATE, START_DATE, bigquery, build_query, client, timedelta):
    # --- Estimation du coût (dry run : rien n'est exécuté ni facturé) --------
    _job = client.query(
        build_query(START_DATE, START_DATE + timedelta(days=1)),
        job_config=bigquery.QueryJobConfig(dry_run=True, use_query_cache=False),
    )
    GO_PAR_JOUR = _job.total_bytes_processed / 1e9
    NB_JOURS = (END_DATE - START_DATE).days
    print(
        f"Coût estimé : {GO_PAR_JOUR:.2f} Go lus pour 1 jour "
        f"→ environ {GO_PAR_JOUR * NB_JOURS / 1000:.2f} To pour {NB_JOURS} jours "
        f"(quota gratuit : 1 To par mois)"
    )
    return (GO_PAR_JOUR,)


@app.cell
def _(
    END_DATE,
    GO_PAR_JOUR,
    MAX_GB_PER_QUERY,
    MODE_TEST,
    OUT_DIR,
    START_DATE,
    bigquery,
    build_query,
    clean,
    client,
    timedelta,
):
    # --- Extraction jour par jour --------------------------------------------
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    _max_bytes = int(MAX_GB_PER_QUERY * 1e9)
    _fin = START_DATE + timedelta(days=1) if MODE_TEST else END_DATE
    print(f"Mode test : {MODE_TEST} — période {START_DATE} → {_fin} (exclue) — ~{GO_PAR_JOUR:.2f} Go par jour")

    _jour = START_DATE
    while _jour < _fin:
        _lendemain = _jour + timedelta(days=1)
        _out = OUT_DIR / f"gkg_fr_{_jour:%Y%m%d}.parquet"
        if _out.exists():
            print(f"{_jour} déjà extrait, ignoré")
            _jour = _lendemain
            continue

        print(f"Extraction {_jour} …", end=" ", flush=True)
        try:
            _cfg = bigquery.QueryJobConfig(maximum_bytes_billed=_max_bytes)
            _df = client.query(build_query(_jour, _lendemain), job_config=_cfg).to_dataframe()
        except Exception as e:  # quota épuisé, réseau… : on s'arrête, la reprise saute les jours faits
            print(f"\nArrêt sur {_jour} : {e}")
            break
        _df = clean(_df)
        _df.to_parquet(_out, index=False)
        print(f"{len(_df):,} articles, {_out.stat().st_size / 1e6:.1f} Mo")
        _jour = _lendemain
    return


@app.cell
def _(FUSIONNER, OUT_DIR, OUT_FICHIER, REPO, duckdb, mo):
    # --- Fusion des fichiers journaliers en un Parquet unique ------------------
    mo.stop(not FUSIONNER, mo.md("Fusion désactivée (`FUSIONNER = False`)."))
    _tmp = REPO / "data" / ".duckdb_tmp"   # fichiers temporaires de DuckDB, hors du code versionné
    _tmp.mkdir(parents=True, exist_ok=True)
    _con = duckdb.connect(config={"temp_directory": str(_tmp)})
    _con.sql(
        f"""
        COPY (SELECT * FROM read_parquet('{OUT_DIR}/gkg_fr_*.parquet') ORDER BY date_article)
        TO '{OUT_FICHIER}' (FORMAT parquet, COMPRESSION zstd)
        """
    )
    _resume = _con.sql(
        f"""
        SELECT COUNT(*) AS nb_articles,
               COUNT(DISTINCT date_article::DATE) AS nb_jours,
               MIN(date_article)::DATE AS premier_jour,
               MAX(date_article)::DATE AS dernier_jour
        FROM read_parquet('{OUT_FICHIER}')
        """
    ).df()
    _con.close()
    _resume
    return


if __name__ == "__main__":
    app.run()
