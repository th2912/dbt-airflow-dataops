# Deployment Runbook - DataOps Pipeline

This document guides deployment and operation of the DataOps pipeline via GitHub Actions CI/CD.

## 1. Purpose

This runbook documents the automated deployment process of the DBT pipeline when code is merged into the `develop` branch (development environment) or `main` branch (production environment).

## 2. Branch Structure (Simple GitFlow)

| Branch | Purpose | DBT Target Environment |
|--------|---------|----------------------|
| `main` | Production (stable) | `prod` |
| `develop` | Integration (dev) | `dev` |
| `feature/<name>` | New feature development | - (CI runs on PR) |

Commit convention: Conventional Commits (`feat:`, `fix:`, `docs:`, `test:`, `chore:`, `ci:`, `build:`).

## 3. CI Pipeline (ci.yml) - Runs on Pull Request

Triggered when opening a PR targeting `develop` or `main`.

Jobs:
1. **validate-pr**: Validates PR title per Conventional Commits, file size (<50 MB), merge conflicts.
2. **dbt-compile**: `dbt deps` + `dbt compile --target dev` (ensures all models compile).
3. **dbt-test**: `dbt test --target dev` (runs data quality tests).
4. **python-lint**: `flake8` + `black` for Airflow DAGs.
5. **sql-lint**: `sqlfluff` for SQL files.
6. **dbt-docs**: `dbt docs generate` and stores artifact.

## 4. CD Pipeline (deploy.yml) - Runs on Merge

Triggered when pushing to `develop` or `main`.

### Deployment Process

```text
Push develop/main
    ↓
Determine environment (dev vs prod) + DBT target
    ↓
Pre-deployment validation: dbt deps + dbt compile --target
    ↓
dbt run --target        (run transformation models)
    ↓
dbt test --target       (run data quality tests)
    ↓
Post-deployment health check
    ↓
dbt docs generate
    ↓
Notify result + store deployment logs
```

### Environment and Target

| Branch | Environment | DBT Target | Notification |
|--------|-------------|------------|--------------|
| `develop` | Development | `dev` | Deploy dev |
| `main` | Production | `prod` | Deploy prod |

## 5. Rollback

If deployment fails (dbt run or dbt test error):

1. GitHub Actions reports **failure** status and stores logs in artifact `deployment-logs-<env>`.
2. Check error logs in the **Actions** tab of the repository.
3. Fix the error on the feature branch, open a new PR, and merge again into `develop`/`main`.
4. (Optional) Rollback can be performed by reverting the failing commit and merging again; the workflow will run automatically.

## 6. Monitoring and Notifications

- Each deployment, GitHub Actions writes logs to `deployment-logs/` and uploads them as an artifact (retained for 30 days).
- Success/failure status is clearly displayed on the repository **Actions** page.
- Deployment status badges can be added to `README.md` (see section 8).

## 7. Troubleshooting

| Common Error | Possible Cause | Solution |
|--------------|---------------|----------|
| `dbt compile` error | SQL syntax error / missing dependency | Check SQL models, run `dbt deps` |
| `dbt test` error | Data fails validation (not_null, unique, relationships) | Check SQL Server source data, adjust models or tests |
| SQL Server connection failed | Missing secrets / incorrect connection info | Check `dbt/profiles.yml` and GitHub secrets |
| Workflow not running | Branch doesn't match `on.push.branches` | Ensure pushing to `develop` or `main` |

## 8. Deployment Status Badge (Optional)

Add badges to `README.md` to display deployment status:

```markdown
![CD Deploy](https://github.com/th2912/dbt-airflow-dataops/actions/workflows/deploy.yml/badge.svg)
![CI Pipeline](https://github.com/th2912/dbt-airflow-dataops/actions/workflows/ci.yml/badge.svg)
```

## 9. Deployment History

Deployment history is stored in artifacts `deployment-logs-dev` and `deployment-logs-prod` on GitHub Actions, retained for 30 days. Each log contains:
- Status (success/failure)
- Environment and DBT target
- Commit ID and author
- Run ID and link to view details on GitHub Actions
