{% test expect_column_values_to_be_in_date_range(model, column_name, min_date, max_date) %}

with validation_errors as (

    select
        {{ column_name }} as value

    from {{ model }}

    where {{ column_name }} is not null
      and ({{ column_name }} < '{{ min_date }}' or {{ column_name }} > '{{ max_date }}')

)

select *
from validation_errors

{% endtest %}