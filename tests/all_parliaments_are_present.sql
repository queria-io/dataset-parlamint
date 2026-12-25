-- 29 の議会と 8,073,406 件の発言がそろっている（PR のビルドは一部の議会だけなので見ない）
{% if var('sample', false) %}
select 1 where false
{% else %}
select count(*) as parliaments, sum(speech_count) as speeches
from {{ ref('parliaments') }}
having count(*) <> 29 or sum(speech_count) <> 8073406
{% endif %}
