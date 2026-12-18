from dlt.sources import DltSource

from pipelines.resources import api_endpoint, api_resource, api_resources
from pipelines.sources import build_source
from pipelines.utils.sources_utils import _flatten_geometry

CONTOURS_ADMINISTRATIFS = (
    "https://object.data.gouv.fr/contours-administratifs/2025/geojson/"
)


def contour_communes():
    # alias contour_communes_2025
    # [Jeu de données - Contours administratifs | data.gouv.fr](https://www.data.gouv.fr/datasets/contours-administratifs?resource_id=12f8cdc9-5844-4666-a4b5-6385d5415f67&tab=metadata)
    # Ressource data.gouv.fr 12f8cdc9-5844-4666-a4b5-6385d5415f67 (Communes 2025 1000m GeoJSON)
    return api_resource(
        name="contour_communes",
        pk=["code"],
        processing_steps=[{"map": _flatten_geometry}],
        columns={
            "code": {"data_type": "text"},
            "geometry": {"data_type": "json"},
        },
        endpoint=api_endpoint(
            # url stable
            path="https://www.data.gouv.fr/api/1/datasets/r/12f8cdc9-5844-4666-a4b5-6385d5415f67",
            paginator={"type": "single_page"},
            data_selector="features",
        ),
    )


def contour_communes_2025():
    # [Jeu de données - Contours administratifs | data.gouv.fr](https://www.data.gouv.fr/datasets/contours-administratifs?resource_id=12f8cdc9-5844-4666-a4b5-6385d5415f67&tab=metadata)
    # Ressource data.gouv.fr 12f8cdc9-5844-4666-a4b5-6385d5415f67 (Communes 2025 1000m GeoJSON)
    return api_resource(
        name="contour_communes_2025",
        pk=["code"],
        processing_steps=[{"map": _flatten_geometry}],
        columns={
            "code": {"data_type": "text"},
            "geometry": {"data_type": "json"},
        },
        endpoint=api_endpoint(
            # url stable
            path="https://www.data.gouv.fr/api/1/datasets/r/12f8cdc9-5844-4666-a4b5-6385d5415f67",
            paginator={"type": "single_page"},
            data_selector="features",
        ),
    )


def contour_departements_2025():
    # [Jeu de données - Contours administratifs | data.gouv.fr](https://www.data.gouv.fr/datasets/contours-administratifs?resource_id=b06ff8a1-fd22-4925-bad1-e72989e1ba91&tab=metadata)
    # Ressource data.gouv.fr b06ff8a1-fd22-4925-bad1-e72989e1ba91 (Départements 2025 1000m GeoJSON)
    return api_resource(
        name="contour_departements_2025",
        pk=["code"],
        processing_steps=[{"map": _flatten_geometry}],
        columns={
            "code": {"data_type": "text"},
            "geometry": {"data_type": "json"},
        },
        endpoint=api_endpoint(
            # url stable
            path="https://www.data.gouv.fr/api/1/datasets/r/b06ff8a1-fd22-4925-bad1-e72989e1ba91",
            paginator={"type": "single_page"},
            data_selector="features",
        ),
    )


def contour_regions_2025():
    # [Jeu de données - Contours administratifs | data.gouv.fr](https://www.data.gouv.fr/datasets/contours-administratifs?resource_id=57ee187e-2efe-45ba-979f-7f2cc115258c&tab=metadata)
    # Ressource data.gouv.fr 57ee187e-2efe-45ba-979f-7f2cc115258c (Régions 2025 1000m GeoJSON)
    return api_resource(
        name="contour_regions_2025",
        pk=["code"],
        processing_steps=[{"map": _flatten_geometry}],
        columns={
            "code": {"data_type": "text"},
            "geometry": {"data_type": "json"},
        },
        endpoint=api_endpoint(
            # url stable
            path="https://www.data.gouv.fr/api/1/datasets/r/57ee187e-2efe-45ba-979f-7f2cc115258c",
            paginator={"type": "single_page"},
            data_selector="features",
        ),
    )


def contour_communes_2026():
    # [Jeu de données - Contours administratifs | data.gouv.fr](https://www.data.gouv.fr/datasets/contours-administratifs?resource_id=fe390322-37b8-4fed-afae-00b291d419fa&tab=metadata)
    # Ressource data.gouv.fr fe390322-37b8-4fed-afae-00b291d419fa (Communes 2026 1000m GeoJSON)
    return api_resource(
        name="contour_communes_2026",
        pk=["code"],
        processing_steps=[{"map": _flatten_geometry}],
        columns={
            "code": {"data_type": "text"},
            "geometry": {"data_type": "json"},
        },
        endpoint=api_endpoint(
            # url stable
            path="https://www.data.gouv.fr/api/1/datasets/r/fe390322-37b8-4fed-afae-00b291d419fa",
            paginator={"type": "single_page"},
            data_selector="features",
        ),
    )


def contour_departements_2026():
    # [Jeu de données - Contours administratifs | data.gouv.fr](https://www.data.gouv.fr/datasets/contours-administratifs?resource_id=c23532d8-4792-4957-b305-d9e0d2ddade5&tab=metadata)
    # Ressource data.gouv.fr c23532d8-4792-4957-b305-d9e0d2ddade5 (Départements 2026 1000m GeoJSON)
    return api_resource(
        name="contour_departements_2026",
        pk=["code"],
        processing_steps=[{"map": _flatten_geometry}],
        columns={
            "code": {"data_type": "text"},
            "geometry": {"data_type": "json"},
        },
        endpoint=api_endpoint(
            # url stable
            path="https://www.data.gouv.fr/api/1/datasets/r/c23532d8-4792-4957-b305-d9e0d2ddade5",
            paginator={"type": "single_page"},
            data_selector="features",
        ),
    )


def contour_regions_2026():
    # [Jeu de données - Contours administratifs | data.gouv.fr](https://www.data.gouv.fr/datasets/contours-administratifs?resource_id=8b744661-32eb-4e98-b9e8-9e5e08c7ac38&tab=metadata)
    # Ressource data.gouv.fr 8b744661-32eb-4e98-b9e8-9e5e08c7ac38 (Régions 2026 1000m GeoJSON)
    return api_resource(
        name="contour_regions_2026",
        pk=["code"],
        processing_steps=[{"map": _flatten_geometry}],
        columns={
            "code": {"data_type": "text"},
            "geometry": {"data_type": "json"},
        },
        endpoint=api_endpoint(
            # url stable
            path="https://www.data.gouv.fr/api/1/datasets/r/8b744661-32eb-4e98-b9e8-9e5e08c7ac38",
            paginator={"type": "single_page"},
            data_selector="features",
        ),
    )


def transverse() -> DltSource:
    return build_source(
        "transverse",
        *api_resources(
            CONTOURS_ADMINISTRATIFS,
            contour_communes(),
            contour_communes_2025(),
            contour_departements_2025(),
            contour_regions_2025(),
            contour_communes_2026(),
            contour_departements_2026(),
            contour_regions_2026(),
        ),
    )
