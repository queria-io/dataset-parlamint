{# 発言。議会・日付の順に並べ、議会や時期で絞るときに読む範囲を小さくする #}

select
    speeches.speech_id,
    speeches.meeting_id,
    speeches.parliament_code,
    parliaments.country_code,
    speeches.* exclude (speech_id, meeting_id, parliament_code),
    meetings.source_url
from {{ ref('stg_speeches') }} as speeches
join {{ ref('stg_parliaments') }} as parliaments using (parliament_code)
left join {{ ref('stg_meetings') }} as meetings using (meeting_id)
order by speeches.parliament_code, speeches.date, speeches.meeting_id, speeches.speech_order
