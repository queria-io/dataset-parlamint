select meeting_id, source_url from {{ ref('raw_meetings') }}
