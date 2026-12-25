-- 話題は 21 の政策分野と Other・Mix だけ。ほかの値は列のずれを表す
select distinct topic
from {{ ref('speeches') }}
where topic not in (
    'Agriculture', 'Civil Rights', 'Culture', 'Defense', 'Domestic Commerce', 'Education', 'Energy', 'Environment',
    'Foreign Trade', 'Government Operations', 'Health', 'Housing', 'Immigration', 'International Affairs', 'Labor',
    'Law and Crime', 'Macroeconomics', 'Public Lands', 'Social Welfare', 'Technology', 'Transportation', 'Other', 'Mix'
)
