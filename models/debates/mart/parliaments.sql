{# 議会。収録の期間と件数は会議から数える #}

select
    parliament_code,
    any_value(parliaments.country_code) as country_code,
    any_value(parliaments.area_name) as area_name,
    min(meetings.date) as first_date,
    max(meetings.date) as last_date,
    count(*) as meeting_count,
    sum(meetings.speech_count)::bigint as speech_count,
    sum(meetings.word_count)::bigint as word_count,
    any_value(parliaments.file_url) as file_url
from {{ ref('stg_parliaments') }} as parliaments
join {{ ref('meetings') }} as meetings using (parliament_code)
group by parliament_code
order by parliament_code
