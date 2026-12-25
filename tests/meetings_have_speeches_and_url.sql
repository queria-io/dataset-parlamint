-- どの会議にも出典の URL がある
select meeting_id from {{ ref('meetings') }} where source_url is null
