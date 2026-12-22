from functools import partial

from dlt.sources import DltSource

from pipelines.resources import api_endpoint, api_resource, api_resources, file_resource
from pipelines.sources import build_source
from pipelines.utils.sources_utils import read_complex_excel

EDUCATION_API = "https://data.education.gouv.fr/api/explore/v2.1/catalog/datasets/"


def ips_lycees():
    return api_resource(
        name="ips_lycees",
        pk=["uai", "rentree_scolaire"],
        processing_steps=[],
        columns={
            "uai": {"data_type": "text"},
            "rentree_scolaire": {"data_type": "text"},
            "ips_voie_gt": {"data_type": "double"},
            "ips_voie_pro": {"data_type": "double"},
            "ips_ensemble_gt_pro": {"data_type": "double"},
            "ecart_type_de_l_ips_voie_gt": {"data_type": "double"},
            "ecart_type_de_l_ips_voie_pro": {"data_type": "double"},
        },
        endpoint=api_endpoint(
            path="fr-en-ips_lycees/exports/json",
            paginator={"type": "single_page"},
            data_selector="$",
        ),
    )


def evaluations_6eme_departement():
    return api_resource(
        name="evaluations_nationales_6eme_departement",
        # code_departement est vide pour les lignes "NATIONAL"
        pk=["annee", "libelle_departement", "discipline", "caracteristique"],
        processing_steps=[],
        columns={
            "annee": {"data_type": "text"},
            "libelle_departement": {"data_type": "text"},
            "code_departement": {"data_type": "text"},
            "discipline": {"data_type": "text"},
            "caracteristique": {"data_type": "text"},
            "ips_moyen": {"data_type": "double"},
            "score_moyen": {"data_type": "bigint"},
            "ecart_type": {"data_type": "double"},
        },
        endpoint=api_endpoint(
            path="fr-en-evaluations_nationales_6eme_departement/exports/json",
            paginator={"type": "single_page"},
            data_selector="$",
        ),
    )


def pisa_2025():
    return file_resource(
        bucket_url="https://stat.link/files/73451bc5-en/",
        file_glob="k68msa.xlsx",
        resource_name="pisa_2025",
        reader=partial(
            read_complex_excel,
            include=("Table I.B1.2b.25", "Table I.B1.2b.26", "Table I.B1.2b.27"),
            skiprows=6,
            header=[0, 1, 2],
            dtype=str,
        ),
    )


def education() -> DltSource:
    return build_source(
        "education",
        *api_resources(EDUCATION_API, ips_lycees(), evaluations_6eme_departement()),
        pisa_2025(),
    )
