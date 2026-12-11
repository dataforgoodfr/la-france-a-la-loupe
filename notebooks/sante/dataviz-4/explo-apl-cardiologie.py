import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo

    return (mo,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Potential Access to Cardiologists in France

    *Data for Good — La France à la loupe*

    ## Research objectives

    This notebook investigates geographical and demographic
    inequalities in potential access to cardiologists using
    the APL (Accessibilité potentielle localisée) indicator.

    The analysis focuses on:

    - Overall accessibility levels.
    - Population living in areas with low or zero accessibility.
    - Demographic and geographical inequalities.
    - Territorial concentration of low accessibility.
    - Sensitivity to APL calculation scenarios.

    ## Scope — Version 1

    - Medical specialty: cardiology.
    - Reference year: 2019.
    - Observation unit: commune or municipal district
      (arrondissement municipal).
    - Seven APL calculation scenarios.

    ## Data sources

    **Dataset:** [Accessibilité Potentielle Localisée (APL)
    en Cardiologie — France — IRDES](https://www.data.gouv.fr/datasets/accessibilite-potentielle-localisee-apl-en-cardiologie-france-irdes)

    Original data sources:
    - SNDS — Système national des données de santé, 2019.
    - INSEE — Recensement de la population, 2019.
    - Metric-OSRM — travel distance and time calculations.

    Data processing: IRDES.

    License: Licence Ouverte / Open Licence 2.0.

    **Methodological reference:**

    IRDES (October 2025). Report No. 597.
    [Inégalités spatiales d’accessibilité aux médecins
    spécialistes. Proposition d’indicateurs](https://irdes.fr/recherche/2025/rapport-597-inegalites-spatiales-d-accessibilite-aux-medecins-specialistes.html)

    ## Methodological considerations

    APL measures potential rather than actual access to healthcare.

    Exploratory accessibility thresholds do not represent
    official medical shortage criteria.

    Differences between scenarios reflect alternative
    calculation assumptions, not changes over time.
    """)
    return


@app.cell
def _():
    from pathlib import Path

    import pandas as pd
    import numpy as np

    import matplotlib.pyplot as plt
    import seaborn as sns
    import plotly.express as px

    import pyarrow.parquet as pq

    return Path, np, pd, plt, px, sns


@app.cell
def _():
    import json

    return (json,)


@app.cell
def _(Path, pd):
    import requests

    data_dir = Path("data") / "sante" / "apl-cardiologie"
    data_dir.mkdir(parents=True, exist_ok=True)

    insee_url = (
        "https://www.insee.fr/fr/statistiques/fichier/6051727"
    )

    geo_url = (
        "https://etalab-datasets.geo.data.gouv.fr/"
        "contours-administratifs/2022/geojson"
    )

    data_sources = {
        "apl-cardiologie.parquet":
            "https://hydra.s3.rbx.io.cloud.ovh.net/parquet/"
            "a5359c46-4463-4d3a-bb25-aa91fcd74690.parquet",

        "dictionnaire-variables-apl-cardiologie.csv":
            "https://www.data.gouv.fr/api/1/datasets/r/"
            "94d659e8-10fa-4ce5-b55f-df5d45d88b5a",

        "commune_2022.csv":
            f"{insee_url}/commune_2022.csv",

        "departement_2022.csv":
            f"{insee_url}/departement_2022.csv",

        "region_2022.csv":
            f"{insee_url}/region_2022.csv",

        "regions-1000m.geojson":
            f"{geo_url}/regions-1000m.geojson",

        "departements-1000m.geojson":
            f"{geo_url}/departements-1000m.geojson",

        "communes-100m.geojson":
            f"{geo_url}/communes-100m.geojson",
    }

    for _filename, _url in data_sources.items():
        _path = data_dir / _filename

        if not _path.exists():
            _response = requests.get(_url, timeout=120)
            _response.raise_for_status()

            _temp_path = _path.with_suffix(_path.suffix + ".tmp")
            _temp_path.write_bytes(_response.content)
            _temp_path.replace(_path)

            print(f"Downloaded: {_filename}")
        else:
            print(f"Cached: {_filename}")

    df_apl = pd.read_parquet(data_dir / "apl-cardiologie.parquet")

    df_apl.head()
    return data_dir, df_apl


@app.cell
def _(data_dir, pd):
    df_dict = pd.read_csv(
        data_dir / "dictionnaire-variables-apl-cardiologie.csv"
    )

    # df_dict
    print(df_dict.to_string(index=False))
    return (df_dict,)


@app.cell
def _(data_dir, pd):
    df_communes = pd.read_csv(
        data_dir / "commune_2022.csv", dtype=str
    )

    df_departments = pd.read_csv(
        data_dir / "departement_2022.csv", dtype=str
    )

    df_regions = pd.read_csv(
        data_dir / "region_2022.csv", dtype=str
    )
    return df_communes, df_departments, df_regions


@app.cell
def _(data_dir, json):
    with open(data_dir / "regions-1000m.geojson", encoding="utf-8") as f:
        geo_regions = json.load(f)

    with open(data_dir / "departements-1000m.geojson", encoding="utf-8") as f:
        geo_departments = json.load(f)

    with open(data_dir / "communes-100m.geojson", encoding="utf-8") as f:
        geo_communes = json.load(f)
    return geo_communes, geo_departments, geo_regions


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 1. Data Understanding

    ### 1.1. Dataset structure

    #### APL definition and measurement unit

    APL measures the spatial balance between healthcare
    supply and population demand.

    Measurement unit: potentially accessible contacts
    per inhabitant per year.

    For readability, APL values may also be expressed
    as the number of contacts per 100 inhabitants per year
    by multiplying the original values by 100.

    APL represents potential accessibility,
    not observed healthcare utilization.

    #### APL calculation scenarios

    | Variable | Scenario definition |
    |---|---|
    | APL_Scen0 | All healthcare supply (baseline) |
    | APL_Scen0_b | Physicians aged 70 or younger |
    | APL_Scen1 | Physicians aged 70 or younger, Sector 1 |
    | APL_Scen2 | Physicians aged 70 or younger, Sectors 1 and 2, regardless of tariff |
    | APL_Scen3 | Physicians aged 70 or younger, activity at the regulated tariff (TO) only |
    | APL_Scen4 | Physicians aged 70 or younger, excess fees below 50% of TO |
    | APL_Scen5 | Physicians aged 70 or younger, excess fees below 100% of TO |

    Scenario identifiers do not represent an ordered scale
    of restrictions.

    #### Data dictionary consistency

    Two variable names differ between the dataset and
    the supplied data dictionary:

    - Codgeo → CODGEO
    - APL_Scen0b → APL_Scen0_b

    The original dataset column names are retained.

    Initial exploration of the cardiology APL dataset:
    - Dataset dimensions
    - Variables and data types
    - Observation unit
    - Geographic and temporal coverage
    - Variable definitions and measurement units
    """)
    return


@app.cell
def _(df_apl):
    df_apl.shape
    return


@app.cell
def _(df_apl):
    df_apl.info()
    return


@app.cell
def _(df_apl):
    df_apl.head()
    return


@app.cell
def _(df_dict):
    df_dict
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    #### Geographic reference and territorial coverage

    The APL dataset is fully compatible with the INSEE
    Code officiel géographique (COG) 2022.

    The geographical coverage includes metropolitan France
    and overseas departments, excluding Mayotte.

    Paris, Lyon and Marseille are represented by their
    45 municipal districts rather than by their parent communes.

    The observation unit is therefore a commune
    or a municipal district (arrondissement municipal).

    Source: [INSEE — COG 2022](https://www.insee.fr/fr/information/6051727)
    """)
    return


@app.cell
def _(df_communes):
    df_geo = df_communes[
        df_communes["TYPECOM"].isin(["COM", "ARM"])
    ][["COM", "TYPECOM", "LIBELLE", "DEP", "REG"]].copy()
    return (df_geo,)


@app.cell
def _(df_apl, df_geo):
    assert df_geo["COM"].is_unique
    assert df_apl["CODGEO"].isin(df_geo["COM"]).all()
    return


@app.cell
def _(df_apl, df_departments, df_geo, df_regions):
    df_apl_geo = (
        df_apl
        .merge(
            df_geo.rename(columns={
                "COM": "CODGEO",
                "LIBELLE": "Commune"
            }),
            on="CODGEO",
            how="left",
            validate="one_to_one"
        )
        .merge(
            df_departments[["DEP", "LIBELLE"]].rename(
                columns={"LIBELLE": "Department"}
            ),
            on="DEP",
            how="left",
            validate="many_to_one"
        )
        .merge(
            df_regions[["REG", "LIBELLE"]].rename(
                columns={"LIBELLE": "Region"}
            ),
            on="REG",
            how="left",
            validate="many_to_one"
        )
    )

    # Validate geographical enrichment
    assert len(df_apl_geo) == len(df_apl)
    assert df_apl_geo["CODGEO"].is_unique
    assert df_apl_geo[
        ["Commune", "Department", "Region"]
    ].notna().all().all()

    df_apl_geo.head()
    return (df_apl_geo,)


@app.cell
def _(df_apl_geo):
    df_apl_geo.info()
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    > **⚠️ Note**
    >
    > The 2022 commune GeoJSON contains 35,094 geographic
    > features, of which 34,980 match the APL dataset.
    >
    > The 114 additional features correspond to:
    >
    > - 3 parent communes: Paris, Lyon and Marseille;
    > - 17 communes of Mayotte;
    > - 94 geographic entities in other overseas territories.
    >
    > All APL observation units have matching geometries.
    > Only geographic features covered by the APL dataset
    > are used in accessibility maps.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 1.2. Data quality assessment

    - Missing values
    - Duplicate records
    - Uniqueness of commune identifiers
    - Zero and negative values
    """)
    return


@app.cell
def _(df_apl):
    df_apl.isna().sum()
    return


@app.cell
def _(df_apl):
    df_apl.duplicated().sum()
    return


@app.cell
def _(df_apl):
    df_apl["CODGEO"].nunique()
    return


@app.cell
def _(df_apl):
    df_apl.select_dtypes(include="number").eq(0).sum()
    return


@app.cell
def _(df_apl):
    df_apl.select_dtypes(include="number").lt(0).sum()
    return


@app.cell
def _(df_apl):
    df_apl[df_apl["pop19"] == 0]
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    #### 💡 Uninhabited communes with positive APL

    Six communes have zero population and positive APL values.

    All six are located in the Meuse department (55)
    and correspond to villages destroyed during World War I
    that remain officially recognised as communes:

    - 55039 — Beaumont-en-Verdunois
    - 55050 — Bezonvaux
    - 55139 — Cumières-le-Mort-Homme
    - 55189 — Fleury-devant-Douaumont
    - 55239 — Haumont-près-Samogneux
    - 55307 — Louvemont-Côte-du-Poivre

    Zero population is not a data quality issue.

    Positive APL values are consistent with the 2SFCA
    methodology: accessibility is calculated using
    healthcare supply and weighted population demand
    across surrounding communes, independently of
    the resident population of the target commune.

    > **⚠️ Note**
    >
    > These records are valid and retained in the dataset.
    > They should be distinguished from inhabited communes
    > in territorial analyses and excluded from statistics
    > specifically describing inhabited communes.
    >
    > They automatically have zero weight in
    > population-weighted indicators.

    **Sources:**

    - [INSEE — Legal population 2019, Meuse](https://www.insee.fr/fr/statistiques/fichier/6011060/dep55.pdf)
    - [IRDES — Report No. 597, Section 1.1](https://irdes.fr/recherche/2025/rapport-597-inegalites-spatiales-d-accessibilite-aux-medecins-specialistes.html)
    """)
    return


@app.cell
def _(df_apl):
    df_apl.filter(like="APL_").eq(0).value_counts()
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    #### 💡 Zero values and data validity

    Zero values are not considered data quality issues.

    - Six uninhabited communes have positive APL values.
    - 152 communes have zero APL across all seven scenarios.
    - 49 additional communes have zero APL exclusively
      in Scenario 1.

    All records are retained in the dataset.

    Uninhabited communes are distinguished in subsequent
    analyses where population presence is relevant.

    Zero accessibility is investigated separately
    in the geographical analysis section.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 2. Descriptive Statistics

    ### 2.1. Summary statistics

    Examine the central tendency, dispersion, range and
    quartiles of population and APL indicators across
    all scenarios.
    """)
    return


@app.cell
def _(df_apl):
    df_inhabited = df_apl[df_apl["pop19"] > 0].copy()

    df_inhabited.describe().T
    return (df_inhabited,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 2.2. Distribution of APL indicators

    Examine the shape, dispersion, skewness and potential
    outliers of APL distributions across scenarios.
    """)
    return


@app.cell
def _(df_inhabited, plt):
    df_inhabited.filter(like="APL_").hist(
        bins=50,
        figsize=(15, 5),
        layout=(2, 4),
        sharex=True,
        sharey=True
    )

    plt.tight_layout()
    plt.gcf()
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 2.3. Correlation between APL scenarios

    Assess the strength of linear relationships between
    APL indicators across scenarios using Pearson correlation.
    """)
    return


@app.cell(expand_output=True)
def _(df_inhabited, plt, sns):
    plt.figure(figsize=(10, 8))

    sns.heatmap(
        df_inhabited.filter(like="APL_").corr(),
        annot=True,
        fmt=".4f",
        cmap="Blues",
        vmin=0,
        vmax=1
    )

    plt.title("Correlation between APL scenarios")
    plt.tight_layout()
    plt.gcf()
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    #### 💡 Similarity of APL distributions across scenarios

    All seven APL distributions exhibit similar shapes
    with pronounced right skewness.

    Pearson correlation coefficients range from
    0.9631 to 0.9998, indicating strong linear
    relationships between scenarios.

    Scenario 1 shows the weakest correlation
    with the baseline scenario (0.9644).

    > **⚠️ Note**
    >
    > High correlation does not imply equivalent
    > accessibility levels across scenarios.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 2.4. Absolute differences from the baseline scenario

    Quantify commune-level differences between each APL
    scenario and the reference scenario (APL_Scen0).
    """)
    return


@app.cell
def _(df_inhabited):
    apl_diff = df_inhabited.filter(like="APL_").drop(
        columns="APL_Scen0"
    ).sub(df_inhabited["APL_Scen0"], axis=0)

    apl_diff.describe().T.round(5)
    return (apl_diff,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 2.5. Relative differences from the baseline scenario

    Evaluate percentage changes in APL at commune level.
    Communes with zero baseline APL are excluded from
    relative difference calculations.
    """)
    return


@app.cell
def _(apl_diff, df_inhabited, np):
    apl_rel_diff = apl_diff.div(
        df_inhabited["APL_Scen0"].replace(0, np.nan),
        axis=0
    ) * 100

    apl_rel_diff.describe().T.round(2)
    return (apl_rel_diff,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    #### 💡 Impact of Sector 1 restrictions on accessibility

    Scenario 1 has the strongest impact on cardiology
    accessibility, with a mean reduction of 9.31%
    and a median reduction of 6.39%.

    Restricting the eligible healthcare supply to Sector 1
    physicians aged 70 or younger noticeably reduces
    potential accessibility.

    > **⚠️ Note**
    >
    > These statistics describe inhabited territorial units
    > with positive baseline APL, giving equal weight
    > to each territorial unit regardless of population size.
    >
    > Differences between scenarios represent sensitivity
    > to calculation assumptions, not changes over time.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 2.6. Population-weighted APL

    Calculate population-weighted mean APL for each scenario
    to account for differences in commune population sizes.
    """)
    return


@app.cell
def _(df_inhabited, pd):
    apl_weighted = df_inhabited.filter(like="APL_").mul(
        df_inhabited["pop19"], axis=0
    ).sum() / df_inhabited["pop19"].sum()

    pd.DataFrame({
        "Mean APL": df_inhabited.filter(like="APL_").mean(),
        "Population-weighted APL": apl_weighted
    }).round(5)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 2.7. Relationship between population size and APL

    Assess the relationship between commune population size
    and healthcare accessibility using Pearson and Spearman
    correlation coefficients.
    """)
    return


@app.cell
def _(df_inhabited, pd):
    pd.DataFrame({
        "Pearson": df_inhabited.corr(
            method="pearson", numeric_only=True
        )["pop19"],
        "Spearman": df_inhabited.corr(
            method="spearman", numeric_only=True
        )["pop19"]
    }).drop(index="pop19").round(4)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 2.8. Population size and APL visualization

    Explore the relationship between population size and
    baseline APL using a logarithmic population scale.
    Communes with zero population are excluded from
    this visualization.
    """)
    return


@app.cell
def _(df_inhabited, plt, sns):
    plt.figure(figsize=(12, 5))

    sns.scatterplot(
        data=df_inhabited,
        x="pop19",
        y="APL_Scen0",
        alpha=0.2,
        s=10
    )

    plt.xscale("log")
    plt.xlabel("Population (log scale)")
    plt.ylabel("Baseline APL")
    plt.title("Population size vs cardiology accessibility")
    plt.tight_layout()
    plt.gcf()
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 2.9. APL by commune population size

    Compare healthcare accessibility across population
    size groups to identify differences in APL levels
    and variability.
    """)
    return


@app.cell
def _(df_inhabited, np, pd):
    population_groups = pd.cut(
        df_inhabited["pop19"],
        bins=[0, 100, 500, 1000, 5000, 10000, 50000, np.inf],
        labels=[
            "1–100",
            "101–500",
            "501–1000",
            "1001–5000",
            "5001–10000",
            "10001–50000",
            ">50000"
        ]
    )

    df_inhabited.groupby(
        population_groups, observed=True
    )["APL_Scen0"].agg(
        count="count",
        mean="mean",
        median="median",
        std="std",
        min="min",
        Q1=lambda x: x.quantile(0.25),
        Q3=lambda x: x.quantile(0.75),
        max="max"
    ).round(4)
    return (population_groups,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 2.10. APL distribution by population group

    Compare APL distributions across population groups
    using boxplots to assess variability, overlap and
    potential outliers.
    """)
    return


@app.cell
def _(df_inhabited, plt, population_groups, sns):
    plt.figure(figsize=(12, 5))

    sns.boxplot(
        x=population_groups,
        y=df_inhabited["APL_Scen0"]
    )

    plt.xlabel("Population group")
    plt.ylabel("Baseline APL")
    plt.title("Cardiology accessibility by population size")
    plt.tight_layout()
    plt.gcf()
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    #### 💡 Accessibility and population size

    Median APL increases consistently across population
    size groups, from 0.0939 to 0.2802.

    However, substantial overlap between distributions
    indicates that population size alone is insufficient
    to explain differences in cardiology accessibility.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 2.11. Scenario sensitivity by population group

    Compare relative APL reductions across population groups
    to identify which communes are most sensitive to
    scenario-specific restrictions.
    """)
    return


@app.cell
def _(apl_rel_diff, population_groups):
    apl_rel_diff.groupby(
        population_groups, observed=True
    ).mean().round(2)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 2.12. Scenario sensitivity visualization

    Visualize mean relative APL changes across population
    groups and scenarios using a heatmap.
    """)
    return


@app.cell
def _(apl_rel_diff, plt, population_groups, sns):
    plt.figure(figsize=(10, 5))

    sns.heatmap(
        apl_rel_diff.groupby(
            population_groups, observed=True
        ).mean(),
        annot=True,
        fmt=".2f",
        cmap="Reds_r",
        vmax=0,
        cbar_kws={"label": "Relative APL change (%)"}
    )

    plt.xlabel("APL scenario")
    plt.ylabel("Population group")
    plt.title("Scenario sensitivity by population size")
    plt.tight_layout()
    plt.gcf()
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    #### 💡 Scenario sensitivity and population size

    The impact of tariff-related restrictions generally
    increases with territorial population size.

    Under Scenario 1, the mean APL reduction increases
    from 7.24% in territories with up to 100 inhabitants
    to 20.96% in territories with over 50,000 inhabitants.

    Age-related restrictions alone show no comparable
    relationship with population size.

    #### 🔎 Dependence on Sector 2 healthcare supply

    Larger urban areas may depend more heavily on
    cardiologists practising outside Sector 1.

    Further analysis of healthcare supply by sector
    is required to validate this hypothesis.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 2.13. Population-weighted APL distribution

    Compare territorial and population-weighted APL
    distributions to assess how accessibility levels
    are distributed across the resident population.
    """)
    return


@app.cell
def _(df_inhabited, np, plt):
    plt.figure(figsize=(12, 5))

    plt.hist(
        df_inhabited["APL_Scen0"],
        bins=np.linspace(0, 0.5, 51),
        weights=np.ones(len(df_inhabited)) / len(df_inhabited) * 100,
        histtype="step",
        linewidth=2,
        label="Share of territories"
    )

    plt.hist(
        df_inhabited["APL_Scen0"],
        bins=np.linspace(0, 0.5, 51),
        weights=df_inhabited["pop19"] / df_inhabited["pop19"].sum() * 100,
        histtype="step",
        linewidth=2,
        label="Share of population"
    )

    plt.xlabel("Baseline APL")
    plt.ylabel("Share (%)")
    plt.title("Territorial vs population-weighted APL distribution")
    plt.legend()
    plt.grid(alpha=0.2)
    plt.tight_layout()
    plt.gcf()
    return


@app.cell
def _(mo):
    apl_threshold_slider = mo.ui.slider(
        start=0,
        stop=0.5,
        step=0.005,
        value=0.1,
        label="APL threshold",
        show_value=True
    )

    apl_threshold_slider
    return (apl_threshold_slider,)


@app.cell
def _(apl_threshold_slider, df_inhabited, mo):
    _below = df_inhabited["APL_Scen0"].le(
        apl_threshold_slider.value
    )

    _n_territories = _below.sum()
    _n_population = df_inhabited.loc[_below, "pop19"].sum()

    mo.hstack([
        mo.stat(
            value=f"{_n_territories:,}",
            label="Affected territories",
            caption=f"{_below.mean():.2%} of inhabited territories"
        ),
        mo.stat(
            value=f"{_n_population:,.0f}",
            label="Affected population",
            caption=f"{_n_population / df_inhabited['pop19'].sum():.2%} of population"
        )
    ], justify="space-around")
    return


@app.cell
def _(apl_threshold_slider, df_inhabited, np, plt, sns):
    plt.figure(figsize=(12, 5))

    sns.ecdfplot(
        data=df_inhabited,
        x="APL_Scen0",
        stat="percent",
        label="Share of territories"
    )

    sns.ecdfplot(
        data=df_inhabited,
        x="APL_Scen0",
        weights="pop19",
        stat="percent",
        label="Share of population"
    )

    plt.axvline(
        apl_threshold_slider.value,
        color="red",
        linestyle="--",
        label=f"Threshold = {apl_threshold_slider.value:.3f}"
    )

    plt.xlabel("Baseline APL")
    plt.ylabel("Cumulative share (%)")
    plt.title("Cumulative distribution of cardiology accessibility")
    plt.yticks(np.arange(0, 101, 10))
    plt.xticks(np.arange(0, 0.51, 0.05))
    plt.legend()
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.gcf()
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 3. Healthcare accessibility inequalities

    ### 3.1. Accessibility thresholds

    Calculate four thresholds corresponding to the
    20th, 40th, 60th and 80th percentiles of positive
    baseline APL values in inhabited territories.

    These thresholds define five relative levels of
    positive accessibility.

    The same thresholds are applied to all seven
    scenarios to ensure comparability.
    """)
    return


@app.cell
def _(df_inhabited, pd):
    apl_quintiles = df_inhabited.loc[
        df_inhabited["APL_Scen0"] > 0, "APL_Scen0"
    ].quantile([0.2, 0.4, 0.6, 0.8])

    apl_quintiles.index = ["Q20", "Q40", "Q60", "Q80"]

    apl_threshold = apl_quintiles.loc["Q20"]

    pd.DataFrame({
        "APL threshold": apl_quintiles,
        "Category boundary": [
            "Very low / Low",
            "Low / Moderate",
            "Moderate / High",
            "High / Very high"
        ]
    }).round(5)
    return (apl_quintiles,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 3.2. Accessibility categories

    Define six relative accessibility levels:
    zero accessibility and five positive accessibility levels.

    Thresholds are derived from the quintiles of positive
    baseline APL values in inhabited territories.

    The same thresholds are applied to all seven scenarios
    to ensure comparability.

    > **⚠️ Note**
    >
    > These categories describe relative accessibility levels,
    > not medically established adequacy or shortage thresholds.
    """)
    return


@app.cell
def _(apl_quintiles, df_inhabited, np, pd):
    apl_categories = [
        "Zero",
        "Very low",
        "Low",
        "Moderate",
        "High",
        "Very high"
    ]

    apl_bins = [
        -np.inf,
        0,
        *apl_quintiles.tolist(),
        np.inf
    ]

    apl_classification = df_inhabited.filter(
        like="APL_"
    ).apply(
        lambda x: pd.cut(
            x,
            bins=apl_bins,
            labels=apl_categories
        )
    )

    apl_classification.apply(
        lambda x: x.value_counts(sort=False)
    )
    return apl_bins, apl_categories, apl_classification


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 3.3. Population distribution by accessibility level

    Assess the number and proportion of residents
    in each accessibility category across all scenarios.
    """)
    return


@app.cell
def _(apl_classification, df_inhabited):
    apl_population_by_category = apl_classification.apply(
        lambda x: df_inhabited["pop19"].groupby(
            x, observed=False
        ).sum()
    )

    apl_population_by_category.round(0).astype(int)
    return (apl_population_by_category,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    The proportion of residents
    """)
    return


@app.cell
def _(apl_population_by_category, df_inhabited):
    apl_population_pct = (
        apl_population_by_category
        / df_inhabited["pop19"].sum() * 100
    )

    apl_population_pct.round(2)
    return (apl_population_pct,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Compare population shares across scenarios
    for each positive accessibility category
    using fixed baseline thresholds.
    """)
    return


@app.cell
def _(apl_population_pct, plt):
    _fig, _axes = plt.subplots(
        2, 3,
        figsize=(15, 7)
    )

    _categories = ["Very low", "Low", "Moderate", "High", "Very high"]

    for _ax, _category in zip(_axes.flat, _categories):

        _values = apl_population_pct.loc[_category]

        _ax.bar(
            _values.index.str.replace("APL_", ""),
            _values,
            color=["#9e9e9e"] + ["#4682b4"] * 6
        )

        _ax.axhline(
            _values.iloc[0],
            color="gray",
            linestyle="--",
            linewidth=1
        )

        _ax.set_title(_category)
        _ax.set_ylabel("Population (%)")
        _ax.set_ylim(0, _values.max() * 1.15)
        _ax.tick_params(axis="x", rotation=45)
        _ax.grid(axis="y", alpha=0.2)

    _axes.flat[-1].set_visible(False)

    plt.tight_layout()
    _fig
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Compare population shares across scenarios
    for each positive accessibility category.
    """)
    return


@app.cell
def _(apl_population_pct, plt):
    _fig, _ax = plt.subplots(figsize=(12, 5))

    _colors = {
        "Very low": "#b2182b",
        "Low": "#ef8a62",
        "Moderate": "#999999",
        "High": "#67a9cf",
        "Very high": "#2166ac"
    }

    for _category, _color in _colors.items():

        _values = apl_population_pct.loc[_category]

        _ax.plot(
            _values.index.str.replace("APL_", ""),
            _values,
            marker="o",
            linewidth=2,
            color=_color,
            label=_category
        )

    _ax.set_xlabel("APL scenario")
    _ax.set_ylabel("Population (%)")
    _ax.set_title("Population share by accessibility category")
    _ax.legend(title="Accessibility level")
    _ax.grid(alpha=0.2)
    _ax.set_ylim(bottom=0)

    plt.tight_layout()
    _fig
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Compare the population size of each accessibility
    category with its baseline value.

    Positive values indicate an increase in category
    population, while negative values indicate a decrease.
    """)
    return


@app.cell
def _(apl_population_pct, plt, sns):
    apl_category_relative_change = (
        apl_population_pct
        .div(apl_population_pct["APL_Scen0"], axis=0)
        .sub(1)
        .mul(100)
    )

    plt.figure(figsize=(12, 5))

    sns.heatmap(
        apl_category_relative_change.drop(index="Zero"),
        annot=True,
        fmt="+.1f",
        cmap="RdBu_r",
        center=0,
        linewidths=0.5,
        cbar_kws={
            "label": "Relative population change (%)"
        }
    )

    plt.xlabel("APL scenario")
    plt.ylabel("Accessibility category")
    plt.title("Relative population change from baseline")

    plt.tight_layout()
    plt.gcf()
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    #### Low versus high accessibility

    Compare the population shares of two aggregated
    accessibility groups across scenarios:

    - Low accessibility: Very low + Low.
    - High accessibility: High + Very high.

    Population shares are calculated relative to
    the total resident population.

    Zero and Moderate accessibility categories are
    included in the denominator but are not displayed.
    """)
    return


@app.cell
def _(apl_population_pct, pd, plt):
    apl_low_high = pd.DataFrame({
        "Low accessibility":
            apl_population_pct.loc[["Very low", "Low"]].sum(),

        "High accessibility":
            apl_population_pct.loc[["High", "Very high"]].sum()
    })

    _fig, _ax = plt.subplots(figsize=(12, 5))

    apl_low_high.rename(
        index=lambda x: x.replace("APL_", "")
    ).plot(
        kind="bar",
        ax=_ax,
        color=["#b2182b", "#2166ac"],
        width=0.7
    )

    for _container in _ax.containers:
        _ax.bar_label(
            _container,
            fmt="%.1f%%",
            padding=3,
            fontsize=9
        )

    _ax.set_xlabel("APL scenario")
    _ax.set_ylabel("Population (%)")
    _ax.set_title("Low versus high cardiology accessibility")
    _ax.set_ylim(0, 100)
    _ax.tick_params(axis="x", rotation=0)
    _ax.legend()
    _ax.grid(axis="y", alpha=0.2)

    plt.tight_layout()
    _fig
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    #### 💡 Sensitivity to Sector 1 restrictions

    Scenario 1 has the strongest impact on the
    distribution of population across accessibility
    categories.

    The share of residents with low or very low
    accessibility increases from approximately 13.54%
    in the baseline scenario to 19.80% in Scenario 1,
    a difference of 6.26 percentage points.

    Other alternative scenarios produce considerably
    smaller increases.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 3.4. Accessibility by population size

    Investigate the distribution of accessibility levels
    across population size groups.

    Population shares are calculated within each
    population size group for each scenario.
    """)
    return


@app.cell
def _(apl_classification, df_inhabited, pd, population_groups):
    apl_population_by_size = pd.concat(
        {
            _scenario: pd.crosstab(
                population_groups,
                apl_classification[_scenario],
                values=df_inhabited["pop19"],
                aggfunc="sum",
                normalize="index",
                dropna=False
            ).mul(100)
            for _scenario in apl_classification.columns
        },
        names=["Scenario", "Population size group"]
    )

    apl_population_by_size.loc["APL_Scen0"].round(2)
    return (apl_population_by_size,)


@app.cell
def _(apl_categories, mo, population_groups):
    apl_size_selector = mo.ui.dropdown(
        options=population_groups.cat.categories.tolist(),
        value="1–100",
        label="Population size group"
    )

    apl_level_selector = mo.ui.dropdown(
        options=apl_categories,
        value="Very low",
        label="Accessibility level"
    )

    mo.hstack(
        [apl_size_selector, apl_level_selector],
        justify="start"
    )
    return apl_level_selector, apl_size_selector


@app.cell
def _(apl_level_selector, apl_population_by_size, apl_size_selector, plt):
    _values = apl_population_by_size.xs(
        apl_size_selector.value,
        level="Population size group"
    )[apl_level_selector.value]

    _fig, _ax = plt.subplots(figsize=(11, 5))

    _bars = _ax.bar(
        _values.index.str.replace("APL_", ""),
        _values,
        color=["#9e9e9e"] + ["#4682b4"] * 6
    )

    _ax.bar_label(
        _bars,
        fmt="%.2f%%",
        padding=4
    )

    _ax.axhline(
        _values.iloc[0],
        color="gray",
        linestyle="--",
        linewidth=1
    )

    _ax.set_title(
        f"{apl_level_selector.value} accessibility | "
        f"Population size: {apl_size_selector.value}"
    )

    _ax.set_xlabel("APL scenario")
    _ax.set_ylabel("Population within size group (%)")
    _ax.set_ylim(0, max(1, _values.max() * 1.15))
    _ax.grid(axis="y", alpha=0.2)

    plt.tight_layout()
    _fig
    return


@app.cell
def _(apl_categories, apl_population_by_size, apl_size_selector, plt):
    _selected = apl_population_by_size.xs(
        apl_size_selector.value,
        level="Population size group"
    )

    _plot_data = _selected[apl_categories].copy()
    _plot_data.index = _plot_data.index.str.replace("APL_", "")

    _fig, _ax = plt.subplots(figsize=(12, 6))

    _plot_data.plot(
        kind="bar",
        stacked=True,
        ax=_ax,
        width=0.8
    )

    _ax.set_title(
        f"Accessibility structure by scenario | Population size: {apl_size_selector.value}"
    )
    _ax.set_xlabel("APL scenario")
    _ax.set_ylabel("Population within size group (%)")
    _ax.set_ylim(0, 100)
    _ax.tick_params(axis="x", rotation=0)
    _ax.legend(
        title="Accessibility level",
        bbox_to_anchor=(1.02, 1),
        loc="upper left"
    )
    _ax.grid(axis="y", alpha=0.2)

    plt.tight_layout()
    _fig
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    #### 💡 Accessibility and population size

    Accessibility levels tend to increase with
    territorial population size.

    However, substantial differences exist between
    communes within the same population size group.

    Population size alone is insufficient to explain
    territorial inequalities in cardiology accessibility.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 4. Accessibility robustness and scenario sensitivity

    ### 4.1. APL sensitivity

    Assess territorial sensitivity using the maximum
    relative APL reduction from the baseline across
    all six alternative scenarios.

    Territories with zero baseline APL are excluded
    from relative sensitivity calculations.

    Territory shares are calculated relative to inhabited
    territories with positive baseline APL.

    Population shares are calculated relative to
    the total resident population.
    """)
    return


@app.cell
def _(apl_rel_diff):
    apl_max_loss = (-apl_rel_diff.min(axis=1)).clip(lower=0)

    apl_max_loss.describe(
        percentiles=[0.1, 0.25, 0.5, 0.75, 0.9, 0.95, 0.99]
    ).round(2)
    return (apl_max_loss,)


@app.cell
def _(apl_max_loss, plt):
    _fig, _ax = plt.subplots(figsize=(12, 5))

    _ax.hist(
        apl_max_loss.dropna(),
        bins=50,
        color="#4682b4",
        edgecolor="white"
    )

    _ax.axvline(
        apl_max_loss.median(),
        color="red",
        linestyle="--",
        label=f"Median: {apl_max_loss.median():.2f}%"
    )

    _ax.set_xlabel("Maximum relative APL reduction (%)")
    _ax.set_ylabel("Number of territories")
    _ax.set_title("Distribution of maximum APL reduction")
    _ax.legend()
    _ax.grid(axis="y", alpha=0.2)

    plt.tight_layout()
    _fig
    return


@app.cell
def _(apl_max_loss, df_inhabited, pd):
    pd.DataFrame([
        {
            "Loss threshold (%)": _threshold,
            "Territories": apl_max_loss.gt(_threshold).sum(),
            "Territories (%)":
                apl_max_loss.gt(_threshold).sum()
                / apl_max_loss.count() * 100,
            "Population":
                df_inhabited.loc[
                    apl_max_loss.gt(_threshold), "pop19"
                ].sum(),
            "Population (%)":
                df_inhabited.loc[
                    apl_max_loss.gt(_threshold), "pop19"
                ].sum()
                / df_inhabited["pop19"].sum() * 100
        }
        for _threshold in [5, 10, 15, 20, 25, 30, 50]
    ]).round(2)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    #### 💡 APL sensitivity

    In 5.32% of territories with positive baseline APL,
    accessibility decreases by more than 30% in at least
    one alternative scenario.

    These territories account for 22.10% of the total
    resident population.

    Extreme reductions exceeding 50% affect 140 territories
    with a combined population of 38,360 residents.

    These thresholds are exploratory and do not represent
    established criteria of critical accessibility loss.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 4.2. Accessibility category stability

    Assess the stability of accessibility categories
    by counting the number of alternative scenarios
    in which a territory changes its baseline category.

    The stability summary includes only inhabited
    territories with positive baseline APL.

    Geographical visualizations include all inhabited
    territories, including those with persistent
    zero accessibility.

    Category stability does not imply that APL values
    remain unchanged.
    """)
    return


@app.cell
def _(apl_classification, df_inhabited):
    apl_category_changes = apl_classification.drop(
        columns="APL_Scen0"
    ).apply(
        lambda x: x.ne(apl_classification["APL_Scen0"])
    )

    apl_changed_scenarios = apl_category_changes.sum(
        axis=1
    ).loc[df_inhabited["APL_Scen0"] > 0]

    apl_stability_summary = df_inhabited.groupby(
        apl_changed_scenarios
    ).agg(
        Territories=("CODGEO", "count"),
        Population=("pop19", "sum")
    )

    apl_stability_summary["Territories (%)"] = (
        apl_stability_summary["Territories"]
        / apl_stability_summary["Territories"].sum() * 100
    )

    apl_stability_summary["Population (%)"] = (
        apl_stability_summary["Population"]
        / apl_stability_summary["Population"].sum() * 100
    )

    apl_stability_summary.rename_axis(
        "Scenarios with category change"
    ).round(2)
    return (apl_changed_scenarios,)


@app.cell
def _(apl_classification, df_apl_geo, df_inhabited):
    df_stable_geo = df_apl_geo.merge(
        df_inhabited[["CODGEO"]].assign(
            Stable_category=apl_classification["APL_Scen0"]
            .astype("string")
            .where(apl_classification.nunique(axis=1).eq(1))
        ),
        on="CODGEO",
        how="inner",
        validate="one_to_one"
    )

    accessibility_colors = {
        "Zero": "#252525",
        "Very low": "#b2182b",
        "Low": "#ef8a62",
        "Moderate": "#fddc85",
        "High": "#67a9cf",
        "Very high": "#2166ac",
        "Other territories": "#e5e5e5"
    }
    return accessibility_colors, df_stable_geo


@app.cell
def _(apl_categories, df_stable_geo, mo):
    stable_region_options = {
        f"{_row.REG} — {_row.Region}": _row.REG
        for _row in df_stable_geo[
            ["REG", "Region"]
        ].drop_duplicates().sort_values("Region").itertuples()
    }

    stable_region_selector = mo.ui.dropdown(
        options=stable_region_options,
        value=next(iter(stable_region_options)),
        label="Region"
    )

    stable_category_selector = mo.ui.dropdown(
        options=apl_categories,
        value="Very high",
        label="Stable accessibility category"
    )

    mo.hstack([
        stable_region_selector,
        stable_category_selector
    ])
    return stable_category_selector, stable_region_selector


@app.cell
def _(
    df_stable_geo,
    geo_departments,
    np,
    pd,
    px,
    stable_category_selector,
    stable_region_selector,
):
    _category = stable_category_selector.value

    _data = df_stable_geo.assign(
        Selected=df_stable_geo["Stable_category"]
        .eq(_category).fillna(False)
    )

    _summary = (
        _data.groupby(
            ["REG", "Region", "DEP", "Department"],
            observed=True
        )
        .agg(
            Total_territories=("CODGEO", "count"),
            Stable_territories=("Selected", "sum")
        )
        .reset_index()
    )

    _summary["Stable_pct"] = (
        _summary["Stable_territories"]
        / _summary["Total_territories"] * 100
    )

    # Fixed percentage intervals
    _summary["Share_group"] = pd.cut(
        _summary["Stable_pct"],
        bins=[-np.inf, 0, 25, 50, 75, 100],
        labels=[
            "0%",
            ">0–25%",
            ">25–50%",
            ">50–75%",
            ">75–100%"
        ]
    )

    # Select region
    _map_data = _summary.loc[
        _summary["REG"].eq(stable_region_selector.value)
    ]

    _codes = set(_map_data["DEP"])

    _geo_subset = {
        "type": "FeatureCollection",
        "features": [
            _f for _f in geo_departments["features"]
            if _f["properties"]["code"] in _codes
        ]
    }

    # Create map
    _fig = px.choropleth(
        _map_data,
        geojson=_geo_subset,
        locations="DEP",
        featureidkey="properties.code",
        color="Share_group",
        color_discrete_map={
            "0%": "#e5e5e5",
            ">0–25%": "#c6dbef",
            ">25–50%": "#6baed6",
            ">50–75%": "#2171b5",
            ">75–100%": "#08306b"
        },
        category_orders={
            "Share_group": [
                "0%",
                ">0–25%",
                ">25–50%",
                ">50–75%",
                ">75–100%"
            ]
        },
        hover_name="Department",
        hover_data={
            "DEP": False,
            "Total_territories": True,
            "Stable_territories": True,
            "Stable_pct": ":.2f"
        },
        labels={
            "Total_territories": "Total territories",
            "Stable_territories": "Stable territories",
            "Stable_pct": "Stable territories (%)",
            "Share_group": "Share interval"
        },
        title=(
            f"{_map_data['Region'].iloc[0]} — "
            f"Stable {_category.lower()} accessibility"
        )
    )

    _fig.update_geos(
        fitbounds="locations",
        visible=False,
        projection_type="mercator"
    )

    _fig.update_traces(
        marker_line_width=0.8,
        marker_line_color="#888888"
    )

    _fig.update_layout(
        height=650,
        legend_title="Share of stable territories",
        margin=dict(l=0, r=0, t=50, b=0)
    )

    _fig
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    #### 💡 Accessibility category stability

    The summary table shows the number of territories
    and their population according to the number of
    alternative scenarios in which their baseline
    accessibility category changes.

    Among territories with positive baseline APL,
    71.24% retain their accessibility category across
    all scenarios, while 124 territories change their
    category in all six alternative scenarios.

    The interactive map explores the geographical
    distribution of stable accessibility categories,
    including persistent zero accessibility.

    For a selected region and accessibility category,
    the map displays the proportion of inhabited
    territories in each department that retain this
    category across all seven scenarios.

    Fixed percentage intervals (0%, 0–25%, 25–50%,
    50–75%, 75–100%) ensure comparability across
    regions and accessibility categories.

    Exact proportions and territory counts are
    available on hover.
    """)
    return


@app.cell
def _(df_stable_geo, mo):
    stable_department_options = {
        f"{_row.DEP} — {_row.Department}": _row.DEP
        for _row in df_stable_geo[
            ["DEP", "Department"]
        ].drop_duplicates().sort_values("DEP").itertuples()
    }

    stable_department_selector = mo.ui.dropdown(
        options=stable_department_options,
        value=next(iter(stable_department_options)),
        label="Department"
    )

    stable_department_selector
    return (stable_department_selector,)


@app.cell
def _(
    accessibility_colors,
    apl_categories,
    df_stable_geo,
    geo_communes,
    px,
    stable_department_selector,
):
    _map_data = df_stable_geo.loc[
        df_stable_geo["DEP"].eq(
            stable_department_selector.value
        )
    ].copy()

    _map_data["Map_category"] = (
        _map_data["Stable_category"]
        .fillna("Other territories")
    )

    _codes = set(_map_data["CODGEO"])

    _geo_subset = {
        "type": "FeatureCollection",
        "features": [
            _f for _f in geo_communes["features"]
            if _f["properties"]["code"] in _codes
        ]
    }

    _fig = px.choropleth(
        _map_data,
        geojson=_geo_subset,
        locations="CODGEO",
        featureidkey="properties.code",
        color="Map_category",
        color_discrete_map=accessibility_colors,
        category_orders={
            "Map_category": [
                *apl_categories,
                "Other territories"
            ]
        },
        hover_name="Commune",
        hover_data={
            "CODGEO": True,
            "pop19": ":,.0f",
            "APL_Scen0": ":.4f"
        },
        labels={
            "Map_category": "Stable accessibility",
            "pop19": "Population",
            "APL_Scen0": "Baseline APL"
        },
        title=(
            f"{_map_data['Department'].iloc[0]} — "
            "Stable accessibility categories"
        )
    )

    # Avoid duplicating commune geometries
    for _trace in _fig.data:
        _trace_codes = set(_trace.locations)

        _trace.geojson = {
            "type": "FeatureCollection",
            "features": [
                _f for _f in _geo_subset["features"]
                if _f["properties"]["code"] in _trace_codes
            ]
        }

    _fig.update_geos(
        fitbounds="locations",
        visible=False,
        projection_type="mercator"
    )

    _fig.update_traces(
        marker_line_width=0.3,
        marker_line_color="#999999"
    )

    _fig.update_layout(
        height=700,
        legend_title="Stable accessibility",
        margin=dict(l=0, r=0, t=50, b=0)
    )

    _fig
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    #### 💡 Spatial patterns of stable accessibility

    Stable accessibility categories exhibit visible
    spatial clustering at the commune level.

    The departmental map highlights areas of persistently
    high or low accessibility, as well as territories
    whose accessibility category depends on the scenario.

    These spatial patterns warrant further investigation
    in relation to territorial characteristics and
    the geographical distribution of healthcare supply.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    #### Territories sensitive to all scenarios

    Identify territories whose accessibility category
    changes in all six alternative scenarios.

    Examine the direction of category changes,
    population characteristics and geographical
    distribution across regions and departments.
    """)
    return


@app.cell
def _(apl_changed_scenarios, apl_classification, df_inhabited, np, pd):
    _sensitive_index = apl_changed_scenarios[
        apl_changed_scenarios.eq(6)
    ].index

    _codes = apl_classification.loc[_sensitive_index].apply(
        lambda x: x.cat.codes
    )

    apl_sensitive_all_drop = _codes.drop(
        columns="APL_Scen0"
    ).rsub(
        _codes["APL_Scen0"],
        axis=0
    )

    apl_sensitive_direction = pd.Series(
        np.select(
            [
                apl_sensitive_all_drop.gt(0).all(axis=1),
                apl_sensitive_all_drop.lt(0).all(axis=1)
            ],
            [
                "Consistent deterioration",
                "Consistent improvement"
            ],
            default="Mixed direction"
        ),
        index=_sensitive_index
    )

    df_inhabited.groupby(apl_sensitive_direction).agg(
        Territories=("CODGEO", "count"),
        Population=("pop19", "sum")
    )
    return (apl_sensitive_all_drop,)


@app.cell
def _(apl_sensitive_all_drop, df_apl_geo, df_inhabited):
    df_sensitive_all_geo = df_apl_geo.merge(
        df_inhabited.loc[
            apl_sensitive_all_drop.index, ["CODGEO"]
        ],
        on="CODGEO",
        how="inner",
        validate="one_to_one"
    )
    return (df_sensitive_all_geo,)


@app.cell
def _(df_sensitive_all_geo):
    df_sensitive_all_geo.groupby(
        ["REG", "Region"], observed=True
    ).agg(
        Territories=("CODGEO", "count"),
        Population=("pop19", "sum"),
        Mean_population=("pop19", "mean"),
        Median_population=("pop19", "median"),
        Min_population=("pop19", "min"),
        Max_population=("pop19", "max")
    ).sort_values(
        "Territories", ascending=False
    ).round(0)
    return


@app.cell
def _(df_sensitive_all_geo):
    df_sensitive_all_geo.groupby(
        ["Region", "DEP", "Department"], observed=True
    ).agg(
        Territories=("CODGEO", "count"),
        Population=("pop19", "sum"),
        Mean_population=("pop19", "mean"),
        Median_population=("pop19", "median"),
        Min_population=("pop19", "min"),
        Max_population=("pop19", "max")
    ).sort_values(
        "Territories", ascending=False
    ).round(0)
    return


@app.cell
def _(df_apl_geo, df_sensitive_all_geo):
    _sensitive = df_sensitive_all_geo.groupby(
        ["Region", "DEP", "Department"],
        observed=True
    ).agg(
        Sensitive_territories=("CODGEO", "count"),
        Sensitive_population=("pop19", "sum")
    )

    _total = df_apl_geo.loc[
        (df_apl_geo["pop19"] > 0)
        & (df_apl_geo["APL_Scen0"] > 0)
    ].groupby(
        ["Region", "DEP", "Department"],
        observed=True
    ).agg(
        Total_territories=("CODGEO", "count"),
        Total_population=("pop19", "sum")
    )

    sensitive_department_summary = _sensitive.join(_total)

    sensitive_department_summary["Territories (%)"] = (
        sensitive_department_summary["Sensitive_territories"]
        / sensitive_department_summary["Total_territories"] * 100
    )

    sensitive_department_summary["Population (%)"] = (
        sensitive_department_summary["Sensitive_population"]
        / sensitive_department_summary["Total_population"] * 100
    )

    sensitive_department_summary.sort_values(
        "Territories (%)", ascending=False
    ).round(2)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    #### 💡 Territories sensitive to all scenarios

    Territories sensitive to all six alternative scenarios
    are geographically concentrated, particularly in
    Île-de-France and the neighbouring department of Oise.

    However, the available data are insufficient to
    explain the underlying causes of their sensitivity.

    Further investigation would require additional
    territorial and healthcare supply characteristics.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 5. Geographical analysis

    ### 5.1. Communes with zero accessibility

    Identify communes with zero APL across all scenarios
    and examine their geographical distribution by department.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    > **⚠️ Note — Transport accessibility**
    >
    > Travel times are calculated for private cars
    > between commune town halls using INSEE's
    > Metric-OSRM routing tool and OpenStreetMap data.
    >
    > Public transport and walking are not considered.
    >
    > Zero APL may reflect limitations of the road-based
    > accessibility model rather than the absence of
    > actual healthcare access.
    >
    > Source: IRDES, Report No. 597 (2025),
    > Section 4.4.1, pp. 44–45, footnote 26.
    """)
    return


@app.cell
def _(df_apl_geo):
    zero_geo_data = df_apl_geo.loc[
        df_apl_geo["pop19"] > 0
    ].copy()

    zero_geo_data["Zero_all_scenarios"] = (
        zero_geo_data.filter(like="APL_").eq(0).all(axis=1)
    )

    zero_geo_data["Zero_population"] = (
        zero_geo_data["pop19"].where(
            zero_geo_data["Zero_all_scenarios"], 0
        )
    )

    zero_geo_data.loc[
        zero_geo_data["Zero_all_scenarios"]
    ]
    return (zero_geo_data,)


@app.cell
def _(zero_geo_data):
    def summarize_zero_accessibility(data, group_cols):

        summary = data.groupby(
            group_cols, observed=True
        ).agg(
            Total_territories=("CODGEO", "count"),
            Zero_territories=("Zero_all_scenarios", "sum"),
            Total_population=("pop19", "sum"),
            Zero_population=("Zero_population", "sum")
        ).reset_index()

        summary["Zero_territories_pct"] = (
            summary["Zero_territories"]
            / summary["Total_territories"] * 100
        )

        summary["Zero_population_pct"] = (
            summary["Zero_population"]
            / summary["Total_population"] * 100
        )

        return summary


    zero_by_region = summarize_zero_accessibility(
        zero_geo_data, ["REG", "Region"]
    )

    zero_by_department = summarize_zero_accessibility(
        zero_geo_data, ["REG", "Region", "DEP", "Department"]
    )

    zero_population_max = max(
        zero_by_region["Zero_population_pct"].max(),
        zero_by_department["Zero_population_pct"].max()
    )
    return zero_by_department, zero_by_region


@app.cell
def _(zero_by_region):
    zero_by_region.loc[
        zero_by_region["Zero_territories"] > 0
    ].sort_values(
        "Zero_territories", ascending=False
    ).round(2)
    return


@app.cell
def _(zero_by_department):
    zero_by_department.loc[
        zero_by_department["Zero_territories"] > 0
    ].sort_values(
        "Zero_territories", ascending=False
    ).round(2)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    > **⚠️ Note — Geographical coverage**
    >
    > The overview map focuses on mainland France,
    > Corsica and French Guiana, where territories with
    > persistent zero accessibility are located.
    >
    > No persistent zero APL values are observed in
    > Guadeloupe, Martinique or La Réunion.
    """)
    return


@app.cell
def _(mo):
    zero_area_selector = mo.ui.dropdown(
        options=["Mainland France", "Corsica", "French Guiana"],
        value="Mainland France",
        label="Geographical area"
    )

    zero_level_selector = mo.ui.dropdown(
        options=["Regions", "Departments"],
        value="Departments",
        label="Territorial level"
    )

    mo.hstack([
        zero_area_selector,
        zero_level_selector
    ])
    return zero_area_selector, zero_level_selector


@app.cell
def _(
    geo_departments,
    geo_regions,
    np,
    pd,
    px,
    zero_area_selector,
    zero_by_department,
    zero_by_region,
    zero_level_selector,
):
    if zero_level_selector.value == "Regions":
        _data = zero_by_region.copy()
        _geo = geo_regions
        _code = "REG"
        _name = "Region"
    else:
        _data = zero_by_department.copy()
        _geo = geo_departments
        _code = "DEP"
        _name = "Department"

    if zero_area_selector.value == "Mainland France":
        _mask = ~_data["REG"].isin(
            ["01", "02", "03", "04", "06", "94"]
        )
    elif zero_area_selector.value == "Corsica":
        _mask = _data["REG"].eq("94")
    else:
        _mask = _data["REG"].eq("03")

    _map_data = _data.loc[_mask].copy()

    # Fixed population share intervals
    _map_data["Share_group"] = pd.cut(
        _map_data["Zero_population_pct"],
        bins=[-np.inf, 0, 0.1, 1, 5, 10, np.inf],
        labels=[
            "0%",
            ">0–0.1%",
            ">0.1–1%",
            ">1–5%",
            ">5–10%",
            ">10%"
        ]
    )

    _colors = {
        "0%": "#e5e5e5",
        ">0–0.1%": "#fcbba1",
        ">0.1–1%": "#fc9272",
        ">1–5%": "#fb6a4a",
        ">5–10%": "#cb181d",
        ">10%": "#67000d"
    }

    _codes = set(_map_data[_code])

    _geo_subset = {
        "type": "FeatureCollection",
        "features": [
            _f for _f in _geo["features"]
            if _f["properties"]["code"] in _codes
        ]
    }

    _fig = px.choropleth(
        _map_data,
        geojson=_geo_subset,
        locations=_code,
        featureidkey="properties.code",
        color="Share_group",
        color_discrete_map=_colors,
        category_orders={
            "Share_group": list(_colors)
        },
        hover_name=_name,
        hover_data={
            _code: False,
            "Total_territories": True,
            "Zero_territories": True,
            "Zero_territories_pct": ":.2f",
            "Total_population": ":,.0f",
            "Zero_population": ":,.0f",
            "Zero_population_pct": ":.3f"
        },
        labels={
            "Total_territories": "Total territories",
            "Zero_territories": "Zero APL territories",
            "Zero_territories_pct": "Zero APL territories (%)",
            "Total_population": "Total population",
            "Zero_population": "Affected population",
            "Zero_population_pct": "Affected population (%)",
            "Share_group": "Population share interval"
        },
        title=(
            "Persistent zero cardiology accessibility — "
            f"{zero_area_selector.value}"
        )
    )

    _fig.update_geos(
        fitbounds="locations",
        visible=False,
        projection_type="mercator"
    )

    _fig.update_traces(
        marker_line_width=0.6,
        marker_line_color="#999999"
    )

    _fig.update_layout(
        height=650,
        legend_title="Affected population (%)",
        margin=dict(l=0, r=0, t=50, b=0)
    )

    _fig
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    > **⚠️ Note — Department selection**
    >
    > Only departments containing at least one inhabited
    > commune with zero APL across all scenarios are
    > available in the dropdown.
    """)
    return


@app.cell
def _(mo, zero_by_department):
    zero_department_options = {
        f"{_row.DEP} — {_row.Department}": _row.DEP
        for _row in zero_by_department.loc[
            zero_by_department["Zero_territories"] > 0
        ].sort_values("DEP").itertuples()
    }

    zero_department_selector = mo.ui.dropdown(
        options=zero_department_options,
        value=next(iter(zero_department_options)),
        label="Department"
    )

    zero_department_selector
    return (zero_department_selector,)


@app.cell
def _(geo_communes, np, px, zero_department_selector, zero_geo_data):
    _map_data = zero_geo_data.loc[
        zero_geo_data["DEP"].eq(
            zero_department_selector.value
        )
    ].copy()

    _map_data["Accessibility"] = np.where(
        _map_data["Zero_all_scenarios"],
        "Persistent zero APL",
        "Other territories"
    )

    _codes = set(_map_data["CODGEO"])

    _geo_subset = {
        "type": "FeatureCollection",
        "features": [
            _f for _f in geo_communes["features"]
            if _f["properties"]["code"] in _codes
        ]
    }

    _fig = px.choropleth(
        _map_data,
        geojson=_geo_subset,
        locations="CODGEO",
        featureidkey="properties.code",
        color="Accessibility",
        color_discrete_map={
            "Persistent zero APL": "#b2182b",
            "Other territories": "#e5e5e5"
        },
        hover_name="Commune",
        hover_data={
            "CODGEO": True,
            "pop19": ":,.0f",
            "APL_Scen0": ":.4f"
        },
        labels={
            "pop19": "Population",
            "APL_Scen0": "Baseline APL"
        },
        title=(
            f"{_map_data['Department'].iloc[0]} — "
            "Persistent zero cardiology accessibility"
        )
    )

    # Avoid duplicating geometries
    for _trace in _fig.data:
        _trace_codes = set(_trace.locations)

        _trace.geojson = {
            "type": "FeatureCollection",
            "features": [
                _f for _f in _geo_subset["features"]
                if _f["properties"]["code"] in _trace_codes
            ]
        }

    _fig.update_geos(
        fitbounds="locations",
        visible=False,
        projection_type="mercator"
    )

    _fig.update_traces(
        marker_line_width=0.3,
        marker_line_color="#999999"
    )

    _fig.update_layout(
        height=700,
        legend_title="Accessibility",
        margin=dict(l=0, r=0, t=50, b=0)
    )

    _fig
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    #### 💡 Geographical concentration of zero accessibility

    Persistent zero cardiology accessibility affects
    152 inhabited territories and 88,396 residents.

    The largest numbers of affected communes are found
    in Provence-Alpes-Côte d’Azur and Corsica, while
    French Guiana has the largest affected population.

    The observed geographical distribution suggests
    that insularity, mountainous terrain and road network
    limitations may contribute to zero accessibility.

    However, additional data are required to distinguish
    the effects of geographical isolation, transport
    modelling and the absence of accessible healthcare supply.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 5.2. Geographical distribution of low accessibility

    Investigate the geographical distribution of territories
    with low and very low baseline cardiology accessibility.

    Assess the number and proportion of affected territories
    and residents across regions and departments.
    """)
    return


@app.cell
def _(apl_classification, df_apl_geo, df_inhabited):
    low_geo_data = df_apl_geo.merge(
        df_inhabited[["CODGEO"]].assign(
            Baseline_category=apl_classification["APL_Scen0"]
        ),
        on="CODGEO",
        how="inner",
        validate="one_to_one"
    )

    low_geo_data["Low_accessibility"] = (
        low_geo_data["Baseline_category"].isin(
            ["Very low", "Low"]
        )
    )

    low_geo_data["Low_population"] = (
        low_geo_data["pop19"].where(
            low_geo_data["Low_accessibility"], 0
        )
    )
    return (low_geo_data,)


@app.cell
def _(low_geo_data):
    def summarize_low_accessibility(data, group_cols):

        summary = data.groupby(
            group_cols, observed=True
        ).agg(
            Total_territories=("CODGEO", "count"),
            Low_territories=("Low_accessibility", "sum"),
            Total_population=("pop19", "sum"),
            Low_population=("Low_population", "sum")
        ).reset_index()

        summary["Low_territories_pct"] = (
            summary["Low_territories"]
            / summary["Total_territories"] * 100
        )

        summary["Low_population_pct"] = (
            summary["Low_population"]
            / summary["Total_population"] * 100
        )

        return summary


    low_by_region = summarize_low_accessibility(
        low_geo_data, ["REG", "Region"]
    )

    low_by_department = summarize_low_accessibility(
        low_geo_data, ["REG", "Region", "DEP", "Department"]
    )
    return low_by_department, low_by_region


@app.cell
def _(mo):
    low_area_selector = mo.ui.dropdown(
        options=[
            "Mainland France",
            "Corsica",
            "French Guiana",
            "Guadeloupe",
            "Martinique",
            "La Réunion"
        ],
        value="Mainland France",
        label="Geographical area"
    )

    low_level_selector = mo.ui.dropdown(
        options=["Regions", "Departments"],
        value="Departments",
        label="Territorial level"
    )

    mo.hstack([
        low_area_selector,
        low_level_selector
    ])
    return low_area_selector, low_level_selector


@app.cell
def _(
    geo_departments,
    geo_regions,
    low_area_selector,
    low_by_department,
    low_by_region,
    low_level_selector,
    np,
    pd,
    px,
):
    if low_level_selector.value == "Regions":
        _data = low_by_region.copy()
        _geo = geo_regions
        _code = "REG"
        _name = "Region"
    else:
        _data = low_by_department.copy()
        _geo = geo_departments
        _code = "DEP"
        _name = "Department"

    if low_area_selector.value == "Mainland France":
        _mask = ~_data["REG"].isin(
            ["01", "02", "03", "04", "06", "94"]
        )
    else:
        _region_codes = {
            "Corsica": "94",
            "French Guiana": "03",
            "Guadeloupe": "01",
            "Martinique": "02",
            "La Réunion": "04"
        }

        _mask = _data["REG"].eq(
            _region_codes[low_area_selector.value]
        )

    _map_data = _data.loc[_mask].copy()

    _map_data["Share_group"] = pd.cut(
        _map_data["Low_population_pct"],
        bins=[-np.inf, 0, 25, 50, 75, 100],
        labels=[
            "0%",
            ">0–25%",
            ">25–50%",
            ">50–75%",
            ">75–100%"
        ]
    )

    _colors = {
        "0%": "#e5e5e5",
        ">0–25%": "#fcbba1",
        ">25–50%": "#fb6a4a",
        ">50–75%": "#cb181d",
        ">75–100%": "#67000d"
    }

    _codes = set(_map_data[_code])

    _geo_subset = {
        "type": "FeatureCollection",
        "features": [
            _f for _f in _geo["features"]
            if _f["properties"]["code"] in _codes
        ]
    }

    _fig = px.choropleth(
        _map_data,
        geojson=_geo_subset,
        locations=_code,
        featureidkey="properties.code",
        color="Share_group",
        color_discrete_map=_colors,
        category_orders={
            "Share_group": list(_colors)
        },
        hover_name=_name,
        hover_data={
            _code: False,
            "Total_territories": True,
            "Low_territories": True,
            "Low_territories_pct": ":.2f",
            "Total_population": ":,.0f",
            "Low_population": ":,.0f",
            "Low_population_pct": ":.2f"
        },
        labels={
            "Total_territories": "Total territories",
            "Low_territories": "Low accessibility territories",
            "Low_territories_pct": "Affected territories (%)",
            "Total_population": "Total population",
            "Low_population": "Affected population",
            "Low_population_pct": "Affected population (%)",
            "Share_group": "Population share interval"
        },
        title=(
            "Low cardiology accessibility — "
            f"{low_area_selector.value}"
        )
    )

    _fig.update_geos(
        fitbounds="locations",
        visible=False,
        projection_type="mercator"
    )

    _fig.update_traces(
        marker_line_width=0.6,
        marker_line_color="#999999"
    )

    _fig.update_layout(
        height=650,
        legend_title="Affected population (%)",
        margin=dict(l=0, r=0, t=50, b=0)
    )

    _fig
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    > **⚠️ Note — Department selection**
    >
    > Only departments containing at least one inhabited
    > commune with low or very low baseline accessibility
    > are available in the dropdown.
    """)
    return


@app.cell
def _(low_by_department, mo):
    low_department_options = {
        f"{_row.DEP} — {_row.Department}": _row.DEP
        for _row in low_by_department.loc[
            low_by_department["Low_territories"] > 0
        ].sort_values("DEP").itertuples()
    }

    low_department_selector = mo.ui.dropdown(
        options=low_department_options,
        value=next(iter(low_department_options)),
        label="Department"
    )

    low_department_selector
    return (low_department_selector,)


@app.cell
def _(geo_communes, low_department_selector, low_geo_data, px):
    _map_data = low_geo_data.loc[
        low_geo_data["DEP"].eq(
            low_department_selector.value
        )
    ].copy()

    _map_data["Map_category"] = (
        _map_data["Baseline_category"]
        .astype("string")
        .where(
            _map_data["Low_accessibility"],
            "Other territories"
        )
    )

    _codes = set(_map_data["CODGEO"])

    _geo_subset = {
        "type": "FeatureCollection",
        "features": [
            _f for _f in geo_communes["features"]
            if _f["properties"]["code"] in _codes
        ]
    }

    _fig = px.choropleth(
        _map_data,
        geojson=_geo_subset,
        locations="CODGEO",
        featureidkey="properties.code",
        color="Map_category",
        color_discrete_map={
            "Very low": "#b2182b",
            "Low": "#ef8a62",
            "Other territories": "#e5e5e5"
        },
        category_orders={
            "Map_category": [
                "Very low",
                "Low",
                "Other territories"
            ]
        },
        hover_name="Commune",
        hover_data={
            "CODGEO": True,
            "pop19": ":,.0f",
            "APL_Scen0": ":.4f",
            "Baseline_category": True,
            "Map_category": False
        },
        labels={
            "Map_category": "Accessibility",
            "pop19": "Population",
            "APL_Scen0": "Baseline APL",
            "Baseline_category": "Baseline category"
        },
        title=(
            f"{_map_data['Department'].iloc[0]} — "
            "Low cardiology accessibility"
        )
    )

    # Avoid duplicating commune geometries
    for _trace in _fig.data:
        _trace_codes = set(_trace.locations)

        _trace.geojson = {
            "type": "FeatureCollection",
            "features": [
                _f for _f in _geo_subset["features"]
                if _f["properties"]["code"] in _trace_codes
            ]
        }

    _fig.update_geos(
        fitbounds="locations",
        visible=False,
        projection_type="mercator"
    )

    _fig.update_traces(
        marker_line_width=0.3,
        marker_line_color="#999999"
    )

    _fig.update_layout(
        height=700,
        legend_title="Accessibility",
        margin=dict(l=0, r=0, t=50, b=0)
    )

    _fig
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    #### 💡 Spatial distribution of low accessibility

    At the regional level, aggregated indicators suggest
    a continuous geographical zone of low accessibility.

    However, department- and commune-level maps reveal
    a more dispersed and heterogeneous spatial distribution,
    even within the most affected territories.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 5.3. Accessibility in small communes

    Explore the geographical distribution of baseline
    cardiology accessibility in communes with up to
    500 inhabitants.

    Compare average APL across departments within
    a selected region and individual accessibility
    categories within a selected department.
    """)
    return


@app.cell
def _(apl_bins, apl_categories, low_geo_data, pd):
    small_geo_data = low_geo_data.loc[
        low_geo_data["pop19"].between(1, 500)
    ].copy()

    small_department_summary = (
        low_geo_data[
            ["REG", "Region", "DEP", "Department"]
        ].drop_duplicates()
        .merge(
            small_geo_data.groupby(
                ["REG", "DEP"], observed=True
            ).agg(
                Small_communes=("CODGEO", "count"),
                Population=("pop19", "sum"),
                Mean_APL=("APL_Scen0", "mean")
            ).reset_index(),
            on=["REG", "DEP"],
            how="left"
        )
    )

    small_department_summary["Mean_category"] = pd.cut(
        small_department_summary["Mean_APL"],
        bins=apl_bins,
        labels=apl_categories
    ).astype("string").fillna("No small communes")

    small_department_summary[
        ["Small_communes", "Population"]
    ] = small_department_summary[
        ["Small_communes", "Population"]
    ].fillna(0).astype(int)
    return small_department_summary, small_geo_data


@app.cell
def _(mo, small_department_summary):
    small_region_options = {
        f"{_row.REG} — {_row.Region}": _row.REG
        for _row in small_department_summary[
            ["REG", "Region"]
        ].drop_duplicates().sort_values("Region").itertuples()
    }

    small_region_selector = mo.ui.dropdown(
        options=small_region_options,
        value=next(iter(small_region_options)),
        label="Region"
    )
    return (small_region_selector,)


@app.cell
def _(mo, small_department_summary, small_region_selector):
    small_department_options = {
        f"{_row.DEP} — {_row.Department}": _row.DEP
        for _row in small_department_summary.loc[
            small_department_summary["REG"].eq(
                small_region_selector.value
            )
        ].sort_values("Department").itertuples()
    }

    small_department_selector = mo.ui.dropdown(
        options=small_department_options,
        value=next(iter(small_department_options)),
        label="Department"
    )

    mo.hstack([
        small_region_selector,
        small_department_selector
    ], widths="equal")
    return (small_department_selector,)


@app.cell
def _(accessibility_colors, apl_categories, px):
    def plot_small_accessibility_map(
        data, geojson, code, name, title, hover_data
    ):

        codes = set(data[code])

        geo_subset = {
            "type": "FeatureCollection",
            "features": [
                f for f in geojson["features"]
                if f["properties"]["code"] in codes
            ]
        }

        fig = px.choropleth(
            data,
            geojson=geo_subset,
            locations=code,
            featureidkey="properties.code",
            color="Map_category",
            color_discrete_map={
                **accessibility_colors,
                "No small communes": "#e5e5e5"
            },
            category_orders={
                "Map_category": [
                    *apl_categories,
                    "No small communes",
                    "Other territories"
                ]
            },
            hover_name=name,
            hover_data=hover_data,
            labels={
                "Map_category": "Accessibility",
                "pop19": "Population",
                "APL_Scen0": "Baseline APL",
                "Mean_APL": "Mean APL",
                "Small_communes": "Small communes"
            },
            title=title
        )

        for trace in fig.data:
            trace_codes = set(trace.locations)

            trace.geojson = {
                "type": "FeatureCollection",
                "features": [
                    f for f in geo_subset["features"]
                    if f["properties"]["code"] in trace_codes
                ]
            }

        fig.update_geos(
            fitbounds="locations",
            visible=False,
            projection_type="mercator"
        )

        fig.update_traces(
            marker_line_width=0.4,
            marker_line_color="#999999"
        )

        fig.update_layout(
            height=500,
            autosize=True,
            legend=dict(
                orientation="h",
                y=-0.05
            ),
            legend_title="",
            margin=dict(l=0, r=0, t=50, b=70)
        )

        return fig

    return (plot_small_accessibility_map,)


@app.cell
def _(
    geo_communes,
    geo_departments,
    low_geo_data,
    mo,
    plot_small_accessibility_map,
    small_department_selector,
    small_department_summary,
    small_region_selector,
):
    _region_data = small_department_summary.loc[
        small_department_summary["REG"].eq(
            small_region_selector.value
        )
    ].copy()

    _region_data["Map_category"] = (
        _region_data["Mean_category"]
    )

    _region_fig = plot_small_accessibility_map(
        _region_data,
        geo_departments,
        "DEP",
        "Department",
        _region_data["Region"].iloc[0],
        {
            "DEP": False,
            "Small_communes": True,
            "Population": ":,.0f",
            "Mean_APL": ":.4f"
        }
    )

    _department_data = low_geo_data.loc[
        low_geo_data["DEP"].eq(
            small_department_selector.value
        )
    ].copy()

    _department_data["Map_category"] = (
        _department_data["Baseline_category"]
        .astype("string")
        .where(
            _department_data["pop19"].between(1, 500),
            "Other territories"
        )
    )

    _department_fig = plot_small_accessibility_map(
        _department_data,
        geo_communes,
        "CODGEO",
        "Commune",
        _department_data["Department"].iloc[0],
        {
            "CODGEO": True,
            "pop19": ":,.0f",
            "APL_Scen0": ":.4f"
        }
    )

    mo.hstack(
        [
            mo.as_html(_region_fig),
            mo.as_html(_department_fig)
        ],
        widths="equal"
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    > **⚠️ Note — Map interpretation**
    >
    > Both maps describe baseline cardiology accessibility
    > in inhabited communes with up to 500 residents.
    >
    > The regional map displays the accessibility category
    > of the unweighted mean APL of small communes within
    > each department.
    >
    > The departmental map displays individual accessibility
    > categories of small communes.
    >
    > Grey indicates departments without small communes
    > or individual communes outside the selected
    > population size group.
    """)
    return


@app.cell
def _(apl_categories, px, small_geo_data):
    small_accessibility_summary = small_geo_data.groupby(
        "Baseline_category",
        observed=False
    ).agg(
        Territories=("CODGEO", "count"),
        Population=("pop19", "sum")
    ).reindex(apl_categories)

    small_accessibility_summary["Territories (%)"] = (
        small_accessibility_summary["Territories"]
        / small_accessibility_summary["Territories"].sum() * 100
    )

    small_accessibility_summary["Population (%)"] = (
        small_accessibility_summary["Population"]
        / small_accessibility_summary["Population"].sum() * 100
    )

    small_accessibility_plot = (
        small_accessibility_summary[
            ["Territories (%)", "Population (%)"]
        ]
        .reset_index()
        .melt(
            id_vars="Baseline_category",
            var_name="Metric",
            value_name="Share"
        )
    )

    fig = px.bar(
        small_accessibility_plot,
        x="Baseline_category",
        y="Share",
        color="Metric",
        barmode="group",
        labels={
            "Baseline_category": "Accessibility category",
            "Share": "Share (%)",
            "Metric": ""
        },
        title="Accessibility distribution in communes with up to 500 inhabitants"
    )

    fig.update_layout(
        xaxis_title="Accessibility category",
        yaxis_title="Share (%)",
        legend_title="",
        height=500
    )

    fig
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    #### 💡 Accessibility diversity in small communes

    Although low accessibility is more frequent among
    small communes, all accessibility categories
    are represented.

    Approximately 30% of their residents have high
    or very high cardiology accessibility.

    Population size alone does not determine
    the accessibility level of a commune.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 5.4. Accessibility in large communes

    Explore the geographical distribution of baseline
    cardiology accessibility in territories with more
    than 50,000 inhabitants.

    Compare average APL across departments and individual
    accessibility categories within selected departments.
    """)
    return


@app.cell
def _(apl_bins, apl_categories, low_geo_data, pd):
    large_geo_data = low_geo_data.loc[
        low_geo_data["pop19"] > 50000
    ].copy()

    large_department_summary = (
        low_geo_data[
            ["REG", "Region", "DEP", "Department"]
        ].drop_duplicates()
        .merge(
            large_geo_data.groupby(
                ["REG", "DEP"], observed=True
            ).agg(
                Large_communes=("CODGEO", "count"),
                Population=("pop19", "sum"),
                Mean_APL=("APL_Scen0", "mean")
            ).reset_index(),
            on=["REG", "DEP"],
            how="left"
        )
    )

    large_department_summary["Mean_category"] = pd.cut(
        large_department_summary["Mean_APL"],
        bins=apl_bins,
        labels=apl_categories
    ).astype("string").fillna("Other territories")

    large_department_summary[
        ["Large_communes", "Population"]
    ] = large_department_summary[
        ["Large_communes", "Population"]
    ].fillna(0).astype(int)
    return large_department_summary, large_geo_data


@app.cell
def _(large_geo_data, mo):
    large_region_options = {
        f"{_row.REG} — {_row.Region}": _row.REG
        for _row in large_geo_data[
            ["REG", "Region"]
        ].drop_duplicates().sort_values("Region").itertuples()
    }

    large_region_selector = mo.ui.dropdown(
        options=large_region_options,
        value=next(iter(large_region_options)),
        label="Region"
    )
    return (large_region_selector,)


@app.cell
def _(large_department_summary, large_region_selector, mo):
    large_department_options = {
        f"{_row.DEP} — {_row.Department}": _row.DEP
        for _row in large_department_summary.loc[
            large_department_summary["REG"].eq(
                large_region_selector.value
            )
            & large_department_summary["Large_communes"].gt(0)
        ].sort_values("Department").itertuples()
    }

    large_department_selector = mo.ui.dropdown(
        options=large_department_options,
        value=next(iter(large_department_options)),
        label="Department"
    )

    mo.hstack([
        large_region_selector,
        large_department_selector
    ], widths="equal")
    return (large_department_selector,)


@app.cell
def _(
    geo_communes,
    geo_departments,
    large_department_selector,
    large_department_summary,
    large_region_selector,
    low_geo_data,
    mo,
    plot_small_accessibility_map,
):
    _region_data = large_department_summary.loc[
        large_department_summary["REG"].eq(
            large_region_selector.value
        )
    ].copy()

    _region_data["Map_category"] = (
        _region_data["Mean_category"]
    )

    _region_fig = plot_small_accessibility_map(
        _region_data,
        geo_departments,
        "DEP",
        "Department",
        _region_data["Region"].iloc[0],
        {
            "DEP": False,
            "Large_communes": True,
            "Population": ":,.0f",
            "Mean_APL": ":.4f"
        }
    )

    _department_data = low_geo_data.loc[
        low_geo_data["DEP"].eq(
            large_department_selector.value
        )
    ].copy()

    _department_data["Map_category"] = (
        _department_data["Baseline_category"]
        .astype("string")
        .where(
            _department_data["pop19"] > 50000,
            "Other territories"
        )
    )

    _department_fig = plot_small_accessibility_map(
        _department_data,
        geo_communes,
        "CODGEO",
        "Commune",
        _department_data["Department"].iloc[0],
        {
            "CODGEO": True,
            "pop19": ":,.0f",
            "APL_Scen0": ":.4f"
        }
    )

    mo.hstack(
        [
            mo.as_html(_region_fig),
            mo.as_html(_department_fig)
        ],
        widths="equal"
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    > **⚠️ Note — Map interpretation**
    >
    > Both maps describe baseline cardiology accessibility
    > in territories with more than 50,000 inhabitants,
    > including eligible municipal districts.
    >
    > The regional map displays the accessibility category
    > of their unweighted mean APL within each department.
    >
    > The departmental map displays individual accessibility
    > categories of these territories.
    >
    > Grey indicates departments without large territories
    > or individual territories outside the selected
    > population size group.
    >
    > Only regions and departments containing at least
    > one territory with more than 50,000 inhabitants
    > are available in the dropdowns.
    """)
    return


@app.cell
def _(apl_categories, large_geo_data, px):
    large_accessibility_summary = large_geo_data.groupby(
        "Baseline_category",
        observed=False
    ).agg(
        Territories=("CODGEO", "count"),
        Population=("pop19", "sum")
    ).reindex(apl_categories).fillna(0)

    large_accessibility_summary["Territories (%)"] = (
        large_accessibility_summary["Territories"]
        / large_accessibility_summary["Territories"].sum() * 100
    )

    large_accessibility_summary["Population (%)"] = (
        large_accessibility_summary["Population"]
        / large_accessibility_summary["Population"].sum() * 100
    )

    large_accessibility_plot = (
        large_accessibility_summary[
            ["Territories (%)", "Population (%)"]
        ]
        .reset_index()
        .melt(
            id_vars="Baseline_category",
            var_name="Metric",
            value_name="Share"
        )
    )

    _fig = px.bar(
        large_accessibility_plot,
        x="Baseline_category",
        y="Share",
        color="Metric",
        barmode="group",
        labels={
            "Baseline_category": "Accessibility category",
            "Share": "Share (%)",
            "Metric": ""
        },
        category_orders={
            "Baseline_category": apl_categories
        },
        title="Accessibility distribution in territories with more than 50,000 inhabitants"
    )

    _fig.update_layout(
        legend_title="",
        height=500
    )

    _fig
    return (large_accessibility_summary,)


@app.cell
def _(large_accessibility_summary):
    large_accessibility_summary.round(2)
    return


@app.cell
def _(large_geo_data):
    large_geo_data.loc[
        large_geo_data["Baseline_category"].eq("Moderate"),
        ["CODGEO", "Commune", "Department", "Region",
         "pop19", "APL_Scen0"]
    ]
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    #### 💡 Accessibility in large communes

    Among the 152 territories with more than 50,000
    inhabitants, 151 have high or very high baseline
    cardiology accessibility, accounting for 99.63%
    of their population.

    Beauvais (Oise, Hauts-de-France) is the only
    exception, with moderate accessibility.

    None of these territories have low, very low
    or zero baseline accessibility.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 6. Conclusions and further research

    ### 6.1. Main findings

    The exploratory analysis reveals substantial territorial
    inequalities in potential access to cardiologists in France.

    - Persistent zero accessibility affects 152 inhabited
      territories and 88,396 residents.

    - In the baseline scenario, approximately 13.54% of
      residents live in territories with low or very low
      accessibility.

    - Restricting healthcare supply to Sector 1 physicians
      aged 70 or younger increases this proportion to 19.80%.

    - Accessibility generally increases with territorial
      population size. However, population size alone
      does not explain accessibility differences.

    - Among territories with more than 50,000 inhabitants,
      99.63% of residents have high or very high baseline
      accessibility.

    - Among territories with positive baseline APL,
      71.24% retain their accessibility category across
      all seven scenarios.

    - Geographical aggregation masks local inequalities.
      Regional and departmental indicators should therefore
      be complemented by commune-level analysis.

    ### 6.2. Contribution to the DataViz project

    The analysis provides a methodological and analytical
    foundation for an interactive visualization of cardiology
    accessibility.

    The proposed DataViz should allow users to:

    - Explore key accessibility indicators.
    - Distinguish territorial and population distributions.
    - Compare accessibility levels across APL scenarios.
    - Investigate inequalities by population size.
    - Identify territories with persistent zero or low
      accessibility.
    - Explore geographical patterns at regional,
      departmental and commune levels.
    - Examine the stability of accessibility categories.

    The notebook provides working visualization prototypes
    for these analytical dimensions.

    ### 6.3. Methodological limitations

    - The analysis is based on healthcare and population
      data from 2019.
    - APL measures potential rather than actual access
      to healthcare.
    - Accessibility categories are relative and do not
      represent clinically established shortage thresholds.
    - Scenario differences reflect alternative calculation
      assumptions, not temporal changes.
    - Road-based travel time modelling may not adequately
      represent accessibility in geographically isolated areas.
    - The available data support descriptive analysis
      but are insufficient to establish causal relationships.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 7. Principaux résultats (Version française)

    L’analyse de l’accessibilité potentielle localisée
    (APL) aux cardiologues met en évidence plusieurs
    dimensions des inégalités territoriales en France.

    ### Chiffres clés

    - 152 territoires habités, représentant 88 396 habitants,
      présentent une APL nulle dans les sept scénarios.

    - Dans le scénario de référence, 13,54 % de la population
      réside dans des territoires où l’accessibilité est
      faible ou très faible.

    - Cette proportion atteint 19,80 % lorsque l’offre
      de soins est limitée aux cardiologues de secteur 1
      âgés de 70 ans ou moins.

    ### Accessibilité et taille des communes

    L’accessibilité tend à augmenter avec la taille
    de la population des communes. Cependant, la taille
    de la population ne suffit pas à expliquer les écarts
    d’accessibilité.

    Parmi les territoires de plus de 50 000 habitants,
    151 sur 152 présentent une accessibilité élevée
    ou très élevée dans le scénario de référence.

    ### Sensibilité aux scénarios

    Le scénario limitant l’offre de soins aux cardiologues
    de secteur 1 a le plus fort impact sur l’accessibilité.

    Toutefois, 71,24 % des territoires habités ayant
    une APL initiale positive conservent leur catégorie
    d’accessibilité dans les sept scénarios.

    ### Répartition géographique

    L’analyse à différentes échelles géographiques met
    en évidence une forte hétérogénéité territoriale.

    Les indicateurs agrégés à l’échelle régionale
    ou départementale peuvent masquer des disparités
    importantes entre communes.

    ### Proposition de DataViz

    Les visualisations interactives développées dans
    ce notebook permettent d’explorer :

    - les chiffres clés de l’accessibilité ;
    - les écarts entre les différents scénarios ;
    - les inégalités selon la taille des communes ;
    - la stabilité des catégories d’accessibilité ;
    - la répartition géographique à l’échelle des régions,
      des départements et des communes.

    ### Précautions d’interprétation

    Les données analysées correspondent à l’année 2019.

    L’APL mesure une accessibilité potentielle et non
    le recours effectif aux soins.

    Les catégories d’accessibilité utilisées sont relatives
    et ne constituent pas des seuils officiels permettant
    de définir un déficit d’offre de soins.
    """)
    return


@app.cell
def _():
    return


if __name__ == "__main__":
    app.run()
