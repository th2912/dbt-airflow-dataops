"""
DataOps Pipeline DAG - Orchestrates DBT transformation models.

This DAG runs DBT models in the correct dependency order:
1. Bronze layer (raw data ingestion)
2. Silver layer (business transformations)
3. Gold layer (analytics-ready aggregates)

It includes data quality tests, error handling, retry logic,
and failure notifications.
"""

from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.bash import BashOperator
from airflow.operators.empty import EmptyOperator
from airflow.utils.trigger_rule import TriggerRule

# Default arguments for all tasks
default_args = {
    "owner": "data-eng-team",
    "depends_on_past": False,
    "email_on_failure": False,
    "email_on_retry": False,
    "retries": 2,
    "retry_delay": timedelta(minutes=5),
    "execution_timeout": timedelta(minutes=30),
}

# DAG definition
dag = DAG(
    "dbt_dataops_pipeline",
    default_args=default_args,
    description="DBT DataOps Pipeline: Bronze -> Silver -> Gold with data quality tests",
    schedule_interval="@daily",
    start_date=datetime(2024, 1, 1),
    catchup=False,
    tags=["dbt", "sqlserver", "dataops", "medallion"],
    doc_md=__doc__,
)

# ---------------------------------------------------------------------------
# Start / End placeholder tasks
# ---------------------------------------------------------------------------
start_pipeline = EmptyOperator(
    task_id="start_pipeline",
    dag=dag,
    doc_md="""# Pipeline Start

Marks the beginning of the DBT DataOps pipeline execution.
""",
)

end_pipeline = EmptyOperator(
    task_id="end_pipeline",
    dag=dag,
    trigger_rule=TriggerRule.ALL_SUCCESS,
    doc_md="""# Pipeline End

Marks the successful completion of all DBT models and tests.
""",
)

# ---------------------------------------------------------------------------
# Bronze layer tasks
# ---------------------------------------------------------------------------
dbt_run_bronze = BashOperator(
    task_id="dbt_run_bronze",
    bash_command="cd /opt/airflow/dbt && dbt run --select bronze --profiles-dir .",
    dag=dag,
    doc_md="""# Bronze Layer - Run

Executes all bronze layer DBT models (raw data ingestion).
Models are materialized as views against AdventureWorks source tables.
""",
)

dbt_test_bronze = BashOperator(
    task_id="dbt_test_bronze",
    bash_command="cd /opt/airflow/dbt && dbt test --select bronze --profiles-dir .",
    dag=dag,
    doc_md="""# Bronze Layer - Tests

Runs schema and data quality tests on bronze layer models.
Includes not_null, unique, relationships, accepted_values,
and custom tests (positive values, etc.).
""",
)

# ---------------------------------------------------------------------------
# Silver layer tasks
# ---------------------------------------------------------------------------
dbt_run_silver = BashOperator(
    task_id="dbt_run_silver",
    bash_command="cd /opt/airflow/dbt && dbt run --select silver --profiles-dir .",
    dag=dag,
    doc_md="""# Silver Layer - Run

Executes all silver layer DBT models (business transformations).
Joins multiple bronze models, applies business logic, cleaning,
and standardization.
""",
)

dbt_test_silver = BashOperator(
    task_id="dbt_test_silver",
    bash_command="cd /opt/airflow/dbt && dbt test --select silver --profiles-dir .",
    dag=dag,
    doc_md="""# Silver Layer - Tests

Runs schema and data quality tests on silver layer models.
Includes not_null, unique, relationships, accepted_values,
and custom tests.
""",
)

# ---------------------------------------------------------------------------
# Gold layer tasks
# ---------------------------------------------------------------------------
dbt_run_gold = BashOperator(
    task_id="dbt_run_gold",
    bash_command="cd /opt/airflow/dbt && dbt run --select gold --profiles-dir .",
    dag=dag,
    doc_md="""# Gold Layer - Run

Executes all gold layer DBT models (analytics-ready aggregates).
Creates business-ready mart models with aggregations and metrics.
""",
)

dbt_test_gold = BashOperator(
    task_id="dbt_test_gold",
    bash_command="cd /opt/airflow/dbt && dbt test --select gold --profiles-dir .",
    dag=dag,
    doc_md="""# Gold Layer - Tests

Runs schema and data quality tests on gold layer models.
Includes not_null, unique, accepted_values, and custom tests.
""",
)

# ---------------------------------------------------------------------------
# Freshness check task
# ---------------------------------------------------------------------------
dbt_snapshot_freshness = BashOperator(
    task_id="dbt_source_freshness",
    bash_command="cd /opt/airflow/dbt && dbt source freshness --profiles-dir .",
    dag=dag,
    doc_md="""# Source Freshness Check

Validates that source data in SQL Server is fresh (not stale).
Checks configured warn_after and error_after thresholds for
all AdventureWorks sources.
""",
)

# ---------------------------------------------------------------------------
# Failure notification task
# ---------------------------------------------------------------------------
notify_failure = BashOperator(
    task_id="notify_pipeline_failure",
    bash_command="""
    echo "ALERT: DBT DataOps pipeline failed"
    echo "DAG: {{ dag.dag_id }}"
    echo "Run ID: {{ run_id }}"
    echo "Execution date: {{ ds }}"
    echo "Open Airflow at http://localhost:8080 to inspect the failed task."
    mkdir -p /opt/airflow/logs/notifications
    echo "failed {{ dag.dag_id }} {{ run_id }} {{ ds }}" > /opt/airflow/logs/notifications/failure_{{ ts_nodash }}.log
    """,
    trigger_rule=TriggerRule.ONE_FAILED,
    dag=dag,
    doc_md="""# Failure Notification

Writes an alert to the task log and to
`/opt/airflow/logs/notifications` when any pipeline task fails.
Production would send this payload to email or Slack.
""",
)

# ---------------------------------------------------------------------------
# Task dependencies
# ---------------------------------------------------------------------------
# Bronze: run -> test
start_pipeline >> dbt_run_bronze >> dbt_test_bronze

# Silver: depends on bronze completion
dbt_test_bronze >> dbt_run_silver >> dbt_test_silver

# Gold: depends on silver completion
dbt_test_silver >> dbt_run_gold >> dbt_test_gold

# Freshness check runs independently (can run in parallel)
start_pipeline >> dbt_snapshot_freshness

# Model path marks the pipeline complete.
# Freshness stays a monitored check: AdventureWorks 2014 is a static
# snapshot, so a 24h/48h freshness error must not hide a successful transform.
dbt_test_gold >> end_pipeline

# Failure notification triggers on any failure
[
    dbt_run_bronze,
    dbt_test_bronze,
    dbt_run_silver,
    dbt_test_silver,
    dbt_run_gold,
    dbt_test_gold,
    dbt_snapshot_freshness,
] >> notify_failure
