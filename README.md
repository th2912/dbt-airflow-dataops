# DBT and Airflow Data Pipeline Project

![DBT CI](https://github.com/th2912/dbt-airflow-dataops/actions/workflows/ci.yml/badge.svg?branch=main)
![Python Quality](https://github.com/th2912/dbt-airflow-dataops/actions/workflows/deploy.yml/badge.svg?branch=main)

## 👋 Welcome!

**You're here because you want to understand the DataOps pipeline architecture and how to run it.**

### Two Ways You Got Here:

**Path A Students (Action First):**
- You already installed Docker (0. NEW_COMPUTER_SETUP.md)
- Your containers are running
- Now you want to understand what you built
- Perfect! Keep reading ⬇️

**Path B Students (Theory First):**
- You want to understand before installing
- You'll set up Docker after reading this
- Smart approach! Keep reading ⬇️

**Both paths work!** This file will help you understand the system architecture, components, and data flow.

---

## Project Overview

**📌 Operating System:**  
This project is documented for **Windows 10/11 only**. All core functionality uses Docker Desktop (WSL2 backend), and all commands are run in **PowerShell**. SQL Server is queried with the **SQL Server (mssql) extension** for VS Code.

This project implements an automated data transformation pipeline using DBT (Data Build Tool) and Apache Airflow. The pipeline extracts data from SQL Server (AdventureWorks 2014), transforms it using DBT models following the Medallion Architecture (Bronze → Silver → Gold), and orchestrates the workflow using Airflow, following modern data engineering best practices.

## System Architecture

### High-Level Architecture
```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│  SQL Server │ ──► │    DBT     │ ──► │  Target DB  │
└─────────────┘     └─────────────┘     └─────────────┘
        ▲                  ▲                   ▲
        └──────────┬──────┴───────────┬───────┘
                   │                   │
            ┌──────┴───────┐    ┌─────┴──────┐
            │   Airflow    │    │  Docker    │
            └──────────────┘    └────────────┘
```

### Component Architecture
```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│             │     │             │     │             │     │             │
│  SQL Server │────▶│     DBT     │────▶│  Airflow    │────▶│  PostgreSQL │
│  (Source)   │     │ (Transform) │     │ (Orchestrate)│     │  (Metadata) │
│             │     │             │     │             │     │             │
└─────────────┘     └─────────────┘     └─────────────┘     └─────────────┘
```

### Data Flow
1. **Extraction**: SQL Server contains source data (AdventureWorks 2014 database)
2. **Transformation**: DBT models transform data in layers:
   - Bronze layer: Raw data ingestion from source tables
   - Silver layer: Business logic transformations and joins
   - Gold layer: Analytics-ready aggregates and metrics
3. **Orchestration**: Airflow DAG triggers DBT transformations on schedule
4. **Storage**: Transformed data remains in SQL Server; Airflow metadata stored in PostgreSQL

### Container Architecture
```
┌─────────────────────────────────────────────────────────────────────────┐
│                           Docker Compose Network                        │
└─────────────────────────────────────────────────────────────────────────┘
                                     │
                                     ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                                                                         │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐     │
│  │             │  │             │  │             │  │             │     │
│  │  SQL Server │  │  PostgreSQL │  │Airflow Web  │  │Airflow Sched│     │
│  │   :1433     │  │    :5432    │  │   :8080     │  │             │     │
│  └─────────────┘  └─────────────┘  └─────────────┘  └─────────────┘     │
│                                                                         │
│  ┌─────────────┐                                                        │
│  │     DBT     │                                                        │
│  │             │                                                        │
│  └─────────────┘                                                        │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

### Network & Volume Configuration

**Docker Network:**
- All services connected via `dbt_airflow_network` (bridge type)
- Services communicate using service names as hostnames

**Volume Mounts:**
- SQL Server: `sqlserver_data:/var/opt/mssql` (persistent data)
- PostgreSQL: `postgres_data:/var/lib/postgresql/data` (persistent metadata)
- Airflow: `./airflow/dags`, `./airflow/logs`, `./dbt` (mounted from host)
- DBT: `./dbt:/usr/app/dbt` (project files)


## Prerequisites
- Docker and Docker Compose
- Git
- Basic understanding of SQL, DBT, and Airflow
- Access to source SQL Server database

## Project Structure and Components

```
dbt_airflow_project/
├── airflow/
│   ├── dags/                  # Contains Airflow DAG definitions
│   │   └── dbt_dag.py        # DAG that orchestrates DBT transformations
│   └── logs/                  # Airflow execution logs
├── dbt/
│   ├── models/               # Contains all DBT data models
│   │   ├── bronze/          # First layer: Raw data ingestion
│   │   │   ├── brnz_sales_orders.sql    # Example bronze model
│   │   │   └── schema.yml              # Model tests and documentation
│   │   ├── silver/          # Second layer: Business logic transformations
│   │   └── gold/            # Final layer: Analytics-ready tables
│   ├── dbt_project.yml      # DBT project configurations
│   ├── packages.yml         # External DBT package dependencies
│   └── profiles.yml         # Database connection profiles
├── .github/
│   └── workflows/
│       ├── ci.yml           # Continuous Integration (runs on PR)
│       └── deploy.yml       # Continuous Deployment (runs on merge)
├── docs/
│   ├── architecture.md      # System architecture documentation
│   └── deployment_runbook.md # Deployment runbook
├── sqlserver/
│   ├── Dockerfile
│   └── backup/             # AdventureWorks 2014 backup
├── docker-compose.yml       # Container orchestration configuration
└── README.md               # Project documentation (this file)
```

### Component Details

#### 1. Airflow Components
- **dags/**:
  - Purpose: Stores Airflow DAG (Directed Acyclic Graph) definitions
  - Contents: Python files defining workflow orchestration
  - Key File: `dbt_dag.py` - Orchestrates the DBT transformation pipeline
  - Usage: Schedules and monitors DBT model runs and tests

- **logs/**:
  - Purpose: Contains Airflow execution logs
  - Usage: Debugging and monitoring task execution

#### 2. DBT Components
- **models/bronze/**:
  - Purpose: First layer of transformation (medallion architecture)
  - Contents: SQL models that ingest and standardize raw data
  - Example: `brnz_sales_orders.sql` ingests and standardizes sales order tables
  - Materialization: Usually materialized as views for flexibility

- **models/silver/**:
  - Purpose: Second layer - business logic and transformations
  - Contents: Models that apply business rules, joins, and aggregations
  - Materialization: Usually materialized as views or tables

- **models/gold/**:
  - Purpose: Final transformation layer - analytics ready
  - Contents: Business-level transformations ready for reporting and analytics
  - Materialization: Usually materialized as tables for performance
  - Usage: Direct connection to BI tools

- **dbt_project.yml**:
  - Purpose: DBT project configuration
  - Contents: Project name, version, model configurations, materialization settings

- **packages.yml**:
  - Purpose: Manages external DBT packages
  - Current Packages: dbt-utils (provides additional SQL macros and functions)
  - Usage: Install packages using `dbt deps`

- **profiles.yml**:
  - Purpose: Database connection configuration
  - Contents: Connection credentials, target database settings, environment-specific configurations

#### 3. Docker Components
- **docker-compose.yml**:
  - Purpose: Container orchestration
  - Services Defined:
    1. **airflow-webserver**: Web interface for Airflow (Port: 8080)
    2. **airflow-scheduler**: Airflow task scheduler (depends on PostgreSQL)
    3. **postgres**: Airflow metadata database (Port: 5432)
    4. **sqlserver**: Source database (Port: 1433, Database: AdventureWorks 2014)
    5. **dbt**: DBT transformation container (mounts ./dbt directory)

## Development Workflow

1. **Develop**: Create or modify DBT models locally
2. **Test**: Run transformations using DBT commands (`dbt run`, `dbt test`)
3. **Orchestrate**: Create/modify Airflow DAGs to automate execution
4. **Deploy**: Rebuild containers if needed (`docker-compose build`)
5. **Monitor**: Track execution through Airflow UI (http://localhost:8080)

### Data Flow Process
```
SQL Server (source) → DBT (transformation) → SQL Server (transformed)
```

### Orchestration Flow
```
Airflow Scheduler → Triggers DBT Container → Runs Models → Updates Status → Logs Results
```

### Monitoring Flow
```
Airflow UI → View Logs → Check Task Status → Monitor Transformations → Review Data Quality
```

## Step-by-Step Implementation Guide

### 1. Initial Setup

1.1. Clone the repository:
```bash
git clone https://github.com/th2912/dbt-airflow-dataops.git
cd dbt_airflow_project
```

1.2. Create necessary directories:
```powershell
New-Item -ItemType Directory -Path airflow/dags,airflow/logs,dbt/models/bronze,dbt/models/silver,dbt/models/gold -Force
```


### 2. Docker Configuration

2.1. Create `docker-compose.yml` with the following services:
- Airflow Webserver
- Airflow Scheduler
- PostgreSQL (Airflow metadata database)
- SQL Server (Source database)
- DBT container

2.2. Build custom Docker images:
```bash
docker-compose build
```

### 3. DBT Configuration

3.1. Configure DBT project (`dbt_project.yml`):
```yaml
name: 'dbt_sqlserver_project'
version: '1.0.0'
config-version: 2
profile: 'dbt_airflow_project'

model-paths: ["models"]
test-paths: ["tests"]
macro-paths: ["macros"]

target-path: "target"
clean-targets:
    - "target"
    - "dbt_packages"
    - "logs"

models:
  dbt_sqlserver_project:
    bronze:
      materialized: view
      schema: bronze
    silver:
      materialized: table
      schema: silver
    gold:
      materialized: table
      schema: gold
```

3.2. Configure DBT profiles (`profiles.yml`):
```yaml
dbt_airflow_project:
  target: dev
  outputs:
    dev:
      type: sqlserver
      driver: 'ODBC Driver 17 for SQL Server'
      server: sqlserver
      port: 1433
      database: AdventureWorks2014
      schema: dbo
      user: imrandbtnew
      password: 'Imran@12345'
      threads: 4
```

3.3. Install DBT packages (`packages.yml`):
```yaml
packages:
  - package: dbt-labs/dbt_utils
    version: 1.1.1
```


### 4. Model Development

4.1. Create bronze models:
- Create models under `dbt/models/bronze/`
- Example: `brnz_sales_orders.sql`

4.2. Add tests in `schema.yml`:
```yaml
version: 2

models:
  - name: brnz_sales_orders
    columns:
      - name: sales_order_id
        tests:
          - not_null
      - name: order_detail_id
        tests:
          - not_null
    tests:
      - dbt_utils.unique_combination_of_columns:
          combination_of_columns:
            - sales_order_id
            - order_detail_id
```

### 5. Airflow DAG Configuration

5.1. Create DBT DAG (`airflow/dags/dbt_dag.py`):
```python
from airflow import DAG
from airflow.operators.bash import BashOperator
from datetime import datetime, timedelta

default_args = {
    'owner': 'data-eng-team',
    'depends_on_past': False,
    'retries': 2,
    'retry_delay': timedelta(minutes=5),
}

dag = DAG(
    'dbt_dataops_pipeline',
    default_args=default_args,
    description='DBT DataOps Pipeline',
    schedule_interval='@daily',
    start_date=datetime(2024, 1, 1),
    catchup=False,
)

dbt_run_bronze = BashOperator(
    task_id='dbt_run_bronze',
    bash_command='cd /opt/airflow/dbt && dbt run --select bronze --profiles-dir .',
    dag=dag,
)

dbt_test_bronze = BashOperator(
    task_id='dbt_test_bronze',
    bash_command='cd /opt/airflow/dbt && dbt test --select bronze --profiles-dir .',
    dag=dag,
)

dbt_run_bronze >> dbt_test_bronze
```

### 6. Starting the Project

6.1. Initialize the containers:
```bash
docker-compose up -d
```

6.2. Install DBT dependencies:
```bash
docker-compose exec dbt dbt deps
```

6.3. Run DBT models:
```bash
docker-compose exec dbt dbt run
```

6.4. Test DBT models:
```bash
docker-compose exec dbt dbt test
```

### 7. Accessing Services

- Airflow UI: http://localhost:8080
  - Username: admin
  - Password: admin
- SQL Server:
  - Host: localhost
  - Port: 1433
  - Username: sa
  - Password: YourStrong@Passw0rd


## Why Containers?

We use containers for several important reasons:

1. **Isolation**: Each service runs in its own container, preventing conflicts between dependencies and ensuring consistent environments.

2. **Reproducibility**: Docker ensures that the development, testing, and production environments are identical.

3. **Scalability**: Containers can be easily scaled up or down based on workload requirements.

4. **Version Control**: Container configurations are version-controlled, making it easy to track changes and roll back if needed.

5. **Portability**: The whole stack runs in containers, so there is no need to install SQL Server, Python, or Airflow directly on Windows.

---

## Windows Environment

### Supported Operating System

This project is documented for **Windows 10/11** only, using Docker Desktop with the WSL2 backend.

### Tools

- **Docker Desktop for Windows:** runs all services as Linux containers
- **PowerShell / Windows Terminal:** used for all commands
- **Git for Windows:** version control
- **VS Code:** editor, with the **SQL Server (mssql)** extension (`ms-mssql.mssql`) for querying SQL Server
- **GitHub Actions:** cloud-based CI/CD

### PowerShell Notes

```powershell
# Directory creation example
New-Item -ItemType Directory -Path dbt/models/bronze -Force
```

### Docker Commands

```powershell
docker-compose up -d           # Start services
docker-compose down            # Stop services
docker ps                      # List containers
docker logs <container>        # View logs
docker-compose exec dbt dbt run  # Run DBT commands
```

### Git Commands

```powershell
git clone <url>
git add .
git commit -m "message"
git push origin main
```

### Recommended Setup

1. Install Docker Desktop for Windows (WSL2 backend)
2. Install Git for Windows
3. Install VS Code and the **SQL Server (mssql)** extension
4. Use PowerShell or Windows Terminal for all commands

## Best Practices

1. **Version Control**
   - Keep all code in version control
   - Use meaningful commit messages
   - Create branches for new features

2. **Testing**
   - Write tests for all DBT models
   - Test data quality and business logic
   - Run tests before deploying changes

3. **Documentation**
   - Document all models and transformations
   - Keep README up to date
   - Use clear naming conventions

4. **Security**
   - Never commit sensitive credentials
   - Use environment variables for secrets
   - Regularly update dependencies

## Troubleshooting

Common issues and solutions:

1. **Container Connection Issues**
   - Check if all containers are running: `docker-compose ps`
   - Verify network connectivity: `docker network ls`

2. **DBT Errors**
   - Check profiles.yml configuration
   - Verify database credentials
   - Run `dbt debug` for diagnostics

3. **Airflow DAG Issues**
   - Check DAG syntax
   - Verify task dependencies
   - Check Airflow logs

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## Support

For additional support:
- Check the project issues
- Contact the development team
- Refer to DBT and Airflow documentation

