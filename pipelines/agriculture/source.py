from functools import partial

from dlt.sources import DltSource

from pipelines.resources import file_resource
from pipelines.sources import build_source
from pipelines.utils.sources_utils import read_complex_excel

INSEE_BASE_URL = "https://www.insee.fr/fr/statistiques/fichier"


def insee_exploitants_agricoles():
    return file_resource(
        bucket_url=f"{INSEE_BASE_URL}/7728869/",
        file_glob="AGRI24-F16.xlsx",
        resource_name="insee_exploitants_agricoles",
        reader=partial(
            read_complex_excel,
            include=("Figure 3",),
            skiprows=[1] + list(range(74, 90)),
            header=1,
            dtype=str,
        ),
    )


def insee_nbr_exploitations():
    return file_resource(
        bucket_url=f"{INSEE_BASE_URL}/7728861/",
        file_glob="AGRI24-F12.xlsx",
        resource_name="insee_nbr_exploitations",
        reader=partial(
            read_complex_excel,
            include=("Figure 2",),
            skiprows=[1] + list(range(12, 20)),
            header=1,
            dtype=str,
        ),
    )


def insee_main_oeuvre_agricole():
    return file_resource(
        bucket_url=f"{INSEE_BASE_URL}/7728865/",
        file_glob="AGRI24-F14.xlsx",
        resource_name="insee_main_oeuvre_agricole",
        reader=partial(
            read_complex_excel,
            include=("Figure 1",),
            skiprows=[1] + list(range(7, 20)),
            header=1,
            dtype=str,
        ),
    )


def ofb() -> DltSource:
    return build_source(
        "ofb",
        insee_exploitants_agricoles(),
        insee_nbr_exploitations(),
        insee_main_oeuvre_agricole(),
    )
