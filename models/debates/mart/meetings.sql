{# 会議。会議の日付や議院は、その会議の発言から取る #}

select
    meeting_id,
    parliament_code,
    any_value(country_code) as country_code,
    min(date) as date,
    any_value(chamber) as chamber,
    any_value(term) as term,
    count(*) as speech_count,
    sum(word_count)::bigint as word_count,
    any_value(source_url) as source_url
from {{ ref('speeches') }}
group by meeting_id, parliament_code
order by parliament_code, date, meeting_id
