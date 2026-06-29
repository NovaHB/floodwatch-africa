{{ config(materialized='view') }}

with floods as (

    select * from {{ ref('stg_emdat_floods') }}

),

enriched as (

    select
        *,

        -- length of the event in days; null when the end date is unknown
        date_diff(flood_end_date, flood_start_date, day) as duration_days,

        -- decade the event started in, e.g. 2003 -> 2000
        cast(floor(start_year / 10) * 10 as int64)       as decade,

        -- impact tier based on the number of people affected
        case
            when total_affected = 0      then 'Unknown'
            when total_affected >= 100000 then 'Critical'
            when total_affected >= 10000  then 'Severe'
            when total_affected >= 1000   then 'Moderate'
            else 'Minor'
        end                                              as severity_tier

    from floods

)

select * from enriched
