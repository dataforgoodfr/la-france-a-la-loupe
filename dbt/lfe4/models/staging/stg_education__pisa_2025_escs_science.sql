select first_col
from {{ source('education', 'pisa_2025_table_i_b1_2b_25') }}
