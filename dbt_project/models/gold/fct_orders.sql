-- Table de faits (Gold) : commandes non annulees avec montant
select
    order_id, customer_id, customer_email, city, product, category,
    quantity, unit_price,
    quantity * unit_price                  as amount,
    status, order_date,
    loaded_at                              as updated_at
from {{ ref('stg_orders') }}
where status <> 'annulee'
