# dbt-airflow-dataops

DataOps Pipeline - Dự án nhóm môn Data Engineering / DataOps (học kỳ cuối năm).

Pipeline tự động trích xuất dữ liệu từ **SQL Server (AdventureWorks 2014)**, biến đổi bằng **DBT** theo kiến trúc Medallion (Bronze → Silver → Gold), điều phối bởi **Apache Airflow**, và tự động hóa triển khai bằng **GitHub Actions CI/CD**.

> ⚠️ Lưu ý: Đây là repo làm một cá nhân (solo) để hoàn thành bài tập nhóm. Docker infrastructure được cung cấp sẵn trong repository, trọng điểm là xây dựng mô hình DBT, kiểm tra tự động, điều phối Airflow và CI/CD.

---

## 📑 Mục lục

- [Giới thiệu](#giới-thiệu)
- [Ngành kỹ thuật sử dụng](#ngành-kỹ-thực-sử-dụng)
- [Kiến trúc hệ thống](#kiến-trúc-hệ-thống)
- [Cấu trúc thư mục](#cấu-trúc-thư-mục)
- [Mô hình DBT (Bronze / Silver / Gold)](#mô-hình-dbt-bronze--silver--gold)
- [Kiểm tra tự động (Testing)](#kiểm-tra-tự-động-testing)
- [Điều phối Airflow](#điều-phối-airflow)
- [CI/CD GitHub Actions](#cicd-github-actions)
- [Hướng dẫn cài đặt (Setup)](#hướng-dẫn-cài-đặt-setup)
- [Chạy pipeline cục bộ](#chạy-pipeline-cục-bộ)
- [Triển khai & Rollback](#triển-khai--rollback)
- [Giám sát & logs](#giám-sát--logs)
- [Hướng dẫn đóng góp (Contributing)](#hướng-dẫn-đóng-góp-contributing)
- [Giấy phép](#giấy-php)

---

## 🎯 Giới thiệu

Dự án xây dựng một Data Pipeline hoàn chỉnh áp dụng các nguyên tắc **DataOps**: tự động hóa, kiểm tra chất lượng dữ liệu, theo dõi vàtriển khai liên tục (CI/CD).

**Dữ liệu nguồn:** SQL Server - Cơ sở dữ liệu mẫu **AdventureWorks 2014** (bảng Sales, Production, Person).

**Luồng dữ liệu:**
```
SQL Server (AdventureWorks)
        │
        ▼
┌─────────────────┐      ┌─────────────────┐      ┌─────────────────┐
│   Bronze        │─────▶│    Silver       │─────▶│      Gold       │
│  (raw ingestion)│      │ (business logic)│      │ (analytics marts)│
└─────────────────┘      └─────────────────┘      └─────────────────┘
        │                                              │
        ▼                                              ▼
   dbt source freshness                     Báo cáo / phân tích kinh doanh
```


## 🛠 Ngành kỹ thuật sử dụng

| Mục đích | Công nghệ | Phiên bản |
|----------|-----------|-----------|
| Orchestration | Apache Airflow | - |
| Transformation | DBT (Data Build Tool) | 1.8.7 |
| Cơ sở dữ liệu nguồn | SQL Server (AdventureWorks 2014) | - |
| Metadata Airflow | PostgreSQL | 13 |
| Containerization | Docker & Docker Compose | - |
| CI/CD | GitHub Actions | - |
| Version control | Git & GitHub | - |
| Ngôn ngữ | SQL, Python, YAML | - |

---

## 🏗 Kiến trúc hệ thống

Xem chi tiết tại [docs/architecture.md](docs/architecture.md).

### Tóm tắt luồng dữ liệu
1. **SQL Server** lưu dữ liệu thô AdventureWorks 2014.
2. **DBT Bronze** tạo view từ các bảng nguồn (`source()`).
3. **DBT Silver** làm sạch, chuẩn hóa, tính toán các trường bổ sung (`ref()` từ Bronze).
4. **DBT Gold** tạo các mart tổng hợp chỉ số KPI (`ref()` từ Silver).
5. **Airflow** điều phối thứ tự chạy Bronze → Silver → Gold, kiểm tra tươi mới nguồn, thông báo lỗi.
6. **GitHub Actions** tự động chạy kiểm tra trên PR và triển khai khi merge.

---

## 📂 Cấu trúc thư mục

```
dbt_airflow_project/
├── .github/
│   └── workflows/
│       ├── ci.yml          # Continuous Integration (chạy trên PR)
│       └── deploy.yml      # Continuous Deployment (chạy trên merge develop/main)
├── dbt/
│   ├── dbt_project.yml     # Cấu hình dự án DBT
│   ├── profiles.yml        # Kết nối SQL Server (dev & prod)
│   ├── packages.yml        # Gói DBT (dbt-utils)
│   ├── macros/
│   │   ├── tests/          # Các kiểm tra tùy chỉnh (generic tests)
│   │   └── generate_schema_name.sql
│   └── models/
│       ├── sources.yml     # Định nghĩa nguồn dữ liệu + freshness
│       ├── bronze/         # Mô hình thô (view)
│       ├── silver/         # Biến đổi kinh doanh (table)
│       └── gold/           # Mart phân tích (table)
├── airflow/
│   ├── dags/
│   │   └── dbt_dag.py      # DAG điều phối DBT
│   ├── Dockerfile
│   └── requirements.txt
├── sqlserver/
│   ├── Dockerfile
│   └── backup/             # Sao lưu AdventureWorks 2014
├── docs/
│   ├── architecture.md     # Kiến trúc hệ thống (mermaid)
│   └── deployment_runbook.md # Hướng dẫn triển khai
├── docker-compose.yml      # Khởi động tất cả dịch vụ
├── README.md               # Tài liệu dự án (file này)
└── .gitignore

## 📊 Mô hình DBT (Bronze / Silver / Gold)

### Bronze Layer (Raw ingestion) - schema: `bronze`, materialized: view
Lấy ít nhất 3 bảng nguồn từ AdventureWorks và thực hiện làm sạch cơ bản.

| Mô hình | Nguồn | Mô tả |
|---------|-------|-------|
| `brnz_sales_orders` | Sales.SalesOrderHeader + Sales.SalesOrderDetail | Kết hợp header và chi tiết đơn hàng |
| `brnz_customers` | Sales.Customer + Person.Person | Thông tin khách hàng kèm người liên hệ |
| `brnz_products` | Production.Product + Production.ProductSubcategory | Thông tin sản phẩm kèm nhóm con |

### Silver Layer (Business transformation) - schema: `silver`, materialized: table
| Mô hình | Mô tả |
|---------|-------|
| `slvr_sales_orders` | Làm sạch đơn hàng, tính `gross_amount`, `order_channel`, lọc dữ liệu hợp lệ |
| `slvr_customers` | Chuẩn hóa tên, tạo `full_name` |
| `slvr_products` | Chuẩn hóa màu sắc/cỡ, tạo cờ `is_discontinued` |

### Gold Layer (Analytics-ready) - schema: `gold`, materialized: table
| Mô hình | Mô tả |
|---------|-------|
| `gld_sales_summary` | Tổng kết doanh thu theo ngày (đơn hàng, khách hàng, doanh thu) |
| `gld_customer_metrics` | Chỉ số KPI theo khách hàng (tổng đơn, doanh thu, giá trị đơn trung bình) |
| `gld_product_performance` | Hiệu suất và lợi nhuận theo sản phẩm |

Mọi mô hình đều được ghi chú cột trong file `schema.yml` tương ứng của từng lớp.

---

## 🧪 Kiểm tra tự động (Testing)

### Kiểm tra lược đồ (Schema tests)
- `not_null` cho khóa chính
- `unique` cho mã nhận dạng
- `relationships` cho khóa ngoại
- `accepted_values` cho các giá trị cho phép (ví dụ: status, online_order_flag)

### Kiểm tra tùy chỉnh (Custom generic tests)
Trong `dbt/macros/tests/`:
- `expect_column_values_to_be_positive.sql`
- `expect_column_values_to_be_in_date_range.sql`
- `expect_column_values_to_match_regex.sql`

### Kiểm tra tươi mới nguồn (Source freshness)
Đã cấu hình cho tất cả nguồn (`warn_after: 24h`, `error_after: 48h`).

Chạy kiểm tra cục bộ:
```powershell
cd dbt
dbt test --target dev
```


## ⚙ Điều phối Airflow

DAG `dbt_dataops_pipeline` trong `airflow/dags/dbt_dag.py`:

- Chạy theo lịch `@daily`.
- Thứ tự: `start` → **Bronze (run + test)** → **Silver (run + test)** → **Gold (run + test)** → `end`.
- Kiểm tra tươi mới nguồn (`dbt source freshness`) chạy song song.
- Xử lý lỗi và retry (2 lần, mỗi lần cách 5 phút).
- Thông báo khi thất bại (`notify_pipeline_failure`).

Truy cập Airflow UI: `http://localhost:8080` (admin / admin).

---

## 🔄 CI/CD GitHub Actions

### CI (`ci.yml`) - chạy trên Pull Request
- Kiểm tra tiêu đề PR (Conventional Commits), kích thước file, xung đột.
- `dbt compile` (kiểm tra mô hình biên dịch được).
- `dbt test` (kiểm tra chất lượng dữ liệu).
- Lint Python (`flake8`, `black`) và SQL (`sqlfluff`).
- Tạo tài liệu tự động (`dbt docs generate`).

### CD (`deploy.yml`) - chạy khi merge
Kích hoạt trên push vào `develop` (dev) hoặc `main` (prod):
1. Xác định môi trường + target DBT.
2. Pre-deployment validation (`dbt deps` + `dbt compile`).
3. `dbt run --target <dev|prod>`.
4. `dbt test --target <dev|prod>`.
5. Kiểm tra sức khỏe sau khi triển khai.
6. Tạo tài liệu DBT.
7. Thông báo kết quả + lưu log triển khai.

### Badge trạng thái triển khai

```markdown
![CD Deploy](https://github.com/th2912/dbt-airflow-dataops/actions/workflows/deploy.yml/badge.svg)
![CI Pipeline](https://github.com/th2912/dbt-airflow-dataops/actions/workflows/ci.yml/badge.svg)
```

---

## 🚀 Hướng dẫn cài đặt (Setup)

### Yêu cầu
- Docker Desktop (WSL2 backend) trên Windows 10/11.
- Git.

### Bước 1: Clone repository
```powershell
git clone https://github.com/th2912/dbt-airflow-dataops.git
cd dbt-airflow-dataops
```

### Bước 2: Khởi động dịch vụ
```powershell
docker-compose up -d
```

Dịch vụ sẽ chạy:
- SQL Server (cổng 1433)
- PostgreSQL cho Airflow
- Airflow Webserver (cổng 8080)
- Airflow Scheduler
- DBT container

### Bước 3: Khôi phục dữ liệu AdventureWorks 2014
Sao lưu nằm trong `sqlserver/backup/`. Khôi phục vào SQL Server theo hướng dẫn trong `sqlserver/restore_db.sh` hoặc sử dụng SQL Server Management Studio / VS Code mssql extension.

### Bước 4: Cấu hình DBT
Chỉnh sửa `dbt/profiles.yml` nếu cần (server, user, password, database). Mặc định đã trỏ đến container `sqlserver` trong mạng Docker.


## 🖥 Chạy pipeline cục bộ

```powershell
cd dbt

# Cài đặt gói phụ thuộc
dbt deps

# Kiểm tra mô hình compile được
dbt compile --target dev

# Chạy toàn bộ mô hình (Bronze → Silver → Gold)
dbt run --target dev

# Chạy kiểm tra chất lượng dữ liệu
dbt test --target dev

# Kiểm tra tươi mới nguồn
dbt source freshness --target dev

# Tạo tài liệu
dbt docs generate --target dev
dbt docs serve
```

Hoặc chạy theo lớp:
```powershell
dbt run --select bronze --target dev
dbt run --select silver --target dev
dbt run --select gold --target dev
```

---

## 🚀 Triển khai & Rollback

Xem chi tiết tại [docs/deployment_runbook.md](docs/deployment_runbook.md).

- Triển khai tự động diễn ra khi merge vào `develop` (dev) hoặc `main` (prod) thông qua GitHub Actions.
- Nếu thất bại, xem log lỗi trong tab **Actions**, sửa lỗi rồi merge lại.
- Rollback: revert commit gây lỗi và merge lại, workflow sẽ chạy lại tự động.

---

## 📈 Giám sát & logs

- **Airflow UI**: `http://localhost:8080` - theo dõi trạng thái DAG và từng task.
- **GitHub Actions**: theo dõi CI/CD workflow, xem log từng bước.
- **DBT logs**: thư mục `dbt/logs/` và `dbt/target/`.
- **Deployment logs**: lưu trong artifact `deployment-logs-dev` / `deployment-logs-prod` (30 ngày).

---

## 🤝 Hướng dẫn đóng góp (Contributing)

1. Tạo nhánh `feature/<tên>` từ `develop`.
2. Commit theo Conventional Commits (`feat:`, `fix:`, `docs:`, `test:`, ...).
3. Mở Pull Request nhắm vào `develop`.
4. Đảm bảo CI workflow đi xanh (compile, test, lint).
5. Sau khi review, merge vào `develop`. Merge `develop` → `main` để triển khai production.

---

## 📄 Giấy phép

Dự án này được thực hiện cho mục đích học tập môn Data Engineering / DataOps.

---

**Tác giả:** Sinh viên cuối năm - Data Engineering / DataOps  
**Repository:** https://github.com/th2912/dbt-airflow-dataops

```
