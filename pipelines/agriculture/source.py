from dlt.sources import DltSource

from pipelines.resources import file_resource
from pipelines.sources import build_source
from pipelines.utils.sources_utils import read_excel

INSEE_BASE_URL = "https://www.insee.fr/fr/statistiques/fichier"


def insee_exploitants_agricoles():
    return file_resource(
        bucket_url=f"{INSEE_BASE_URL}/7728869/",
        file_glob="AGRI24-F16.xlsx",
        resource_name="insee_exploitants_agricoles",
        reader=read_excel,
    )


def insee_nbr_exploitations():
    return file_resource(
        bucket_url=f"{INSEE_BASE_URL}/7728861/",
        file_glob="AGRI24-F12.xlsx",
        resource_name="insee_nbr_exploitations",
        reader=read_excel,
    )


def insee_main_oeuvre_agricole():
    return file_resource(
        bucket_url=f"{INSEE_BASE_URL}/7728865/",
        file_glob="AGRI24-F14.xlsx",
        resource_name="insee_main_oeuvre_agricole",
        reader=read_excel,
    )


def ofb() -> DltSource:
    return build_source(
        "ofb",
        insee_exploitants_agricoles(),
        insee_nbr_exploitations(),
        insee_main_oeuvre_agricole(),
    )
