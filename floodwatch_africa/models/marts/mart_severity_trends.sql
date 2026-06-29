{{ config(materialized='table') }}

with floods as (

    select * from {{ ref('int_africa_floods') }}

)

select
    start_year,
    severity_tier,

    count(*)            as event_count,
    sum(total_deaths)   as total_deaths,
    sum(total_affected) as total_affected

from floods
group by start_year, severity_tier
