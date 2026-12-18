{% test expect_column_values_to_be_positive(model, column_name) %}

with validation_errors as (

    select
        {{ column_name }} as value

    from {{ model }}

    where {{ column_name }} is not null
      and {{ column_name }} <= 0

)

select *
from validation_errors

{% endtest %}