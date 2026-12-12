select
    code,
    nom,
    ST_GEOMFROMGEOJSON(geometry) as geom
from {{ ref('stg_transverse__contour_regions_2026') }}
