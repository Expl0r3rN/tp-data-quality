-- Dimension clients (Gold)
select
    customer_id,
    any_value(customer_email)              as customer_email,
    mode(city)                             as main_city,
    count(*)                               as nb_orders,
    sum(amount)                            as total_spent,
    min(order_date)                        as first_order,
    max(order_date)                        as last_order
from {{ ref('fct_orders') }}
group by customer_id
