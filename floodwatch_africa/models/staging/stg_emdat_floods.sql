with source as (

    select * from {{ source('emdat', 'raw_emdat_floods') }}

),

renamed as (

    select
        -- identifiers & geography
        disno                                   as dis_no,
        country,
        iso,
        subregion,
        region,
        location,
        river_basin,
        latitude,
        longitude,

        -- event classification
        disaster_type,
        disaster_subtype,
        origin,

        -- timing
        cast(start_year  as int64)              as start_year,
        cast(start_month as int64)              as start_month,
        cast(start_day   as int64)              as start_day,

        date(
            cast(start_year as int64),
            coalesce(cast(start_month as int64), 1),
            coalesce(cast(start_day   as int64), 1)
        )                                       as flood_start_date,

        cast(end_year  as int64)                as end_year,
        cast(end_month as int64)                as end_month,
        cast(end_day   as int64)                as end_day,

        -- End dates fall back to the start of the period when month/day are
        -- missing, mirroring flood_start_date. A null end_year yields a null
        -- flood_end_date (and therefore a null duration downstream).
        case
            when end_year is not null then date(
                cast(end_year as int64),
                coalesce(cast(end_month as int64), 1),
                coalesce(cast(end_day   as int64), 1)
            )
        end                                     as flood_end_date,

        -- impact (nulls treated as zero)
        coalesce(total_deaths, 0)               as total_deaths,
        coalesce(no_affected, 0)                as no_affected,
        coalesce(total_affected, 0)             as total_affected,
        coalesce(total_damage_000_usd, 0)       as total_damage_000_usd,

        loaded_at

    from source
    where start_year is not null

)

select * from renamed
