-- 1 行が 1 つの発言
select speech_id, count(*) as n
from {{ ref('speeches') }}
group by speech_id
having count(*) > 1
