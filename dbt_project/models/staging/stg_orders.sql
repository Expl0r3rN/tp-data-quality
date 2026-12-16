-- Nettoyage + typage des donnees brutes
select
    cast(order_id as integer)              as order_id,
    cast(customer_id as integer)           as customer_id,
    lower(trim(customer_email))            as customer_email,
    trim(city)                 as city,
    trim(product)                          as product,
    trim(category)                         as category,
    cast(quantity as integer)              as quantity,
    cast(unit_price as decimal(10,2))      as unit_price,
    lower(trim(status))                    as status,
    cast(order_date as date)               as order_date,
    cast(loaded_at as timestamp)           as loaded_at
from {{ source('bronze', 'bronze_orders') }}
