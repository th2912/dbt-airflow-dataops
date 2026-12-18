{% test expect_column_values_to_match_regex(model, column_name, regex_pattern) %}

with validation_errors as (

    select
        {{ column_name }} as value

    from {{ model }}

    where {{ column_name }} is not null
      and {{ column_name }} not like '{{ regex_pattern }}'

)

select *
from validation_errors

{% endtest %}
