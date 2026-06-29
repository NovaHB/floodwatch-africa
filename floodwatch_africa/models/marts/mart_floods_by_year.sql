{{ config(materialized='table') }}

with floods as (

    select * from {{ ref('int_africa_floods') }}

)

select
    start_year,
    subregion,

    count(*)                    as flood_count,
    sum(total_deaths)           as total_deaths,
    sum(total_affected)         as total_affected,
    sum(total_damage_000_usd)   as total_damage_000_usd,
    count(distinct iso)         as countries_affected

from floods
group by start_year, subregion
