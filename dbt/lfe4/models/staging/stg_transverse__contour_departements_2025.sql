select
    code,
    nom,
    region,
    geometry
from {{ source('transverse', 'contour_departements_2025') }}
