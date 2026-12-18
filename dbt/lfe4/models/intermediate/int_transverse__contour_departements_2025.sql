select
    code,
    nom,
    region,
    ST_GEOMFROMGEOJSON(geometry) as geom
from {{ ref('stg_transverse__contour_departements_2025') }}
