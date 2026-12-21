{{
    config(
        materialized='table'
    )
}}

with bronze_products as (
    select * from {{ ref('brnz_products') }}
),

cleaned as (
    select
        productid as product_id,
        productname as product_name,
        productnumber as product_number,
        standardcost as standard_cost,
        listprice as list_price,
        productline as product_line,
        class,
        style,
        productsubcategoryid as subcategory_id,
        productcategoryid as category_id,
        sellstartdate as sell_start_date,
        sellenddate as sell_end_date,
        last_modified_date,
        coalesce(color, 'N/A') as color,
        coalesce(size, 'N/A') as size,
        coalesce(weight, 0) as weight,
        coalesce(subcategoryname, 'Uncategorized') as subcategory_name,
        case
            when discontinueddate is not null then 1
            else 0
        end as is_discontinued
    from bronze_products
)

select * from cleaned
