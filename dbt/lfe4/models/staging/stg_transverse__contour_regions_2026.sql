select
    code,
    nom,
    geometry
from {{ source('transverse', 'contour_regions_2026') }}
