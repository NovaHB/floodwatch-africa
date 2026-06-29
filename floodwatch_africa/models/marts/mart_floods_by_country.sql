{{ config(materialized='table') }}

with floods as (

    select * from {{ ref('int_africa_floods') }}

)

select
    country,
    iso,
    subregion,
    start_year,

    count(*)                    as flood_count,
    sum(total_deaths)           as total_deaths,
    sum(total_affected)         as total_affected,
    sum(total_damage_000_usd)   as total_damage_000_usd,
    avg(duration_days)          as avg_duration_days

from floods
group by country, iso, subregion, start_year
