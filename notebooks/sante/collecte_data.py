import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium")


@app.cell
def _():
    import io
    import json
    import xml.etree.ElementTree as ET
    from datetime import datetime
    from pathlib import Path
    from urllib.request import Request, urlopen

    import marimo as mo
    import pandas as pd

    return ET, Path, Request, io, json, mo, pd, urlopen


@app.cell
def _(mo):
    mo.md(r"""
    # Collecte des données : le coût de la santé en France

    1. Choisis les sources.
    2. Clique sur **Lancer la collecte**.
    3. Vérifie le journal puis l'aperçu.

    Les fichiers sont enregistrés dans `data/raw/`.
    """)
    return


@app.cell
def _(Path, Request, urlopen):
    DOSSIER = Path("data/raw")

    def telecharger(url: str) -> bytes:
        requete = Request(url, headers={"User-Agent": "collecte-sante/1.0"})
        with urlopen(requete, timeout=120) as reponse:
            return reponse.read()

    return (telecharger,)


@app.cell
def _(ET, io, json, pd, telecharger):
    def ods_csv(portail: str, jeu: str) -> pd.DataFrame:
        url = f"https://{portail}/api/explore/v2.1/catalog/datasets/{jeu}/exports/csv"
        return pd.read_csv(io.BytesIO(telecharger(url)), sep=";", encoding="utf-8-sig", low_memory=False)

    def drees() -> pd.DataFrame:
        return ods_csv("data.drees.solidarites-sante.gouv.fr", "cns_financement")

    def ameli() -> pd.DataFrame:
        return ods_csv("data.ameli.fr", "depenses")

    def open_medic() -> pd.DataFrame:
        """Liste des fichiers disponibles."""
        url = (
            "https://www.data.gouv.fr/api/1/datasets/"
            "open-medic-base-complete-sur-les-depenses-de-medicaments-interregimes/"
        )
        ressources = json.loads(telecharger(url))["resources"]
        return pd.DataFrame(ressources)[["title", "format", "filesize", "url"]]

    def eurostat() -> pd.DataFrame:
        url = (
            "https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/data/"
            "hlth_sha11_hf?format=SDMX-CSV&compressed=false"
        )
        return pd.read_csv(io.BytesIO(telecharger(url)), low_memory=False)

    def insee_ipc() -> pd.DataFrame:
        """IPC mensuel."""
        url:str = "https://bdm.insee.fr/series/sdmx/data/SERIES_BDM/001759970"
        racine = ET.fromstring(telecharger(url))
        lignes:list = [
            {"periode": o.get("TIME_PERIOD"), "ipc": float(o.get("OBS_VALUE"))}
            for o in racine.iter()
            if o.tag.endswith("Obs") and o.get("OBS_VALUE") not in (None, "NaN")
        ]
        if not lignes:
            raise ValueError("aucune observation dans la réponse INSEE")
        return pd.DataFrame(lignes).sort_values("periode", ignore_index=True)

    SOURCES = {
        "drees_financement": drees,
        "ameli_pathologies": ameli,
        "open_medic_catalogue": open_medic,
        "eurostat_depenses": eurostat,
        "insee_ipc": insee_ipc,
    }
    return (SOURCES,)


@app.cell
def _(SOURCES, mo):
    choix = mo.ui.multiselect(options=list(SOURCES), value=list(SOURCES), label="Sources")
    bouton = mo.ui.run_button(label="Lancer la collecte")
    mo.vstack([choix, bouton])
    return


@app.cell
def _():
    return


if __name__ == "__main__":
    app.run()
