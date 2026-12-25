select
    parliament_code,
    split_part(parliament_code, '-', 1) as country_code,
    area_name,
    file_url
from {{ ref('raw_parliaments') }}
