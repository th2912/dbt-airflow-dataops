# DataOps Pipeline System Architecture

## 1. Data Flow Overview

This project implements a Medallion Architecture (Bronze → Silver → Gold) data pipeline on SQL Server AdventureWorks 2014, orchestrated by Apache Airflow and automated with GitHub Actions CI/CD.

```mermaid
flowchart TD
    %% Data source
    SQLServer[("SQL Server<br/>AdventureWorks 2014<br/>dbo schema")]
    
    %% DBT Bronze
    B1[dbt Bronze: brnz_sales_orders<br/>view]
    B2[dbt Bronze: brnz_customers<br/>view]
    B3[dbt Bronze: brnz_products<br/>view]
    
    %% DBT Silver
    S1[dbt Silver: slvr_sales_orders<br/>table]
    S2[dbt Silver: slvr_customers<br/>table]
    S3[dbt Silver: slvr_products<br/>table]
    
    %% DBT Gold
    G1[dbt Gold: gld_sales_summary<br/>table]
    G2[dbt Gold: gld_customer_metrics<br/>table]
    G3[dbt Gold: gld_product_performance<br/>table]
    
    %% Orchestration & CI/CD
    Airflow[Apache Airflow<br/>DAG: dbt_dataops_pipeline<br/>schedule @daily]
    GH[GitHub Actions<br/>CI: ci.yml<br/>CD: deploy.yml]
    
    %% External
    Dev[Developer<br/>Git feature branch]
    
    %% Data flow
    SQLServer -->|source()| B1
    SQLServer -->|source()| B2
    SQLServer -->|source()| B3
    
    B1 & B2 & B3 -->|ref()| S1
    B1 & B2 & B3 -->|ref()| S2
    B1 & B3 -->|ref()| S3
    
    S1 & S2 -->|ref()| G1
    S1 & S2 -->|ref()| G2
    S1 & S3 -->|ref()| G3
    
    Dev -->|push / PR| GH
    GH -->|CI: compile + test| Airflow
    GH -->|CD: dbt run/test --target| SQLServer
    
    Airflow -->|BashOperator dbt run/test| SQLServer
    
    %% Styling
    classDef source fill:#e1f5fe,stroke:#01579b,stroke-width:2px
    classDef bronze fill:#fff3e0,stroke:#e65100,stroke-width:2px
    classDef silver fill:#e8f5e9,stroke:#1b5e20,stroke-width:2px
    classDef gold fill:#f3e5f5,stroke:#4a148c,stroke-width:2px
    classDef tool fill:#fce4ec,stroke:#880e4f,stroke-width:2px
    
    class SQLServer source
    class B1,B2,B3 bronze
    class S1,S2,S3 silver
    class G1,G2,G3 gold
    class Airflow,GH tool
```

## 2. Technical Components

| Component | Technology | Role |
|-----------|------------|------|
| Data Source | SQL Server (AdventureWorks 2014) | Stores raw sales data |
| Orchestration | Apache Airflow | Scheduling, orchestration, error handling, retry |
| Transformation | DBT (Data Build Tool) | Builds Bronze/Silver/Gold models |
| Metadata DB | PostgreSQL | Stores Airflow metadata |
| Containerization | Docker & Docker Compose | Containerizes all services |
| CI/CD | GitHub Actions | PR checks, automated deployment on merge |
| Version Control | Git & GitHub | Source control, main/develop/feature branches |

## 3. DBT Model Layers (Medallion)

### Bronze Layer (Raw ingestion)
- **brnz_sales_orders**: Combines SalesOrderHeader + SalesOrderDetail
- **brnz_customers**: Combines Customer + Person
- **brnz_products**: Combines Product + ProductSubcategory
- Materialization: `view`, schema: `bronze`
- Includes source freshness checks

### Silver Layer (Business transformation)
- **slvr_sales_orders**: Cleans data, computes `gross_amount`, `order_channel`, filters valid records
- **slvr_customers**: Standardizes names, creates `full_name`
- **slvr_products**: Standardizes color/size, creates `is_discontinued` flag
- Materialization: `table`, schema: `silver`

### Gold Layer (Analytics-ready)
- **gld_sales_summary**: Daily sales summary
- **gld_customer_metrics**: Customer KPI metrics
- **gld_product_performance**: Product performance and profitability metrics
- Materialization: `table`, schema: `gold`, with indexes for query optimization

## 4. Pipeline Execution Flow

1. **Airflow Scheduler** triggers DAG `dbt_dataops_pipeline` on `@daily` schedule.
2. **Bronze**: `dbt run --select bronze` → `dbt test --select bronze`.
3. **Silver**: `dbt run --select silver` → `dbt test --select silver` (runs after Bronze succeeds).
4. **Gold**: `dbt run --select gold` → `dbt test --select gold` (runs after Silver succeeds).
5. **Freshness**: `dbt source freshness` runs in parallel to check if source data is fresh.
6. Any step failure triggers error notification.

## 5. CI/CD Pipeline (GitHub Actions)

```
┌─────────────┐      ┌──────────────────┐      ┌─────────────────┐
│  Developer  │      │      CI (ci.yml) │      │     CD (deploy.yml)    │
│  feature    │─────▶│  PR opened       │─────▶│  Merge to       │
│  branch     │      │  compile + test  │      │  develop/main   │
└─────────────┘      │  lint (py/sql)   │      │  dbt deps       │
                     │  PR validation   │      │  dbt run --target│
                     └──────────────────┘      │  dbt test --target│
                                                 │  notify + logs   │
                                                 └─────────────────┘
```

## 6. Deployment Environments

| Environment | Git Branch | DBT Target | Trigger |
|-------------|------------|------------|---------|
| Development | `develop` | `dev` | Push to develop |
| Production | `main` | `prod` | Push to main |
