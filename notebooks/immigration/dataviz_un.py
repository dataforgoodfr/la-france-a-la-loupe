import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo

    return


@app.cell
def _():
    import pandas as pd
    df = pd.read_excel("notebooks/immigration/Eurostat_population_nee_etranger.xlsx")  # chemin depuis là où tu as lancé marimo
    df
    return


if __name__ == "__main__":
    app.run()
