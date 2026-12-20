# dbt-airflow-dataops

# DataOps Project - Data Engineering / DataOps

An automated DataOps pipeline that extracts data from **SQL Server (AdventureWorks 2014)**, transforms it using **DBT** following the Medallion Architecture (Bronze → Silver → Gold), orchestrates it via **Apache Airflow**, and automates deployment with **GitHub Actions CI/CD**.

---

## 📑 Table of Contents

- [Introduction](#introduction)
- [System Architecture](#system-architecture)
- [Directory Structure](#directory-structure)
- [DBT Models (Bronze / Silver / Gold)](#dbt-models-bronze--silver--gold)
- [Automated Testing](#automated-testing)
- [Airflow Orchestration](#airflow-orchestration)
- [CI/CD GitHub Actions](#cicd-github-actions)
- [Setup Guide](#setup-guide)
- [Run Pipeline Locally](#run-pipeline-locally)
- [Deployment & Rollback](#deployment--rollback)
- [Monitoring & Logs](#monitoring--logs)
- [Contributing](#contributing)
- [License](#license)

---

## 🎯 Introduction

This project builds a complete Data Pipeline applying **DataOps** principles: automation, data quality testing, observability, and Continuous Integration/Continuous Deployment (CI/CD).

**Data Source:** SQL Server - Sample database **AdventureWorks 2014** (Sales, Production, Person tables).

**Data Flow:**

```
SQL Server (AdventureWorks)
        │
        ▼
┌─────────────────┐      ┌─────────────────┐      ┌─────────────────┐
│   Bronze        │─────▶│    Silver       │─────▶│      Gold       │
│  (raw ingestion)│      │ (business logic)│      │ (analytics marts)│
└─────────────────┘      └─────────────────┘      └─────────────────┘
         │                                                 │
         ▼                                                 ▼
dbt source freshness                              Reporting / Analytics
```

---

## 🏗 System Architecture

See details at [docs/architecture.md](docs/architecture.md).

### Data Flow Summary

1. **SQL Server** stores raw AdventureWorks 2014 data.
2. **DBT Bronze** creates views from source tables (`source()`).
3. **DBT Silver** cleans, standardizes, and computes additional fields (`ref()` from Bronze).
4. **DBT Gold** creates analytics-ready KPI marts (`ref()` from Silver).
5. **Airflow** orchestrates the execution order Bronze → Silver → Gold, checks source freshness, and notifies on failure.
6. **GitHub Actions** automatically runs tests on PR and deploys on merge.

## 📂 Directory Structure

```
dbt_airflow_project/
├── .github/
│   └── workflows/
│       ├── ci.yml          # Continuous Integration (runs on PR)
│       └── deploy.yml      # Continuous Deployment (runs on merge to develop/main)
├── dbt/
│   ├── dbt_project.yml     # DBT project configuration
│   ├── profiles.yml        # SQL Server connection (dev & prod)
│   ├── packages.yml        # DBT packages (dbt-utils)
│   ├── macros/
│   │   ├── tests/          # Custom generic tests
│   │   └── generate_schema_name.sql
│   └── models/
│       ├── sources.yml     # Source definitions + freshness
│       ├── bronze/         # Raw models (view)
│       ├── silver/         # Business transformation models (table)
│       └── gold/           # Analytics mart models (table)
├── airflow/
│   ├── dags/
│   │   └── dbt_dag.py      # DAG orchestrating DBT
│   ├── Dockerfile
│   └── requirements.txt
├── sqlserver/
│   ├── Dockerfile
│   └── backup/             # AdventureWorks 2014 backup
├── docs/
│   ├── architecture.md     # System architecture (mermaid)
│   └── deployment_runbook.md # Deployment runbook
├── docker-compose.yml      # Start all services
├── README.md               # Project documentation (this file)
└── .gitignore
```

---

## 📊 DBT Models (Bronze / Silver / Gold)

### Bronze Layer (Raw ingestion) - schema: `bronze`, materialized: view

Extracts at least 3 source tables from AdventureWorks and performs basic cleaning.

| Model | Source | Description |
|-------|--------|-------------|
| `brnz_sales_orders` | Sales.SalesOrderHeader + Sales.SalesOrderDetail | Combines order header and detail lines |
| `brnz_customers` | Sales.Customer + Person.Person | Customer information with person details |
| `brnz_products` | Production.Product + Production.ProductSubcategory | Product information with subcategory |

### Silver Layer (Business transformation) - schema: `silver`, materialized: table

| Model | Description |
|-------|-------------|
| `slvr_sales_orders` | Cleans orders, computes `gross_amount`, `order_channel`, filters valid data |
| `slvr_customers` | Standardizes names, creates `full_name` |
| `slvr_products` | Standardizes color/size, creates `is_discontinued` flag |

### Gold Layer (Analytics-ready) - schema: `gold`, materialized: table

| Model | Description |
|-------|-------------|
| `gld_sales_summary` | Daily sales summary (orders, customers, revenue) |
| `gld_customer_metrics` | Customer KPI metrics (total orders, revenue, avg order value) |
| `gld_product_performance` | Product performance and profitability metrics |

All models are documented with column descriptions in the corresponding `schema.yml` files for each layer.


---

## 🧪 Automated Testing

### Schema Tests
- `not_null` on primary keys
- `unique` on identifiers
- `relationships` on foreign keys
- `accepted_values` for allowed values (e.g., status, online_order_flag)

### Custom Generic Tests
Located in `dbt/macros/tests/`:
- `expect_column_values_to_be_positive.sql`
- `expect_column_values_to_be_in_date_range.sql`
- `expect_column_values_to_match_regex.sql`

### Source Freshness
Configured for all sources (`warn_after: 24h`, `error_after: 48h`).

Run tests locally:
```powershell
cd dbt
dbt test --target dev
```

---

## ⚙ Airflow Orchestration

DAG `dbt_dataops_pipeline` in `airflow/dags/dbt_dag.py`:

- Runs on schedule `@daily`.
- Order: `start` → **Bronze (run + test)** → **Silver (run + test)** → **Gold (run + test)** → `end`.
- Source freshness (`dbt source freshness`) runs in parallel.
- Error handling and retries (2 retries, 5-minute delay).
- Failure notification (`notify_pipeline_failure`).

Access Airflow UI: `http://localhost:8080` (admin / admin).

---

## 🔄 CI/CD GitHub Actions

### CI (`ci.yml`) - runs on Pull Request
- Validates PR title (Conventional Commits), file size, merge conflicts.
- `dbt compile` (validates model compilation).
- `dbt test` (validates data quality).
- Python lint (`flake8`, `black`) and SQL lint (`sqlfluff`).
- Auto-generates documentation (`dbt docs generate`).

### CD (`deploy.yml`) - runs on merge
Triggered on push to `develop` (dev) or `main` (prod):
1. Determines environment + DBT target.
2. Pre-deployment validation (`dbt deps` + `dbt compile`).
3. `dbt run --target <dev|prod>`.
4. `dbt test --target <dev|prod>`.
5. Post-deployment health check.
6. Generates DBT documentation.
7. Notifies result + stores deployment logs.

### Deployment Status Badges

```markdown
![CD Deploy](https://github.com/th2912/dbt-airflow-dataops/actions/workflows/deploy.yml/badge.svg)
![CI Pipeline](https://github.com/th2912/dbt-airflow-dataops/actions/workflows/ci.yml/badge.svg)
```


---

## 🚀 Setup Guide

### Requirements
- Docker Desktop (WSL2 backend) on Windows 10/11.
- Git.

### Step 1: Clone Repository
```powershell
git clone https://github.com/th2912/dbt-airflow-dataops.git
cd dbt-airflow-dataops
```

### Step 2: Start Services
```powershell
docker-compose up -d
```

Services will run:
- SQL Server (port 1433)
- PostgreSQL for Airflow
- Airflow Webserver (port 8080)
- Airflow Scheduler
- DBT container

### Step 3: Restore AdventureWorks 2014 Data
Backup files are in `sqlserver/backup/`. Restore to SQL Server following instructions in `sqlserver/restore_db.sh` or using SQL Server Management Studio / VS Code mssql extension.

### Step 4: Configure DBT
Edit `dbt/profiles.yml` if needed (server, user, password, database). By default it points to the `sqlserver` container in the Docker network.

---

## 🖥 Run Pipeline Locally

```powershell
dbt deps
dbt compile --target dev

dbt run --target dev
dbt test --target dev

dbt docs generate --target dev
dbt docs serve

dbt run --select bronze --target dev
dbt run --select silver --target dev
dbt run --select gold --target dev
```

---

## 🚀 Deployment & Rollback

See details at [docs/deployment_runbook.md](docs/deployment_runbook.md).

- Deployment runs automatically when merging into `develop` (dev) or `main` (prod) via GitHub Actions.
- On failure, check error logs in the **Actions** tab, fix the issue, and merge again.
- Rollback: revert the failing commit and merge again; the workflow will run automatically.

---

## 📈 Monitoring & Logs

- **Airflow UI**: `http://localhost:8080` - monitor DAG status and individual tasks.
- **GitHub Actions**: monitor CI/CD workflows, view step logs.
- **DBT logs**: `dbt/logs/` and `dbt/target/` directories.
- **Deployment logs**: stored in artifacts `deployment-logs-dev` / `deployment-logs-prod` (30 days).

---

## 🤝 Contributing

1. Create branch `feature/<name>` from `develop`.
2. Commit using Conventional Commits (`feat:`, `fix:`, `docs:`, `test:`, ...).
3. Open a Pull Request targeting `develop`.
4. Ensure CI workflow passes (compile, test, lint).
5. After review, merge into `develop`. Merge `develop` → `main` to deploy to production.

---

## 📄 License

This project is created for educational purposes for the Advanced DevOps - DataOps course.

**Author:** Phan Việt Thắng - 19127323  
**Repository:** https://github.com/th2912/dbt-airflow-dataops

