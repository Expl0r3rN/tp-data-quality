-- Agregat pour le reporting Power BI
select
    date_trunc('month', order_date)        as month,
    city, category,
    count(*)                               as nb_orders,
    sum(quantity)                          as total_quantity,
    sum(amount)                            as revenue
from {{ ref('fct_orders') }}
group by 1, 2, 3
