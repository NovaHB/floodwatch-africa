{{ config(materialized='table') }}

with floods as (

    select * from {{ ref('int_africa_floods') }}
    where iso = 'NGA'

)

select
    *,
    row_number() over (order by total_affected desc) as affected_rank

from floods
