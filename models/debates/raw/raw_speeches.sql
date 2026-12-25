{# 発言。配布元の TSV の列に、会議の中の順番（Order）と本文（Text）を足した形 #}

select *, parse_filename(filename, true) as parliament_code
from read_parquet('data/speeches/*.parquet', filename = true)
